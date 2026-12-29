"""Read stage artifacts while cutting back to the actual restart anchor."""
import csv
import json
from pathlib import Path
import re

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
LIVE = ROOT / "live"
DATA = ROOT / "data"
CASES = ("D00", "D15", "D25", "D35")
EQ = "step N temperature_K Pxx_bar Pyy_bar Pzz_bar PE_eV KE_eV total_eV volume_A3 Lx_A Ly_A Lz_A".split()
PULL = EQ + "strain stress_GPa Pzz_virial_bar".split()
ROWS = re.compile(r"^\s*Step\s+Atoms\s+Temp[^\n]*\n((?:[ \t]*\d+[^\n]*\n)+)", re.M)


def save_csv(path, rows, fields):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(".csv.tmp")
    with temporary.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    temporary.replace(path)


def read_csv(path):
    with path.open() as stream:
        return list(csv.DictReader(stream))


def parts(stage):
    rows = []
    for folder in sorted(stage.glob("part-*")):
        if (folder/"start.json").exists() and (folder/"md.log").exists():
            start = json.loads((folder/"start.json").read_text())["step"]
            rows.append((folder, start))
    return [(folder, start, rows[i+1][1] if i+1 < len(rows) else float("inf"))
            for i, (folder, start) in enumerate(rows)]


def stages(case, stage):
    path = LIVE/case/stage
    fields = EQ if stage == "eq" else PULL
    by_step = {}
    frames = {}
    for folder, start, stop in parts(path):
        raw = (folder/"md.log").read_text()
        blocks = ROWS.findall(raw)
        if not blocks:
            continue
        samples = np.array([line.split() for line in blocks[-1].splitlines()], dtype=float)
        if samples.shape[1] != len(fields) or not np.isfinite(samples).all():
            raise ValueError(f"Malformed thermo: {folder}")
        active_steps = {int(s) for s in samples[:, 0] if start <= s <= stop}
        for sample in samples:
            step = int(sample[0])
            if step not in active_steps:
                continue
            if step in by_step:
                earlier = by_step[step][0]
                # Rebuilding forces at the boundary of fix deform updates the pressure.
                tolerance = np.full(len(fields), 1e-7)
                tolerance[[3, 4, 5]] = 5 if stage == "pull" else 1e-4
                if stage == "pull":
                    # fix deform remaps after force evaluation. At restart the
                    # potential energy shifts by roughly one step of axial work.
                    work_eV = abs(earlier[15])*earlier[9]*1e-6/((1+earlier[13])*1.602176634e6)
                    tolerance[[6,8]] = 1.1*work_eV + 1e-7*earlier[1]
                    tolerance[[14, 15]] = [0.0005, 5]
                if np.any(abs(earlier-sample) > tolerance + 1e-9*abs(sample)):
                    raise ValueError(f"Conflicting restart data at {folder}, step {step}")
            by_step[step] = (sample, folder)
        if stage != "pull":
            continue
        for file in folder.glob("frame.*.gz"):
            step = int(file.name.split(".")[1])
            if step not in active_steps:
                continue
            if step in frames:
                check_duplicate_frame(frames[step], file)
            frames[step] = file
    return by_step, frames


def check_duplicate_frame(left, right):
    import gzip
    def read(path):
        with gzip.open(path, "rt") as stream:
            header = [next(stream).split() for _ in range(9)]
            return np.asarray(header[5:8], float), np.loadtxt(stream, usecols=(0, 1, 2, 3, 4))
    bounds_left, particles_left = read(left)
    bounds_right, particles_right = read(right)
    np.testing.assert_allclose(bounds_left, bounds_right, atol=1e-8, rtol=0)
    np.testing.assert_allclose(particles_left, particles_right, atol=1e-7, rtol=0)


def check_series(values, stage, n):
    fields = EQ if stage == "eq" else PULL
    columns = {name: values[:, i] for i, name in enumerate(fields)}
    assert (columns["N"] == n).all()
    assert (values[:, 9:13] > 0).all()
    np.testing.assert_allclose(values[:, 9], np.prod(values[:, 10:13], axis=1), rtol=1e-8)
    np.testing.assert_allclose(values[:, 8], values[:, 6]+values[:, 7], atol=0.12, rtol=1e-8)
    if np.any(np.abs(np.diff(values[:, 10:13], axis=0)/values[:-1, 10:13]) > 0.02):
        raise ValueError(f"A box dimension jumped in {stage}")
    if np.any(np.diff(columns["step"]) > 100):
        raise ValueError(f"Thermo sampling gap: {columns['step'][1:][np.diff(columns['step']) > 100]}")
    if stage == "pull":
        np.testing.assert_allclose(columns["strain"], columns["step"]*1e-6, atol=1e-10, rtol=0)
        np.testing.assert_allclose(columns["stress_GPa"], -columns["Pzz_bar"]/1e4, atol=1e-10)
        if columns["step"][0] != 0:
            raise ValueError("Loading reference frame is missing")
        np.testing.assert_allclose(columns["Lz_A"]/columns["Lz_A"][0]-1,
                                   columns["strain"], atol=1e-10)
