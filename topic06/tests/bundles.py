"""Audit TAR contents without extracting untrusted members or starting new runs."""
import csv
import hashlib
import json
from pathlib import Path, PurePosixPath
import tarfile

ROOT = Path(__file__).resolve().parents[1]


def sha(stream):
    h = hashlib.sha256()
    for block in iter(lambda: stream.read(1024*1024), b""):
        h.update(block)
    return h.hexdigest()


def main():
    with (ROOT/"data/validated-checkpoints.csv").open() as stream:
        ledger = list(csv.DictReader(stream))
    bundles = (ROOT/"data/recovery.sha256").read_text().splitlines()
    assert len(bundles) == 4
    observed = set()
    for line in bundles:
        wanted, name = line.split()
        case = name.split("-")[0]
        assert case in {"D00","D15","D25","D35"} and case not in observed
        observed.add(case)
        assert name == f"{case}-pull-resume-200000.tar"
        base = f"topic06/live/{case}"
        with (ROOT/"live"/name).open("rb") as stream:
            assert sha(stream) == wanted
            stream.seek(0)
            with tarfile.open(fileobj=stream,mode="r:") as tar:
                names = set()
                for member in tar:
                    assert member.isfile() and ".." not in PurePosixPath(member.name).parts
                    assert member.name.startswith((base+"/",f"topic06/live/panels/{case}/"))
                    assert member.name not in names
                    names.add(member.name)
                for stage in ("eq","pull"):
                    row, = [r for r in ledger if r["case"]==case and r["stage"]==stage]
                    marker = json.load(tar.extractfile(f"{base}/{stage}/done.json"))
                    assert marker["step"] == int(row["step"])
                    assert sha(tar.extractfile("topic06/"+row["restart"])) == row["sha256"] == marker["sha256"]
                    with (ROOT/f"data/{case}-{stage}.csv").open() as f:
                        logs = {r["source"] for r in csv.DictReader(f) if r["source"].startswith("live/")}
                    for folder in logs:
                        assert f"topic06/{folder}/start.json" in names
                        log = tar.extractfile(f"topic06/{folder}/md.log").read()
                        assert log and (ROOT/folder/"md.log").read_bytes().startswith(log)
                with (ROOT/f"data/{case}-ptm.csv").open() as f:
                    frames = list(csv.DictReader(f))
                assert len(frames)==101
                for r in frames:
                    panel = f"live/panels/{case}/{r['step']}.npz"
                    with (ROOT/panel).open("rb") as f:
                        assert sha(tar.extractfile("topic06/"+panel)) == sha(f)
                    with (ROOT/r["source"]).open("rb") as f:
                        assert sha(tar.extractfile("topic06/"+r["source"]))==sha(f)
                print("PASS",name,"hash, restarts, logs, panels and 101 production frame hashes")


if __name__=="__main__":
    main()
