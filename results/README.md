# Topic 06 • Single-crystal Ta

[Scientific report](report.pdf) · [Mechanical results](pilot-summary.csv) · [Model inventory](models.csv) · [Regional stresses](pilot-regions.csv)

**Reduced pilot.** Four full-size geometries are supplied. Full-size NPT has begun for the 3.5 nm case. See progress.tex for the archived cutoff. Four 18×18×24 pilots use 1 fs steps, 1,500 NPT steps and 5,000 tension steps at 4×10¹⁰ s⁻¹. Each is a single realization. The full schedule is available separately.

## Reproduce

Use Bash from this directory in a fresh checkout with the parent project's environment prepared. The installed OVITO interpreter and the plotting interpreter are separate. Set PLOT_PY to a Python containing numpy, scipy, pandas and matplotlib before activation. The recorded versions were 2.3.5, 1.17.0, 2.2.3 and 3.10.8 respectively. The repository supplies OVITO 3.17.2, Atomsk beta 0.13.1 and LAMMPS 22 Jul 2025 update 4 with MPICH 4.3.2.

```bash
export PLOT_PY=/opt/codex/runtimes/codex-primary-runtime/dependencies/python/bin/python3
source ../activate.sh
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
# Optional fresh NIST copy
# curl -fLsO "$(cat source.url)"
sha256sum -c SHA256SUMS
python prepare.py
atomsk --create bcc 3.304 Ta -duplicate 36 36 48 ref.lmp -overwrite
for n in 1 2 3; do
  mpiexec -n "$n" lmp -in bench.in -log "bench$n.log"
done
series=pilot
bash run.sh "$series"
bash post.sh "$series"
for d in 0 15 25 35; do python control.py "$series$d"; done
"$PLOT_PY" figures.py "$series"
"$PLOT_PY" audit.py "$series"
"$PLOT_PY" tables.py  # pilot manuscript only
"$PLOT_PY" offset.py
pdflatex -halt-on-error report.tex
pdflatex -halt-on-error report.tex
```

To analyze the archived trajectories skip preparation, benchmark and run.sh. Rerunning MD replaces matching simulation files. Set series=full to run the requested 30,000 + 200,000 steps per case. Budget at least 12 hours plus I/O and post-processing on a similar machine. Full trajectory archives may exceed GitHub's per-file limit and are excluded from staging. The manuscript describes this specific pilot and must be revised for new runs.

## Files and conventions

* File suffixes 0, 15, 25 and 35 encode diameter in Å. Compressed LAMMPS inputs store all retained coordinates. The same central lattice site is used in both series.
* Loading CSVs include strain as a fraction, tensile Cauchy stress in GPa, temperature in K, energies in eV, pressures in bar and lengths in Å. Equilibration CSVs use LAMMPS metal units. Time in ps equals step × 0.001 within each stage.
* Gzip dump fields c_s[1..6] are xx, yy, zz, xy, xz, yz virial stress-volume in bar Å³. Divide by 10,000 and by 3.304³/2 for local GPa. Regional means use atoms selected in coordinates mapped back to the original box. The belt spans the first 5 Å beyond the nominal sphere with |z| < 4 Å. Remote means use r > 0.45 times the initial X length. The dense central sample is a geometric control.
* micro.csv records raw OVITO measurements. lines.csv contains one record per DXA segment and only a header if none were found. Blank onset and dense normalized volume fields indicate undefined values. control.csv records a separate affine diagnostic at selected strains. It is excluded from physical line and volume measurements.
* figures.py rebuilds the central cross sections from OVITO caches made by post.sh. audit.py checks frame counts, dimensions, steps, finite fields and particle counts against the logs and models. The report includes the actual LAMMPS input and driver. Benchmark timings vary with host load.

## Revision and long production queue

From results/, run `bash production.sh` once. It locks live/ and schedules 35, 0, 15, 25 in Å order. Two MPI ranks, no OpenMP oversubscription. Reinvoke after interruption in the same directory. The newest rotating restart is selected by modification time. In case of a truncated checkpoint, validate both with `mpiexec -n 2 lmp -log none -restart2info FILE` and move the invalid one aside. A complete stage ends with an atomic rename to .done. Keep the .length file for loading restarts. Separate per-invocation logs and gzip streams preserve earlier files. Deduplicate overlapping steps by keeping the latest invocation. Do not run the original full driver concurrently. live/ is transient and can grow by several GB.

To restore the archived NPT restart **only on a fresh checkout**, use the same LAMMPS build, then run

```bash
sha256sum -c snapshot/checkpoint.sha256
mkdir -p live
gzip -dc snapshot/eq.restart.gz >live/full35.eq.restart.a
bash production.sh
```

The snapshot log can extend beyond the saved restart. The saved file is the older completed rotation. Run bash smoke.sh for a separate small restart test. bash snapshot.sh refreshes the NPT archive while both rotations exist. The production driver uses constant box velocity from the equilibrated length to preserve engineering rate across restarts. Position dumps resolve the 8–16% interval every 500 steps, virials every 10,000 steps. The original micro.py assumes 21 frames and is for pilot files only.

Rebuild the review in results/ after sourcing ../activate.sh and setting PLOT_PY as above. Archived reverse logs can substitute for rerunning unload.sh.

```bash
bash screw.sh && python screw.py
python inspect_md.py
python mesh.py
python panels.py
python twins.py
bash unload.sh
python residual.py
"$PLOT_PY" analysis_plots.py
"$PLOT_PY" progress.py
bash build.sh
```

OVITO runs use the repository Vulkan environment. mesh.py replaces the preliminary frame in inspect_md.py with a cap-free view of the 20% surface. Unloading trajectories are deterministic replays, not independent seed replicates. D²min is the local least-squares residual sum in Å². Relative orientation is modulo cubic symmetry. Empty twin candidate tables contain only their headings.
