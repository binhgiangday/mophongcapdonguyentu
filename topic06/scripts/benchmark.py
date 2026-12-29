"""Time NPT on the standard dense box, isolated from production output."""
import csv
import re

from md import CFG, INPUTS, POT, ROOT, launch, prepare


def main():
    base = ROOT / "live" / "benchmark"
    prepare(2, base, "D00")
    output = base / "rates.csv"
    with output.open("w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["ranks", "N", "steps", "npt_seconds", "steps_per_second"])
        for ranks in (1, 2):
            directory = base / f"rank-{ranks}"
            directory.mkdir(exist_ok=True)
            launch(ranks, directory, "eq.in", dict(inputs=INPUTS, potential=POT,
                   dt=CFG["dt_ps"], seed=CFG["seed"], source=base/"D00"/"build.data",
                   fresh=1, sample=20, target=80, checkpoint=1000))
            match = re.search(r"Loop time of ([\d.e+-]+) on \d+ procs for 80 steps with (\d+) atoms",
                              (directory / "md.log").read_text())
            seconds, n = float(match[1]), int(match[2])
            writer.writerow([ranks, n, 80, seconds, 80/seconds])
    print(output)


if __name__ == "__main__":
    main()
