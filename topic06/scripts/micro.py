"""Periodic, full-cell OVITO analysis of production frames and build controls."""
import argparse
import json

import numpy as np
from ovito.io import import_file
from ovito.modifiers import (AtomicStrainModifier, ConstructSurfaceModifier,
                             DislocationAnalysisModifier as DXA, PolyhedralTemplateMatchingModifier as PTM)
from ovito.pipeline import FileSource, Pipeline, StaticSource

from series import CASES, DATA, LIVE, ROOT, read_csv, save_csv, stages
from twins import twin_screen

PROBES = (2.8, 3.0, 3.3, 3.5)
RMSD = (0.08, 0.10, 0.14)


def minimum_image(frac):
    return frac - np.floor(frac+0.5)


def positions(data, center):
    matrix = np.asarray(data.cell[:,:3])
    fractional = np.linalg.solve(matrix, (np.asarray(data.particles.positions)-data.cell[:,3]).T).T
    return minimum_image(fractional-center) @ matrix.T


def measure_mesh(data, radius, center, porous):
    pipeline = Pipeline(source=StaticSource(data=data))
    pipeline.modifiers.append(ConstructSurfaceModifier(radius=radius, smoothing_level=0,
                                                        identify_regions=True))
    result = pipeline.compute()
    mesh = result.surfaces["surface"]
    volumes = np.array(mesh.regions["Volume"])/1000
    filled = np.array(mesh.regions["Filled"], dtype=bool)
    exterior = np.array(mesh.regions["Exterior"], dtype=bool)
    matrix = np.asarray(result.cell[:,:3])
    origin = np.asarray(result.cell[:,3])
    cell_volume = result.cell.volume/1000
    if not np.isclose(volumes.sum(), cell_volume, rtol=1e-6):
        raise ValueError("Surface regions do not partition the periodic box")
    region = mesh.locate_point(origin+matrix@center)
    row = dict(probe_A=radius, box_nm3=cell_volume, empty_regions=int((~filled).sum()),
               empty_total_nm3=volumes[~filled].sum(), central_nm3=None,
               region_status="dense control" if not porous else "center unresolved",
               center_fx=center[0], center_fy=center[1], center_fz=center[2])
    if not porous or region is None or region < 0 or filled[region]:
        return row, center
    faces = np.flatnonzero(np.asarray(mesh.faces["Region"]) == region)
    # A closed, localized surface must fit into a unique minimum-image footprint.
    vertex_ids = sorted({v for f in faces for v in mesh.get_face_vertices(int(f))})
    if exterior[region] or not vertex_ids:
        row["region_status"] = "central region exterior or unbounded"
        return row, center
    xyz = np.asarray(mesh.vertices["Position"])[vertex_ids]
    frac = np.linalg.solve(matrix, (xyz-origin).T).T
    relative = minimum_image(frac-center)
    if np.any(np.ptp(relative, axis=0) >= 0.95):
        row["region_status"] = "central region spans the periodic box"
        return row, center
    proposal = (center+relative.mean(axis=0)) % 1
    if mesh.locate_point(origin+matrix@proposal) == region:
        center = proposal
    extents = np.ptp(relative @ matrix.T, axis=0)/10
    row |= dict(central_nm3=volumes[region], region_id=int(region),
                region_status="one central region" if row["empty_regions"]==1 else "central with other voids",
                center_fx=center[0],center_fy=center[1],center_fz=center[2],
                extent_x_nm=extents[0],extent_y_nm=extents[1],extent_z_nm=extents[2])
    return row, center


def affine_reference(reference, current):
    data = reference.clone()
    a = np.asarray(reference.cell[:,:3])
    b = np.asarray(current.cell[:,:3])
    frac = np.linalg.solve(a,(np.asarray(reference.particles.positions)-reference.cell[:,3]).T).T
    data.particles_.positions_[:] = np.asarray(current.cell[:,3]) + frac@b.T
    data.cell_[:] = current.cell[:]
    return data


def regions(r, radius):
    distance = np.linalg.norm(r, axis=1)
    cosine = np.divide(abs(r[:,2]), distance, out=np.zeros_like(distance), where=distance>0)
    far = distance >= 0.45*min(118.944,158.592)
    for depth in (4,5,6):
        shell = (distance >= radius)&(distance < radius+depth)
        yield depth, "equator", shell&(cosine<=0.30)
        yield depth, "pole", shell&(cosine>=0.85)
        yield depth, "remote", far


def normalized_sigma(data, thermo, omega):
    virial = np.asarray(data.particles["c_s[3]"])
    np.testing.assert_allclose(data.cell.volume, thermo[9], rtol=1e-10)
    np.testing.assert_allclose(virial.sum()/data.cell.volume, -thermo[15], atol=2e-5, rtol=1e-9)
    return virial/(1e4*omega)


def run(case, limit, built, append):
    seed = 84532
    radius = float(next(row["R_A"] for row in read_csv(DATA/"geometry.csv") if row["case"] == case))
    n = int(next(row["N"] for row in read_csv(DATA/"geometry.csv") if row["case"] == case))
    base = LIVE/case
    if built:
        paths = {0: base/"build.data"}
    else:
        thermo, paths = stages(case, "pull")
    paths = {step: file for step,file in sorted(paths.items()) if limit is None or step<=limit}
    if not paths:
        print(f"{case}: no requested frames")
        return
    if 0 not in paths:
        raise ValueError(f"{case}: missing initial frame")
    probe_rows, ptm_rows, dxa_rows, lines, stress_rows, twin_rows = [], [], [], [], [], []
    centers = {probe: np.full(3,0.5) for probe in PROBES}
    omega = 3.304**3/2
    omega_src = "unrelaxed dense lattice"
    dense = LIVE/"D00"/"eq"/"done.json"
    if dense.exists():
        d0 = json.loads(dense.read_text())
        omega = d0["volume_A3"]/d0["N"]
        omega_src = "equilibrated D00 volume/N"
    reference_path = paths[0]
    reference_pipeline = import_file(str(reference_path))
    reference = reference_pipeline.compute()
    v0 = None
    gallery = LIVE/"panels"/case
    gallery.mkdir(parents=True, exist_ok=True)
    if append and not built:
        archive = {name: DATA/f"{case}-{name}.csv"
                   for name in ("mesh","ptm","dxa","lines","region-stress","twin-screen")}
        if not all(path.is_file() for path in archive.values()):
            raise ValueError("Append requires a complete previously exported microstructure batch")
        probe_rows, ptm_rows, dxa_rows, lines, stress_rows, twin_rows = [
            read_csv(path) for path in archive.values()]
        last = int(ptm_rows[-1]["step"])
        if any(paths.get(int(row["step"])) != ROOT/row["source"] for row in ptm_rows):
            raise ValueError("Archived frame lineage changed; rerun the complete batch")
        if stress_rows and float(stress_rows[0]["omega_A3"]) != omega:
            raise ValueError("Stress normalization changed; rerun without --append")
        for row in probe_rows:
            if row["probe_A"]=="3.3":
                centers[3.3]=np.array([float(row["center_"+axis]) for axis in ("fx","fy","fz")])
                if row["step"]=="0" and row["central_nm3"]:
                    v0=float(row["central_nm3"])
        paths={step:path for step,path in paths.items() if step>last}
    fields = ["case","seed","step","strain","source"]
    for step,path in paths.items():
        pipeline = import_file(str(path))
        data = pipeline.compute()
        assert data.particles.count == n and all(data.cell.pbc)
        if not built:
            assert data.attributes["Timestep"] == step
        common = dict(case=case, seed=seed, step=step, strain=step*1e-6,
                      source=path.relative_to(ROOT).as_posix())
        baseline = None
        for probe in PROBES if step==0 else (3.3,):
            result, centers[probe] = measure_mesh(data, probe, centers[probe], radius>0)
            if probe==3.3:
                if step==0:
                    v0 = result["central_nm3"]
                baseline = result["central_nm3"]
                if baseline and v0:
                    result["V_V0"] = baseline/v0
                result["box_V_V0"] = data.cell.volume/reference.cell.volume
                if step and baseline:
                    affine, _ = measure_mesh(affine_reference(reference,data), probe,
                                              np.full(3,0.5), radius>0)
                    if affine["central_nm3"] and v0:
                        result["affine_V_V0"] = affine["central_nm3"]/v0
            probe_rows.append(common | result)
        print(f"{case} step {step}: central V={baseline} nm^3", flush=True)
        if built:
            continue
        center = centers[3.3]
        stress = normalized_sigma(data, thermo[step][0], omega)
        lengths = np.diag(data.cell[:,:3])
        offsets = positions(data, center)
        reference_offsets = offsets*np.diag(reference.cell[:,:3])/lengths
        if radius:
            for width,label,mask in regions(reference_offsets, radius):
                values = stress[mask]
                record = common | dict(region=label, shell_A=width, N=len(values), omega_A3=omega,
                                       omega_source=omega_src)
                if len(values):
                    record |= dict(mean_GPa=values.mean(), p05_GPa=np.quantile(values,0.05),
                                   median_GPa=np.median(values), p95_GPa=np.quantile(values,0.95))
                stress_rows.append(record)
        pipeline.modifiers.append(PTM(output_orientation=True,output_rmsd=True,rmsd_cutoff=0))
        ptm = pipeline.compute()
        fits = np.array(ptm.particles["Structure Type"])
        rms = np.asarray(ptm.particles["RMSD"])
        bcc = fits == int(PTM.Type.BCC)
        counts = {f"BCC_{cutoff:.2f}": int(np.sum(bcc&(rms<=cutoff))) for cutoff in RMSD}
        ptm_rows.append(common | counts | dict(N=n, BCC_unfiltered=int(bcc.sum())))
        if step:
            strain_pipeline = import_file(str(path))
            strain_reference = FileSource()
            strain_reference.load(str(reference_path))
            strain_mod = AtomicStrainModifier(cutoff=4.0, output_nonaffine_squared_displacements=True)
            strain_mod.reference = strain_reference
            strain_pipeline.modifiers.append(strain_mod)
            deformation = strain_pipeline.compute().particles
            shear = np.asarray(deformation["Shear Strain"])
            d2 = np.asarray(deformation["Nonaffine Squared Displacement"])
        else:
            shear = d2 = None
        q = np.asarray(ptm.particles["Orientation"])
        valid = bcc & (rms<=0.10)
        diagnostic = twin_screen(q, valid, offsets, shear, d2)
        if shear is not None:
            diagnostic |= dict(cell_shear_p95=np.nanquantile(shear,0.95),
                               cell_D2_A2_p95=np.nanquantile(d2,0.95))
        twin_rows.append(common | diagnostic)
        pipeline.modifiers.append(DXA(input_crystal_structure=DXA.Lattice.BCC))
        dxa = pipeline.compute()
        segments = []
        loop111 = 0
        for line in dxa.dislocations.lines:
            b = line.true_burgers_vector
            half111 = np.allclose(abs(b),0.5)
            closed = line.is_loop and not line.is_infinite_line
            loop111 += int(closed and half111)
            pts = np.asarray(line.points)
            frac = (pts-data.cell[:,3])/lengths
            pts = minimum_image(frac-center)*lengths
            near = np.min(np.linalg.norm(pts,axis=1))
            lines.append(common | dict(id=line.id,bx=b[0],by=b[1],bz=b[2],length_nm=line.length/10,
                                        loop=closed,periodic=line.is_infinite_line,
                                        half111=half111,min_center_nm=near/10))
            segments.extend((a,b) for a,b in zip(pts[:-1],pts[1:]) if np.all(abs(a-b)<lengths/2))
        attrs = dxa.attributes
        total = attrs["DislocationAnalysis.total_line_length"]/10
        dxa_rows.append(common | dict(total_nm=total, density_nm_2=total/(data.cell.volume/1000),
             half111_nm=attrs["DislocationAnalysis.length.1/2<111>"]/10,
             b100_nm=attrs["DislocationAnalysis.length.<100>"]/10,
             b110_nm=attrs["DislocationAnalysis.length.<110>"]/10,
             other_nm=attrs["DislocationAnalysis.length.other"]/10, loops111=loop111))
        display = (abs(offsets[:,1])<=2.6)|(abs(offsets[:,2])<=2.6)
        np.savez_compressed(gallery/f"{step}.npz", points=offsets[display]/10, sigma=stress[display],
                            bcc=valid[display], segments=np.asarray(segments).reshape(-1,2,3)/10)
    extras = ["probe_A","box_nm3","empty_regions","empty_total_nm3","central_nm3","region_status"]
    outputs = [("build-mesh" if built else "mesh",probe_rows,extras)]
    if not built:
        outputs += [("ptm",ptm_rows,["N","BCC_unfiltered"]),
                    ("dxa",dxa_rows,["total_nm","density_nm_2","half111_nm","loops111"]),
                    ("lines",lines,["id","bx","by","bz","length_nm","loop","periodic","half111","min_center_nm"]),
                    ("region-stress",stress_rows,["region","N","shell_A","omega_A3","mean_GPa"]),
                    ("twin-screen",twin_rows,["candidate_atoms","status"])]
    for name,rows,extra in outputs:
        save_csv(DATA/f"{case}-{name}.csv", rows,
                 list(dict.fromkeys(fields+extra+[key for row in rows for key in row])))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("cases", choices=CASES, nargs="+")
    cli.add_argument("--through", type=int)
    cli.add_argument("--built", action="store_true")
    cli.add_argument("--append", action="store_true")
    opts = cli.parse_args()
    for case in opts.cases:
        run(case, opts.through, opts.built, opts.append)
