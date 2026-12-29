"""Read the newest capable restart for each interrupted production stage."""
import csv
import json
import shutil

from md import ROOT, digest, inspect, restart_candidate
from series import CASES, DATA, LIVE, save_csv


def main():
    rows = []
    fields = ["case","seed","stage","step","restart","sha256","bytes","resume"]
    for case in CASES:
        model = LIVE/case/"geometry.csv"
        if not model.exists():
            continue
        with model.open() as stream:
            n = int(next(csv.DictReader(stream))["N"])
        for name in ("eq","pull"):
            stage = LIVE/case/name
            done = stage/"done.json"
            if done.exists():
                marker = json.loads(done.read_text())
                path = stage/marker["restart"]
                step = inspect(path,n,2)[0]
                assert step == marker["step"] and digest(path) == marker["sha256"]
            else:
                candidate = restart_candidate(stage,n,2)
                if candidate is None:
                    continue
                step,path = candidate
                if path.name in {"checkpoint.a","checkpoint.b"}:
                    stable = path.with_name(f"checkpoint.preserved.{step}")
                    if not stable.exists():
                        temporary = stable.with_name(f"preserve-{step}.tmp")
                        shutil.copyfile(path,temporary)
                        if inspect(temporary,n,2)[0] != step or digest(path) != digest(temporary):
                            temporary.unlink()
                            raise RuntimeError("Checkpoint changed during preservation; rerun the check")
                        temporary.replace(stable)
                    path=stable
            rows.append(dict(case=case,seed=84532,stage=name,step=step,
                             restart=path.relative_to(ROOT).as_posix(),sha256=digest(path),
                             bytes=path.stat().st_size,resume=f"topic06/task run {case}"))
    save_csv(DATA/"validated-checkpoints.csv",rows,fields)
    for row in rows:
        print(row["case"], row["stage"], row["step"], row["restart"])


if __name__ == "__main__":
    main()
