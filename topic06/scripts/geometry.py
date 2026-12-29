"""Validate the periodic BCC sites and compare them with the archived models."""
import csv
import gzip
import hashlib
from pathlib import Path

import numpy as np


def coordinates(path):
    reader = gzip.open if path.suffix == ".gz" else open
    with reader(path, "rt") as stream:
        for line in stream:
            if line.strip().endswith(" atoms"):
                count = int(line.split()[0])
            if line.startswith("Atoms"):
                break
        data_lines = (line for line in stream if line.strip())
        return np.loadtxt(data_lines, usecols=(2, 3, 4), max_rows=count)


def keys(positions, lattice, cells):
    scaled = positions * (2 / lattice)
    indices = np.rint(scaled).astype(int)
    if np.max(np.abs(scaled - indices)) > 1e-4:
        raise ValueError("Position outside the BCC lattice tolerance")
    return np.mod(indices, 2 * np.asarray(cells))


def signature(indices):
    return np.sort(np.ravel_multi_index(indices.T, tuple(indices.max(axis=0) + 1)))


def validate(case_dir, archived, cfg, case):
    a, cells = cfg["lattice_A"], np.asarray(cfg["cells"])
    box = a * cells
    radius = cfg["cases"][case]
    intact = keys(coordinates(case_dir / "intact.data"), a, cells)
    cut = keys(coordinates(case_dir / "build.data"), a, cells)
    expected = 2 * np.prod(cells)
    if len(intact) != expected or len(np.unique(signature(intact))) != expected:
        raise ValueError("Incomplete or duplicate crystal")
    if not np.all(intact % 2 == intact[:, :1] % 2):
        raise ValueError("Invalid BCC basis")
    distances = np.linalg.norm(intact * a / 2 - box / 2, axis=1)
    keep = (distances > radius) if radius else np.ones(expected, dtype=bool)
    old = keys(coordinates(archived), a, cells)
    if not np.array_equal(signature(cut), signature(intact[keep])):
        raise ValueError("Cavity does not match the required mask")
    if not np.array_equal(signature(cut), signature(old)):
        raise ValueError("Archived periodic site set differs")
    deleted = intact[~keep]
    if len(deleted) and not np.array_equal(signature(deleted), signature(2 * cells - deleted)):
        raise ValueError("Removed site set lacks inversion symmetry")
    removed = int(expected - len(cut))
    geo = 4 * np.pi * radius**3 / (3 * np.prod(box))
    fields = dict(case=case, D_nm=radius/5, R_A=radius, N_ref=expected, N=len(cut),
                  deleted=removed, Lx_A=box[0], Ly_A=box[1], Lz_A=box[2],
                  nearest_A=np.sqrt(3)*a/2, f_geo=geo, f_geo_pct=100*geo,
                  f_del=removed/expected, f_del_pct=100*removed/expected,
                  build_sha256=hashlib.sha256((case_dir/"build.data").read_bytes()).hexdigest(),
                  archived_sites_match=True)
    with (case_dir / "geometry.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fields)
        writer.writeheader()
        writer.writerow(fields)
