"""Integration test of NPT and tensile restarts with the real Ta1 potential."""
from pathlib import Path
import gzip
import re
import shutil
import sys
import tempfile

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from md import INPUTS, POT, ROOT, THERMO, final_thermo, inspect, launch


def compare(left, right):
    np.testing.assert_allclose(left, right, rtol=1e-7, atol=1e-5)


def run(root):
    rank = 2
    n = 2 * 6 * 6 * 8
    build = root / "build"
    build.mkdir()
    launch(rank, build, "build.in", dict(a=3.304, nx=6, ny=6, nz=8, radius=0))
    common = dict(inputs=INPUTS, potential=POT, seed=84532, dt=0.001, sample=10,
                  checkpoint=100, frame=100)

    def stage(name, phase, source, fresh, target, **parameters):
        work = root / name
        work.mkdir()
        launch(rank, work, phase + ".in",
               common | dict(source=source, fresh=fresh, target=target) | parameters)
        assert inspect(work / "end.tmp", n, rank)[0] == target
        return work

    ref_eq = stage("eq_continuous", "eq", build / "build.data", 1, 200)
    first_eq = stage("eq_first", "eq", build / "build.data", 1, 100)
    joined_eq = stage("eq_resume", "eq", first_eq / "end.tmp", 0, 200)
    lz0 = final_thermo(ref_eq / "md.log", 200)[12]
    compare(final_thermo(ref_eq / "md.log", 200), final_thermo(joined_eq / "md.log", 200))
    assert "All restart file global fix info was re-assigned" in (joined_eq / "md.log").read_text()
    equilibrium = ref_eq / "end.tmp"
    ref_pull = stage("pull_continuous", "pull", equilibrium, 1, 300, L0=lz0, velocity=lz0*0.001)
    first_pull = stage("pull_first", "pull", equilibrium, 1, 100, L0=lz0, velocity=lz0*0.001)
    joined_pull = stage("pull_resume", "pull", first_pull / "end.tmp", 0, 300, L0=lz0, velocity=lz0*0.001)
    logfile = (joined_pull / "md.log").read_text()
    assert re.search(r"fix style: npt, fix ID: lat", logfile)
    assert "All restart file global fix info was re-assigned" in logfile
    reference = final_thermo(ref_pull / "md.log", 300)
    resumed = np.array(final_thermo(joined_pull / "md.log", 300))
    reference = np.array(reference)
    pressure_fields = [3, 4, 5, 15]
    np.testing.assert_allclose(reference[pressure_fields], resumed[pressure_fields], atol=0.05, rtol=0)
    np.testing.assert_allclose(reference[14], resumed[14], atol=5e-6, rtol=0)
    compare(np.delete(reference, pressure_fields+[14]), np.delete(resumed, pressure_fields+[14]))
    restart_row = np.array(final_thermo(first_pull / "md.log", 100))
    values = np.array([line.split() for line in THERMO.findall(logfile)[-1].splitlines()], float)
    np.testing.assert_array_equal(values[:, 0], np.arange(100, 301, 10))
    print("Boundary re-evaluation max pressure difference (bar):",
          np.max(abs(values[0, pressure_fields] - restart_row[pressure_fields])))
    np.testing.assert_allclose(values[:, 13], values[:, 0]*1e-6, atol=1e-12)
    np.testing.assert_allclose(values[:, 14], -values[:, 5]/1e4, atol=1e-12)
    with gzip.open(joined_pull / "frame.300.gz", "rt") as stream:
        header = [next(stream).strip() for _ in range(9)]
        values = np.loadtxt(stream)
    assert int(header[1]) == 300 and len(values) == n
    np.testing.assert_allclose(values[:, -1].sum()/reference[9], -resumed[15], atol=1e-6)
    print(f"PASS NPT and loading restart; N={n}; final strain={reference[13]:.9f}; "
          f"virial sum/V={values[:, -1].sum()/reference[9]:.9f} bar")


if __name__ == "__main__":
    area = ROOT / "live" / "tests"
    area.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=area) as folder:
        run(Path(folder))
