"""Collate frame-resolved observations and generate the report's LaTeX tables."""
import json

from evidence import readiness
from series import CASES, DATA, ROOT, read_csv, save_csv


def rows(name):
    file = DATA/f"{name}.csv"
    return read_csv(file) if file.exists() else []


def number(v, digits=3, scale=1):
    return f"{float(v)*scale:.{digits}f}" if v not in ("",None) else "--"


def macro(name, content):
    return rf"\newcommand{{\{name}}}{{{content}}}"


def main():
    manifest = json.loads((ROOT/"manifest.json").read_text())
    summaries = {row["case"]:row for row in rows("mechanics")}
    checkpoints = {(r["case"], r["stage"]): r for r in rows("validated-checkpoints")}
    milestones = {(r["case"],r["stage"]):r for r in manifest}
    doc, events, growth = [], [], []

    table, mech_table, probe_table, event_table = [], [], [], []
    for case in CASES:
        r=summaries[case]
        eq=milestones[(case,"eq")]
        pull=milestones[(case,"pull")]
        cp=checkpoints.get((case,"pull"),{})
        mesh=[a for a in rows(f"{case}-mesh") if a["probe_A"]=="3.3"]
        base=next((a for a in mesh if a["step"]=="0"), None)
        value = base["central_nm3"] if base else None
        dxa=rows(f"{case}-dxa")
        twin=rows(f"{case}-twin-screen")
        bands=rows(f"{case}-bands")
        confirmed=next((int(b["step"]) for b in bands if b["passes_geometry"]=="True"
                        and float(b["prior_overlap"])>=0.7),None)
        twin_onset=confirmed-2000 if confirmed else None
        first_line=next((a for a in dxa if float(a["total_nm"])>0),None)
        first_before=None
        if first_line:
            first_before=max((int(a["step"]) for a in dxa if int(a["step"])<int(first_line["step"])),default=None)
        first_loop=next((a for a in dxa if int(a["loops111"])>0),None)
        growth_data=[a for a in mesh if a.get("V_V0")]
        max_void=max(growth_data,key=lambda a:float(a["V_V0"]),default=None)
        final_void=next((a for a in growth_data if a["step"]=="200000"),{})
        status="sampled" if mesh else "missing production frames"
        region_stress=rows(f"{case}-region-stress")
        for a in region_stress:
            if a["region"]!="equator" or a["shell_A"]!="5":
                continue
            far=next(k for k in region_stress if k["region"]=="remote" and
                     k["step"]==a["step"] and k["shell_A"]=="5")
            if abs(float(far["mean_GPa"])) >= 0.5:
                a["K"]=float(a["mean_GPa"])/float(far["mean_GPa"])
        save_csv(DATA/f"{case}-K.csv",(a for a in region_stress if "K" in a),
                 list(dict.fromkeys([*region_stress[0],"K"])) if region_stress else ["case","step","K"])
        events.append(dict(case=case,seed=r["seed"],status=status,analyzed_frames=len(mesh),
                           first_peak_step=round(float(r["first_peak_strain"])*1e6)
                               if r["first_peak_strain"] else None,
                           first_nonzero_DXA_step=first_line["step"] if first_line else None,
                           previous_DXA_step=first_before,
                           first_closed_111_step=first_loop["step"] if first_loop else None,
                           confirmed_twin_step=twin_onset,confirmation_frame=confirmed,
                           max_V_V0_step=max_void["step"] if max_void else None))
        growth.append(dict(case=case,seed=r["seed"],status=status,V0_nm3=value,
                           max_V_V0=max_void["V_V0"] if max_void else None,
                           step_max=max_void["step"] if max_void else None,V_V0_at_20pct=final_void.get("V_V0")))
        end_strain=number(r["last_strain"],2,100)
        table.append(" & ".join([case,r["N"],number(r["f_geo_pct"]),number(r["f_del_pct"]),
                        str(eq["completed_step"] or "--"),end_strain,str(cp.get("step","--"))])+r" \\")
        mech_table.append(" & ".join([case,number(r["f_mesh_pct"]),number(r["E_GPa"]),
                            number(r["yield_GPa"]),number(r["offset_GPa"]),
                            number(r["first_peak_GPa"]),number(r["sampled_max_GPa"]),number(r["UTS_GPa"])])+r" \\")
        if case == "D35":
            band_table=[]
            for b in bands:
                if int(b["step"])<=114000 and int(b["atoms"])>=500:
                    band_table.append(" & ".join([b["step"],b["plane"],b["direction"],b["atoms"],
                                      number(b["normal_error_deg"],2),number(b["shear_angle_deg"],2),
                                      number(b["prior_overlap"],3)])+r" \\")
            doc.append(macro("BandsTable","\n".join(band_table)))
            for m in rows("D35-mesh"):
                if m["step"]=="0":
                    probe_table.append(f"{m['probe_A']} & {number(m['central_nm3'])} & {m['empty_regions']}"+r" \\")
            chosen=[a for a in region_stress if a["step"]=="0" and a["shell_A"]=="5"]
            zones={a["region"]:a for a in chosen}
            late_zones={a["region"]:a for a in region_stress
                        if mesh and a["step"]==mesh[-1]["step"] and a["shell_A"]=="5"}
            control=rows("D00-build-mesh")
            doc.extend([macro("DMaxStrain",end_strain),
                        macro("DMaxStress",number(r["sampled_max_GPa"])),
                        macro("DMaxAt",number(r["sampled_max_strain"],2,100)),
                        macro("DLastRatio",number(mesh[-1].get("V_V0"),5) if mesh else "--"),
                        macro("DLastBox",number(mesh[-1].get("box_V_V0"),5) if mesh else "--"),
                        macro("DLastK",number(late_zones.get("equator",{}).get("K"))),
                        macro("DPeakStatus",r["yield_status"]),
                        macro("DZeroMesh",number(value)),
                        macro("DAnalyzedFrames",str(len(mesh))),
                        macro("DLastFrame",mesh[-1]["step"] if mesh else "--"),
                        macro("DMaxRatio",number(max_void["V_V0"],5) if max_void else "--"),
                        macro("DEquator",number(zones.get("equator",{}).get("mean_GPa"))),
                        macro("DRemote",number(zones.get("remote",{}).get("mean_GPa"))),
                        macro("DPoles",number(zones.get("pole",{}).get("mean_GPa"))),
                        macro("DLatestEquator",number(late_zones.get("equator",{}).get("mean_GPa"))),
                        macro("DLatestRemote",number(late_zones.get("remote",{}).get("mean_GPa"))),
                        macro("DLatestAffine",number(mesh[-1].get("affine_V_V0"),5) if mesh else "--"),
                        macro("DBuildControl",str(max((int(r["empty_regions"]) for r in control),default=0))),
                        macro("DHighestDXA",number(max((float(a["total_nm"]) for a in dxa),default=None))),
                        macro("DHighestTwin",str(max((int(a["candidate_atoms"] or 0) for a in twin),default=0)))])
        last_mesh=mesh[-1]["step"] if mesh else "--"
        if not dxa:
            event_table.append(case + r" & \multicolumn{6}{c}{Awaiting production frame analysis} \\")
            continue
        event_table.append(" & ".join([case,last_mesh,str(first_before) if first_before is not None else "--",
                           first_line["step"] if first_line else "--",
                           first_loop["step"] if first_loop else "--", str(twin_onset or "--"),
                           max_void["step"] if max_void else "--"])+r" \\")
    comparison=[]
    volumes=[]
    for e in events:
        case=e["case"]
        m=summaries[case]
        comparison.append(" & ".join([case,number(m["first_peak_strain"],2,100),
            number(m["UTS_strain"],2,100),number(e["confirmed_twin_step"],1,0.0001),
            number(e["first_nonzero_DXA_step"],1,0.0001),number(m.get("reduction_pct_E_GPa")),
            number(m.get("reduction_pct_UTS_GPa"))])+r" \\")
    for g in growth:
        if g["case"]=="D00":
            continue
        last=next((r for r in rows(g["case"]+"-mesh") if r["step"]=="200000" and r["probe_A"]=="3.3"),{})
        volumes.append(" & ".join([g["case"],number(g["V0_nm3"]),number(g["max_V_V0"]),
            number(g["step_max"],1,0.0001),number(g["V_V0_at_20pct"]),
            number(last.get("affine_V_V0")),number(last.get("box_V_V0"))])+r" \\")
    doc.extend([macro("ComparisonTable","\n".join(comparison)),macro("GrowthTable","\n".join(volumes))])
    fit_table=[]
    for r in rows("fit-sensitivity"):
        if r["E_GPa"]:
            fit_table.append(" & ".join([r["case"],number(r["start_strain"],1,100)+"--"+
                 number(r["end_strain"],1,100),r["points"],number(r["E_GPa"]),
                 number(r["intercept_GPa"]),number(r["R2"],4),number(r["residual_sd_GPa"],4)])+r" \\")
    npt=rows("npt-blocks")
    d35=[r for r in npt if r["case"]=="D35"][-2:]
    npt_table = [" & ".join([r["end_ps"],*[number(r[key+"_mean"]) for key in
                   ("temperature_K","Pxx_bar","Pyy_bar","Pzz_bar","Lz_A")]])+r" \\" for r in d35]
    save_csv(DATA/"events.csv",events,list(events[0]))
    save_csv(DATA/"void-growth.csv",growth,list(growth[0]))
    doc.extend([macro("RunTable","\n".join(table)),macro("MechTable","\n".join(mech_table)),
                macro("ProbeTable","\n".join(probe_table)),macro("NPTTable","\n".join(npt_table)),
                macro("EventTable","\n".join(event_table)),macro("FitTable","\n".join(fit_table))])
    missing = readiness(manifest)
    (ROOT/"report"/"pending.json").write_text(json.dumps(missing, indent=2)+"\n")
    doc.insert(0,macro("ReportState","INCOMPLETE" if missing else "COMPLETE"))
    (ROOT/"report"/"results-auto.tex").write_text("\n".join(doc)+"\n")


if __name__ == "__main__":
    main()
