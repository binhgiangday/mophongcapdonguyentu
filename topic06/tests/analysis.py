"""Unit and production audit; synthetic arrays remain within this test."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"scripts"))
from evidence import assess, readiness
from analysis import elastic, first_peak, offset, smoothing
from series import CASES, DATA, read_csv
from twins import cubic_group, rotation


def test_mechanics():
    x = np.arange(201)/10000
    y = 0.01+120*x-100*np.maximum(x-0.011,0)
    fit = elastic(x,y,0.001,0.008)
    np.testing.assert_allclose(fit["E_GPa"],120,atol=1e-12)
    np.testing.assert_allclose(fit["intercept_GPa"],0.01,atol=1e-12)
    assert fit["points"]==71
    crossing = offset(x,y,fit,0.008)
    assert crossing is not None
    np.testing.assert_allclose(crossing, (0.0134, 0.01+120*0.0114),atol=1e-12)
    assert elastic(x[:50],y[:50],0.001,0.008) is None
    assert offset(x,120*x+0.01,fit,0.008) is None
    assert first_peak(x,smoothing(x,y),fit,0.008) is None
    s = np.minimum(120*x,1.56)-200*np.maximum(x-0.013,0)
    j = first_peak(x,smoothing(x,s),fit,0.008)
    assert j is not None and abs(x[j]-0.013)<0.0006
    for half_width in (0.0002,0.0005,0.001):
        k=round(half_width*10000)
        curve=smoothing(x,s,half_width)
        assert np.isnan(curve[:k]).all() and np.isnan(curve[-k:]).all()
        np.testing.assert_allclose(curve[k:-k],np.convolve(s,np.ones(2*k+1)/(2*k+1),"valid"))
    assert len(cubic_group())==24
    np.testing.assert_allclose(np.linalg.det(cubic_group()),1)
    matrix=rotation(np.array([1,1,1]),60)
    np.testing.assert_allclose(matrix.T@matrix,np.eye(3),atol=1e-14)


def test_evidence():
    peak = dict(first_peak_strain=0.101,first_peak_GPa=7.2)
    dxa = [dict(step=step,total_nm=length,half111_nm=length)
           for step,length in [(100000,0),(102000,2),(104000,3)]]
    assert "yield_GPa" not in assess({},dxa)
    assert "yield_GPa" not in assess(peak,dxa[:2])
    assert "yield_GPa" not in assess(peak,[dxa[0],dxa[1],dict(dxa[2],half111_nm=0)])
    assert assess(peak,dxa)["yield_GPa"]==7.2
    import tempfile
    with tempfile.TemporaryDirectory() as folder:
        stages = [dict(stage=stage,completed_step=step) for _ in range(4)
                  for stage,step in [("eq",30000),("pull",200000)]]
        gaps=readiness(stages,Path(folder))
        assert "D35 dxa coverage" in gaps and "loading" in gaps
        assert "final four-case manuscript and interpretation" in gaps


def test_production_tables():
    geometry = read_csv(DATA/"geometry.csv")
    assert [int(r["N"]) for r in geometry] == [124416,124303,123957,123173]
    for r in geometry:
        d = float(r["D_nm"])
        lengths = [float(r[key]) for key in ("Lx_A","Ly_A","Lz_A")]
        np.testing.assert_allclose(float(r["f_geo"]),np.pi*(10*d)**3/(6*np.prod(lengths)))
        np.testing.assert_allclose(float(r["f_del"]),int(r["deleted"])/124416)
    unrelaxed = DATA/"D00-build-mesh.csv"
    if unrelaxed.exists():
        control = read_csv(unrelaxed)
        assert sorted(float(r["probe_A"]) for r in control)==[2.8,3.0,3.3,3.5]
        assert all(r["empty_regions"]=="0" and not r["central_nm3"] for r in control)
    for case in CASES:
        load = DATA/f"{case}-pull.csv"
        if not load.exists():
            continue
        rows = read_csv(load)
        assert not any("pilot" in r["source"] for r in rows)
        steps = np.array([int(r["step"]) for r in rows])
        stresses = np.array([float(r["stress_GPa"]) for r in rows])
        np.testing.assert_allclose([float(r["strain"]) for r in rows],steps*1e-6,atol=1e-10)
        np.testing.assert_allclose(stresses,[-float(r["Pzz_bar"])/10000 for r in rows])
        if steps[-1] == 200000:
            np.testing.assert_allclose(float(rows[-1]["Lz_A"]),1.2*float(rows[0]["Lz_A"]),rtol=1e-9)
        summary = next(r for r in read_csv(DATA/"mechanics.csv") if r["case"]==case)
        np.testing.assert_allclose(float(summary["sampled_max_GPa"]),stresses.max())
        assert bool(summary["UTS_GPa"])==(steps[-1]==200000)
        mesh = DATA/f"{case}-mesh.csv"
        if mesh.exists():
            for r in read_csv(mesh):
                assert int(r["step"]) in steps
                if case == "D00":
                    assert not r["central_nm3"] and not r.get("V_V0")
                    if r["step"]=="0" and r["probe_A"]=="3.3" and r["empty_regions"]=="0":
                        assert float(summary["f_mesh"]) == float(summary["f_mesh_pct"]) == 0
                elif r["step"] == "0" and r["probe_A"] == "3.3" and r["central_nm3"]:
                    np.testing.assert_allclose(float(r["V_V0"]),1)


if __name__ == "__main__":
    test_evidence()
    test_mechanics()
    test_production_tables()
    print("PASS mechanics, periodic geometry, cubic symmetry and available production tables")
