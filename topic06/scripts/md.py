"""Manage isolated LAMMPS runs with validated checkpoints and per-launch artifacts."""
import argparse
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
from datetime import datetime, timezone

from geometry import validate

ROOT = Path(__file__).resolve().parents[1]
OLD = ROOT.parent / "results"
INPUTS = ROOT / "inputs"
CONFIG = ROOT / "config.json"
CFG = json.loads(CONFIG.read_text())
POT = OLD / "Ta1_Ravelo_2013.eam.alloy"
THERMO = re.compile(r"^\s*Step\s+Atoms\s+Temp[^\n]*\n((?:[ \t]*\d+[^\n]*\n)+)", re.M)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def atomic(path, value):
    tmp = path.with_suffix(".tmp.json")
    tmp.write_text(json.dumps(value, indent=2) + "\n")
    tmp.replace(path)


def launch(rank, cwd, script, values):
    arguments = [*os.environ.get("MPIEXEC", "mpiexec").split(), "-n", str(rank),
                 os.environ.get("LMP", "lmp"), "-in", str(INPUTS / script), "-log", "md.log",
                 "-screen", "screen.log"]
    for key, value in values.items():
        arguments.extend(["-var", key, str(value)])
    print(cwd, script, flush=True)
    atomic(cwd / "invocation.json", dict(command=arguments, utc=str(datetime.now(timezone.utc))))
    try:
        subprocess.run(arguments, cwd=cwd, check=True)
    except subprocess.CalledProcessError:
        screen = cwd / "screen.log"
        if screen.exists():
            print("\n".join(screen.read_text().splitlines()[-12:]), flush=True)
        raise


def inspect(path, n, rank):
    info = subprocess.check_output([*os.environ.get("MPIEXEC", "mpiexec").split(),
                                    "-n", str(rank), os.environ.get("LMP", "lmp"),
                                    "-log", "none", "-restart2info", str(path)], text=True)
    assert re.search(r"Atoms\s+=\s+" + str(n) + r",", info), info
    assert re.search(r"Current timestep size = 0\.001\b", info), info
    assert re.search(r"Units\s+= metal", info) and "p,p p,p p,p" in info, info
    return int(re.search(r"Current timestep number = (\d+)", info)[1]), info


def final_thermo(path, step):
    row = THERMO.findall(path.read_text())[-1].splitlines()[-1].split()
    if int(row[0]) != step:
        raise ValueError(f"Unexpected final step in {path}")
    return list(map(float, row))


def settings(rank):
    return dict(rank=rank, config_sha256=digest(CONFIG), potential_sha256=digest(POT),
                inputs={p.name: digest(p) for p in sorted(INPUTS.glob("*.in"))})


def prepare(rank, base, case):
    target = base / case
    target.mkdir(parents=True, exist_ok=True)
    if not (target / "geometry.csv").exists():
        launch(rank, target, "build.in", dict(zip(("nx", "ny", "nz"), CFG["cells"]))
               | dict(a=CFG["lattice_A"], radius=CFG["cases"][case]))
    suffix = int(CFG["cases"][case] * 2)
    validate(target, OLD / f"full{suffix}.lmp.gz", CFG, case)
    return target


def restart_candidate(stage, n, rank):
    for folder in sorted(stage.glob("part-*"), reverse=True):
        candidates = []
        for path in folder.glob("checkpoint.*"):
            try:
                step, info = inspect(path, n, rank)
                candidates.append((step, path, info))
            except (ValueError, AssertionError, subprocess.CalledProcessError):
                print(f"Unreadable checkpoint: {path}", flush=True)
        if candidates:
            step, path, info = max(candidates)
            (folder / "validated-restart.txt").write_text(info)
            return step, path
    return None


def simulate(base, case, rank, eq_only=False):
    directory = base / case
    if not (directory / "geometry.csv").exists():
        prepare(rank, base, case)
    import csv
    with (directory / "geometry.csv").open() as stream:
        geometry = next(csv.DictReader(stream))
    n = int(geometry["N"])
    lock = (directory / "lock").open("w")
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        raise SystemExit(f"{case}: another production process holds {directory / 'lock'}") from None
    provenance = settings(rank) | {"build_sha256": digest(directory / "build.data")}
    marker = directory / "settings.json"
    if marker.exists() and json.loads(marker.read_text()) != provenance:
        raise ValueError("Run settings changed. Use a new live directory.")
    atomic(marker, provenance)
    for stage_name in ("eq",) if eq_only else ("eq", "pull"):
        stage = directory / stage_name
        stage.mkdir(exist_ok=True)
        done = stage / "done.json"
        if done.exists():
            continue
        candidate = restart_candidate(stage, n, rank)
        fresh = candidate is None
        if candidate:
            start, source = candidate
        elif stage_name == "eq":
            start, source = 0, directory / "build.data"
            archive = base / "audit" / "archive.restart"
            if case == "D35" and (base / "audit" / "archive-approved.json").is_file():
                approval = json.loads((base / "audit" / "archive-approved.json").read_text())
                if digest(archive) != approval["sha256"]:
                    raise ValueError("Archived restart checksum mismatch")
                start, source = inspect(archive, n, rank)[0], archive
                if start != 29000 or rank != 2:
                    raise ValueError("Archive requires step 29000 and two MPI ranks")
                fresh = False
        else:
            start = 0
            equilibrium = json.loads((directory / "eq" / "done.json").read_text())
            source = directory / "eq" / equilibrium["restart"]
        folder = stage / f"part-{len(list(stage.glob('part-*'))):06d}"
        folder.mkdir()
        atomic(folder / "start.json", dict(step=start, source=str(source)))
        target = CFG[f"{stage_name}_steps"]
        values = dict(inputs=INPUTS, potential=POT, dt=CFG["dt_ps"], source=source,
                      fresh=int(fresh), target=target, sample=100, seed=CFG["seed"], checkpoint=1000)
        if stage_name == "pull":
            equilibrium = json.loads((directory / "eq" / "done.json").read_text())
            values |= dict(L0=equilibrium["Lz_A"], velocity=equilibrium["Lz_A"] * CFG["engineering_rate_ps^-1"], frame=2000)
        launch(rank, folder, f"{stage_name}.in", values)
        step, info = inspect(folder / "end.tmp", n, rank)
        if step != target:
            raise ValueError(f"Expected step {target}; restart contains {step}")
        end = final_thermo(folder / "md.log", target)
        (folder / "validated-restart.txt").write_text(info)
        (folder / "end.tmp").replace(folder / "end.restart")
        atomic(done, dict(step=step, restart=str((folder / "end.restart").relative_to(stage)),
                          sha256=digest(folder / "end.restart"), Lx_A=end[10], Ly_A=end[11],
                          Lz_A=end[12], volume_A3=end[9], N=n))
    lock.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ranks", type=int, default=2)
    parser.add_argument("--live", type=Path, default=ROOT / "live")
    parser.add_argument("action", choices=["build", "run", "equilibrate"])
    parser.add_argument("cases", choices=[*CFG["cases"], "all"], nargs="*")
    args = parser.parse_args()
    if digest(POT) != CFG["potential_sha256"]:
        raise ValueError("Ta1 potential checksum mismatch")
    for case in CFG["cases"] if not args.cases or "all" in args.cases else args.cases:
        if args.action == "build":
            prepare(args.ranks, args.live.resolve(), case)
        else:
            simulate(args.live.resolve(), case, args.ranks, args.action == "equilibrate")


if __name__ == "__main__":
    main()
