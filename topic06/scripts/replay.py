"""Replay an isolated loading interval with 100-step atom-frame sampling."""
import argparse
import subprocess
import json

from md import CFG, INPUTS, POT, ROOT, inspect, launch


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=CFG["cases"])
    parser.add_argument("restart_step", type=int)
    parser.add_argument("end_step", type=int)
    args = parser.parse_args()
    if not 0 < args.end_step-args.restart_step <= 5000 or args.end_step>CFG["pull_steps"]:
        parser.error("Replay at most 5000 loading steps inside the production interval")
    base = ROOT/"live"/args.case
    eq = json.loads((base/"eq"/"done.json").read_text())
    settings = json.loads((base/"settings.json").read_text())
    ranks = settings["rank"]
    for path in sorted((base/"pull").glob("part-*/checkpoint.*")):
        try:
            step, _ = inspect(path, eq["N"], ranks)
        except (AssertionError, ValueError, subprocess.CalledProcessError):
            continue
        if step == args.restart_step:
            break
    else:
        raise SystemExit("No verified restart at the requested timestep")
    out = ROOT/"live"/"replays"/args.case/f"{args.restart_step}-{args.end_step}"
    out.mkdir(parents=True)
    lz0 = eq["Lz_A"]
    launch(ranks, out, "pull.in", dict(inputs=INPUTS,potential=POT,dt=CFG["dt_ps"],
           fresh=0,source=path,target=args.end_step,sample=100,checkpoint=1000,
           L0=lz0,velocity=lz0*CFG["engineering_rate_ps^-1"],frame=100))
    if inspect(out/"end.tmp",eq["N"],ranks)[0] != args.end_step:
        raise ValueError("Unexpected replay endpoint")
    print(f"Replay saved separately in {out}")


if __name__ == "__main__":
    main()
