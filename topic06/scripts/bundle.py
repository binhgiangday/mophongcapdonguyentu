"""Make a self-contained, read-tested snapshot from the verified checkpoint ledger."""
import argparse
import gzip
import io
import json
from pathlib import Path
import tarfile
import tempfile

from md import ROOT, digest, inspect, settings
from series import CASES, DATA, LIVE, parts, read_csv


def pack(case):
    records = [r for r in read_csv(DATA/"validated-checkpoints.csv") if r["case"] == case]
    if not records:
        raise ValueError("Run topic06/task checkpoint first")
    base = LIVE/case
    n = int(read_csv(base/"geometry.csv")[0]["N"])
    assert settings(2) | {"build_sha256":digest(base/"build.data")} == json.loads((base/"settings.json").read_text())
    last = records[-1]
    step = int(last["step"])
    output = LIVE/f"{case}-{last['stage']}-resume-{step}.tar"
    temporary = output.with_suffix(".partial")
    sources = [base/name for name in ("settings.json","build.data","geometry.csv")]
    with tarfile.open(temporary,"w") as archive:
        for record in records:
            stage = base/record["stage"]
            limit = int(record["step"])
            restart = ROOT/record["restart"]
            assert digest(restart)==record["sha256"]
            sources.append(restart)
            if (stage/"done.json").exists():
                assert json.loads((stage/"done.json").read_text())["step"] == limit
                sources.append(stage/"done.json")
            seen = set()
            for folder,start,end in parts(stage):
                if start>limit:
                    break
                sources.append(folder/"start.json")
                if (folder/"invocation.json").exists():
                    sources.append(folder/"invocation.json")
                cutoff = min(limit,end)
                log = folder/"md.log"
                lines = log.read_bytes().splitlines(keepends=True)
                matches = [i for i,line in enumerate(lines) if line.split()[:2]==[str(cutoff).encode(),str(n).encode()]]
                if not matches:
                    raise ValueError(f"Missing thermo at {cutoff} in {log}")
                payload = b"".join(lines[:matches[-1]+1])
                member = tarfile.TarInfo(str(log.relative_to(ROOT.parent)))
                member.size = len(payload)
                archive.addfile(member,io.BytesIO(payload))
                for frame in folder.glob("frame.*.gz"):
                    t = int(frame.name.split(".")[1])
                    if start<=t<=cutoff:
                        sources.append(frame)
                        seen.add(t)
                if folder == restart.parent:
                    break
            if record["stage"]=="pull" and not set(range(0,limit+1,2000))<=seen:
                raise ValueError("Missing scheduled frames")
        if last["stage"]=="pull":
            panels=LIVE/"panels"/case
            sources.extend(p for p in panels.glob("*.npz") if int(p.stem)<=step)
            # Preserve the actual production anchors for all diagnostic replays.
            anchors={100000,108000,112000} if case=="D35" else set()
            for replay in (LIVE/"replays"/case).glob("*-*"):
                if replay.is_dir() and replay.name.split("-")[0].isdigit():
                    anchors.add(int(replay.name.split("-")[0]))
            for t in sorted(anchors):
                for anchor in (base/"pull").glob(f"part-*/checkpoint.preserved.{t}"):
                    if t<step and anchor not in sources:
                        assert inspect(anchor,n,2)[0]==t
                        sources.append(anchor)
        for path in sources:
            archive.add(path,arcname=str(path.relative_to(ROOT.parent)),recursive=False)
    with tempfile.TemporaryDirectory(dir=LIVE) as directory:
        with tarfile.open(temporary) as archive:
            archive.extractall(directory,filter="data")
        restored = Path(directory)/"topic06"
        for record in records:
            path = restored/record["restart"]
            assert digest(path)==record["sha256"]
            assert inspect(path,n,2)[0]==int(record["step"])
        for frame in (restored/"live"/case/"pull").glob("part-*/frame.*.gz"):
            with gzip.open(frame,"rb") as stream:
                header = [next(stream) for _ in range(9)]
                assert int(header[1])==int(frame.name.split(".")[1]) and int(header[3])==n
                assert sum(1 for line in stream)==n
    temporary.replace(output)
    checksum = digest(output)
    output.with_suffix(".sha256").write_text(f"{checksum}  {output.name}\n")
    print(output,output.stat().st_size,checksum,flush=True)


if __name__=="__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("case", choices=CASES)
    pack(cli.parse_args().case)
