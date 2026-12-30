"""Reconcile the mechanical candidate with independently sampled defect observations."""

from series import DATA, read_csv


def assess(summary, dxa):
    if "first_peak_strain" not in summary:
        return {"yield_status":"no sustained peak in available data"}
    peak = round(summary["first_peak_strain"]*1e6)
    frames = sorted(dxa,key=lambda r:int(r["step"]))
    before = [r for r in frames if peak-4000 <= int(r["step"]) < peak]
    after = [r for r in frames if peak <= int(r["step"]) <= peak+4000]
    if not before or len(after)<2:
        return {"yield_status":"insufficient bracketing DXA frames"}
    window = [before[-1], *after[:2]]
    steps = [int(r["step"]) for r in window]
    if max(b-a for a,b in zip(steps,steps[1:]))>2000:
        return {"yield_status":"gap in bracketing DXA frames"}
    if float(window[0]["total_nm"])>0 or any(float(r["half111_nm"])<=0 for r in window[1:]):
        return {"yield_status":"no new persistent half-111 DXA signal across peak"}
    return dict(yield_status="operational peak with persistent DXA onset",
                yield_GPa=summary["first_peak_GPa"],yield_strain=summary["first_peak_strain"],
                yield_evidence_steps=",".join(map(str,steps)))


def corroborate(summary, frames):
    case = summary["case"]
    path = DATA/f"{case}-dxa.csv"
    evidence = read_csv(path) if path.exists() else []
    for record in evidence:
        step = int(record["step"])
        if (record["case"]!=case or int(record["seed"])!=summary["seed"] or
                frames.get(step)!=DATA.parent/record["source"]):
            return {"yield_status":"DXA lineage mismatch"}
    return assess(summary,evidence)


def readiness(manifest, data=DATA):
    """List missing requirements separately from negative observations."""
    missing = []
    if len(manifest)!=8 or any(r["completed_step"] != (30000 if r["stage"]=="eq" else 200000)
                               or r.get("frame_gaps") for r in manifest):
        missing.append("MD endpoints or frame continuity")
    cases = ("D00","D15","D25","D35")
    if {(m.get("case"),m.get("stage")) for m in manifest}!={(c,s) for c in cases for s in ("eq","pull")}:
        missing.append("unique case and stage records")
    if any(m.get("last_verified_step")!=m.get("completed_step") or not m.get("verified_sha256")
           or m.get("verified_sha256")!=m.get("restart_sha256") or
           (m["stage"]=="pull" and m.get("frames")!=101) for m in manifest):
        missing.append("restart identity or frame count")
    for case in cases:
        for kind in ("mesh","ptm","dxa","twin-screen","region-stress"):
            if case=="D00" and kind=="region-stress":
                continue
            path = data/f"{case}-{kind}.csv"
            rows = read_csv(path) if path.is_file() else []
            if kind=="mesh":
                probes = {float(r["probe_A"]) for r in rows if int(r["step"])==0}
                if not {2.8,3.0,3.3,3.5}<=probes:
                    missing.append(f"{case} probe controls")
                rows = [r for r in rows if float(r["probe_A"])==3.3]
            if not set(range(0,200001,2000))<={int(r["step"]) for r in rows}:
                missing.append(f"{case} {kind} coverage")
    for stem in ("mechanics","fit-sensitivity","peak-sensitivity","events","void-growth","lateral-blocks","npt-blocks"):
        path=data/f"{stem}.csv"
        if not path.exists() or not set(cases)<={r["case"] for r in read_csv(path)}:
            missing.append(stem)
    for name,expected in (("fit-sensitivity",3),("peak-sensitivity",3),("npt-blocks",6),("lateral-blocks",40)):
        path=data/f"{name}.csv"
        if path.is_file() and any(sum(r["case"]==case for r in read_csv(path))!=expected for case in cases):
            missing.append(name+" incomplete windows")
    if (data/"mechanics.csv").is_file():
        for r in read_csv(data/"mechanics.csv"):
            if not all(r.get(k) for k in ("E_GPa","UTS_GPa","f_mesh","yield_status","offset_status")):
                missing.append(r["case"]+" incomplete mechanics")
    if (data/"events.csv").is_file():
        for r in read_csv(data/"events.csv"):
            if r.get("analyzed_frames")!="101":
                missing.append(r["case"]+" incomplete events")
            if r.get("confirmed_twin_step") and not (data/(r["case"]+"-bands.csv")).exists():
                missing.append(r["case"]+" band evidence")
    for stem in ["loading","fit-offset","porosity-effects","microstructure","npt","build-xz",
                 "same-strain-200000",*[f"{case}-slices-{step:06}" for case in cases for step in (0,200000)]]:
        if any(not (data.parent/"figures"/f"{stem}.{suffix}").is_file() for suffix in ("pdf","png")):
            missing.append(stem)
    report = data.parent/"report"/"report.tex"
    if not report.exists() or "progress report" in report.read_text().lower():
        missing.append("final four-case manuscript and interpretation")
    return missing
