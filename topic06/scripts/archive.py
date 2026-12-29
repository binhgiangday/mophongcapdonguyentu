"""Prepare the published D35 NPT restart after validating the recorded state."""
import gzip
import shutil

import numpy as np

from md import CFG, INPUTS, OLD, ROOT, POT, atomic, digest, final_thermo, inspect, launch


def main():
    audit = ROOT / "live" / "audit"
    audit.mkdir(parents=True, exist_ok=True)
    compressed = OLD / "snapshot" / "eq.restart.gz"
    expected = (OLD / "snapshot" / "checkpoint.sha256").read_text().split()[0]
    if digest(compressed) != expected or digest(POT) != CFG["potential_sha256"]:
        raise ValueError("Archive checksum mismatch")
    restart = audit / "archive.restart"
    ready = audit / "archive-approved.json"
    if ready.exists():
        ready.unlink()
    with gzip.open(compressed, "rb") as source, restart.open("wb") as dest:
        shutil.copyfileobj(source, dest)
    step, info = inspect(restart, 123173, 2)
    assert step == 29000
    (audit / "restart-info.txt").write_text(info)
    output = audit / "readback.gz"
    launch(2, audit, "probe.in", dict(source=restart, inputs=INPUTS, potential=POT,
                                     sample=100, dt=0.001, output=output))
    old = np.loadtxt(OLD / "prod35-eq.csv", delimiter=",", skiprows=1)
    row = np.array(final_thermo(audit / "md.log", step))
    np.testing.assert_allclose(row[[0,2,6,7,8,3,4,5,10,11,12]], old[290], rtol=5e-8)
    with gzip.open(output, "rt") as stream:
        for _ in range(9):
            next(stream)
        frame = np.loadtxt(stream)
    assert len(frame) == 123173 and np.isfinite(frame).all()
    assert np.all(np.std(frame[:,5:], axis=0) > 1)
    atomic(ready, dict(sha256=digest(restart), source_sha256=expected, step=step))
    print(f"Verified D35 archive at step {step}: {restart}")


if __name__ == "__main__":
    main()
