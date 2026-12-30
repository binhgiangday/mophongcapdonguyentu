"""Export production thermo, diagnostics, and mechanical statistics."""
import json

import numpy as np
from scipy.signal import find_peaks

from evidence import corroborate
from series import CASES, DATA, EQ, LIVE, PULL, ROOT, check_series, read_csv, save_csv, stages

FIT_WINDOWS = ((0.001, 0.008), (0, 0.005), (0.002, 0.01))
SMOOTH_HALF_WIDTH = 0.0005
MIN_DROP_STRAIN = 0.001
DROP_SIGMA = 5
DROP_FLOOR_GPA = 0.10


def elastic(x, y, start, end):
    if x[0] > start+1e-10 or x[-1] < end-1e-10:
        return None
    mask = (x >= start-1e-10) & (x <= end+1e-10)
    x_fit, y_fit = x[mask], y[mask]
    if len(x_fit) < 3 or np.any(np.diff(x_fit) > 0.000101):
        return None
    slope, intercept = np.polyfit(x_fit, y_fit, 1)
    residual = y_fit - (slope*x_fit + intercept)
    sse = residual @ residual
    sst = ((y_fit-y_fit.mean())**2).sum()
    mid = len(x_fit)//2
    left_slope = np.polyfit(x_fit[:mid+1], y_fit[:mid+1], 1)[0]
    right_slope = np.polyfit(x_fit[mid:], y_fit[mid:], 1)[0]
    return dict(E_GPa=slope, intercept_GPa=intercept, points=len(x_fit),
                first_half_slope_GPa=left_slope, last_half_slope_GPa=right_slope,
                residual_sd_GPa=np.sqrt(sse/(len(x_fit)-2)),
                max_abs_residual_GPa=max(abs(residual)), R2=1-sse/sst if sst else np.nan)


def first_peak(x, smooth, fit, after):
    cutoff = max(DROP_FLOOR_GPA, DROP_SIGMA*fit["residual_sd_GPa"])
    finite = np.flatnonzero(np.isfinite(smooth))
    if len(finite) < 3:
        return None
    peaks, _ = find_peaks(smooth[finite], prominence=cutoff)
    for idx in finite[peaks]:
        if x[idx] <= after:
            continue
        below = (smooth[idx+1:] <= smooth[idx]-cutoff)
        bounds = np.flatnonzero(np.diff(np.r_[False, below, False])).reshape(-1, 2)
        if any(x[idx+end]-x[idx+start+1] >= MIN_DROP_STRAIN-1e-10 for start,end in bounds if end > start):
            return idx
    return None


def offset(x, y, fit, after):
    slope = fit["E_GPa"]
    if slope <= 0:
        return None
    line = slope*(x-0.002) + fit["intercept_GPa"]
    delta = y-line
    persistence = max(2*fit["residual_sd_GPa"], 0.01)
    for j in np.flatnonzero((delta[:-1] > 0) & (delta[1:] <= 0)):
        if x[j] < after-1e-10:
            continue
        tail = (x >= x[j+1]) & (x <= x[j+1]+MIN_DROP_STRAIN+1e-10)
        if x[-1] < x[j+1]+MIN_DROP_STRAIN-1e-10:
            continue
        if np.any(delta[tail] > persistence) or delta[tail].mean() >= -persistence:
            continue
        root = x[j] + (x[j+1]-x[j])*delta[j]/(delta[j]-delta[j+1])
        return root, slope*(root-0.002)+fit["intercept_GPa"]


def smoothing(x, y, half_width=SMOOTH_HALF_WIDTH):
    smooth = np.full(len(x), np.nan)
    for i, strain in enumerate(x):
        if strain-x[0] >= half_width-1e-10 and x[-1]-strain >= half_width-1e-10:
            smooth[i] = y[abs(x-strain) <= half_width+1e-10].mean()
    return smooth


def archived_eq():
    raw = read_csv(ROOT.parent/"results"/"prod35-eq.csv")
    result = {}
    for row in raw:
        numeric = [float(row[k]) for k in
                   "Step Temp Pxx Pyy Pzz PotEng KinEng TotEng Lx Ly Lz".split()]
        n = 123173
        volume = np.prod(numeric[8:11])
        values = np.array([numeric[0], n, *numeric[1:8], volume, *numeric[8:11]])
        result[int(row["Step"])] = values
    return result


def main():
    seed = 84532
    geom = {r["case"]: r for r in read_csv(DATA/"geometry.csv")}
    sensitivity = []
    manifest, summaries, fits, blocks, load_blocks = [], [], [], [], []
    checkpoint_ledger = DATA/"validated-checkpoints.csv"
    checkpoints = {(r["case"],r["stage"]): r for r in read_csv(checkpoint_ledger)} if checkpoint_ledger.exists() else {}
    for case in CASES:
        model = geom[case]
        n, d = int(model["N"]), float(model["D_nm"])
        model_fields = {k: model[k] for k in ("f_geo", "f_del", "f_geo_pct", "f_del_pct")}
        summary = dict(case=case, seed=seed, D_nm=d, N=n, **model_fields,
                       status="missing production loading", last_step=None, last_strain=None)
        initial_mesh = DATA/f"{case}-mesh.csv"
        if initial_mesh.exists():
            baseline = next((r for r in read_csv(initial_mesh)
                             if r["step"]=="0" and r["probe_A"]=="3.3"), None)
            if baseline is not None and baseline["central_nm3"]:
                summary["f_mesh"] = float(baseline["central_nm3"])/float(baseline["box_nm3"])
                summary["f_mesh_pct"] = 100*summary["f_mesh"]
            elif (case=="D00" and baseline and baseline["region_status"]=="dense control"
                  and int(baseline["empty_regions"])==0 and float(baseline["empty_total_nm3"])==0):
                # Measured zero initial porosity. There is no central V0 for normalization.
                summary.update(f_mesh=0.0, f_mesh_pct=0.0)
        for stage, fields in (("eq", EQ), ("pull", PULL)):
            by_step, frames = stages(case, stage)
            stage_dir = LIVE/case/stage
            root_done = stage_dir/"done.json"
            observed = max(by_step, default=None)
            verified = None
            state = "chưa chạy"
            record = None
            expected_target = 30000 if stage == "eq" else 200000
            if observed is not None:
                state = "đang chạy"
            if root_done.exists():
                record = json.loads(root_done.read_text())
                verified = record["step"]
                assert observed == verified == expected_target
                state = "hoàn tất đã kiểm tra"
            checkpoint = checkpoints.get((case,stage),{})
            fail_logs = [p for p in stage_dir.glob("part-*/screen.log")
                         if "ERROR:" in p.read_text()]
            last_dirs = sorted(stage_dir.glob("part-*"))
            if fail_logs and last_dirs and sorted(fail_logs)[-1].parent == last_dirs[-1] and not record:
                state = "thất bại"
            manifest.append(dict(case=case, seed=seed, stage=stage, status=state,
                                 observed_step=observed, completed_step=verified,
                                 frames=len(frames), location=str(stage_dir.relative_to(ROOT)),
                                 last_verified_step=int(checkpoint["step"]) if checkpoint else None,
                                 verified_checkpoint=checkpoint.get("restart"),
                                 verified_sha256=checkpoint.get("sha256"),
                                 commit_base="942c258", resume=f"topic06/task run {case}",
                                 evidence=str(root_done.relative_to(ROOT)) if record else None,
                                 restart=record["restart"] if record else None,
                                 restart_sha256=record["sha256"] if record else None))
            if not by_step:
                continue
            origin = {step: path.relative_to(ROOT).as_posix() for step, (_,path) in by_step.items()}
            values = {step: sample for step, (sample,_) in by_step.items()}
            if case == "D35" and stage == "eq" and min(values) == 29000:
                previous = archived_eq()
                for step in set(previous) & set(values):
                    np.testing.assert_allclose(previous[step], values[step], rtol=1e-7, atol=1e-5)
                values = previous | values
                origin = {step:"results/prod35-eq.csv" for step in previous} | origin
            ordered = sorted(values)
            raw = np.stack([values[step] for step in ordered])
            check_series(raw, stage, n)
            records = [dict(zip(fields, row)) | dict(step=step, time_ps=step*0.001,
                        case=case, seed=seed, source=origin[step]) for step,row in zip(ordered,raw)]
            save_csv(DATA/f"{case}-{stage}.csv", records, ["case","seed",*fields,"time_ps","source"])
            if stage == "eq":
                for start in range(0, 30000, 5000):
                    subset = raw[(raw[:,0] > start) & (raw[:,0] <= start+5000)]
                    if len(subset) != 50:
                        continue
                    row = dict(case=case, seed=seed, end_ps=(start+5000)/1000, samples=len(subset))
                    for key, i in (("temperature_K",2),("Pxx_bar",3),("Pyy_bar",4),("Pzz_bar",5),
                                   ("PE_eV",6),("volume_A3",9),("Lz_A",12)):
                        row[key+"_mean"], row[key+"_std"] = subset[:,i].mean(), subset[:,i].std(ddof=1)
                    blocks.append(row)
                continue
            if root_done.exists() and not {0, 200000}.issubset(frames):
                raise ValueError(f"End frame missing in {case}")
            frame_gaps = [f"{a}-{b}" for a,b in zip(sorted(frames), sorted(frames)[1:]) if b-a > 2000]
            manifest[-1]["frame_gaps"] = frame_gaps
            for start in range(0, int(raw[-1,0]), 5000):
                segment = raw[(raw[:,0] > start) & (raw[:,0] <= start+5000)]
                if len(segment) == 50:
                    load_blocks.append(dict(case=case, seed=seed, end_ps=(start+5000)/1000,
                        temperature_K_mean=segment[:,2].mean(), temperature_K_std=segment[:,2].std(ddof=1),
                        Pxx_bar_mean=segment[:,3].mean(), Pyy_bar_mean=segment[:,4].mean(),
                        Pxx_bar_std=segment[:,3].std(ddof=1), Pyy_bar_std=segment[:,4].std(ddof=1)))
            x,y = raw[:,13], raw[:,14]
            smooth = smoothing(x,y)
            save_csv(DATA/f"{case}-smoothed.csv",
                     (dict(case=case, seed=seed, step=int(s), strain=e, smooth_GPa=v)
                      for s,e,v in zip(raw[:,0],x,smooth) if np.isfinite(v)),
                     ["case","seed","step","strain","smooth_GPa"])
            top = int(np.argmax(y))
            summary |= dict(status="complete" if record else "partial production",
                            last_step=int(raw[-1,0]), last_strain=x[-1],
                            sampled_max_GPa=y[top], sampled_max_strain=x[top])
            if record:
                summary |= dict(UTS_GPa=y[top], UTS_strain=x[top])
            for start,end in FIT_WINDOWS:
                result = elastic(x,y,start,end)
                fit_record = dict(case=case, seed=seed, start_strain=start, end_strain=end,
                                  status="valid window" if result else "window unavailable")
                if result:
                    crossing = offset(x,y,result,end)
                    if crossing:
                        fit_record |= dict(offset_strain=crossing[0], offset_GPa=crossing[1])
                    fit_record |= result
                    if (start,end) == FIT_WINDOWS[0]:
                        for width in (0.0002, SMOOTH_HALF_WIDTH, 0.001):
                            curve = smooth if width == SMOOTH_HALF_WIDTH else smoothing(x,y,width)
                            peak = first_peak(x,curve,result,end)
                            sensitivity.append(dict(case=case, seed=seed, span_pct=200*width,
                                points=round(2*width/0.0001)+1, last_step=int(raw[-1,0]),
                                threshold_GPa=max(DROP_FLOOR_GPA,DROP_SIGMA*result["residual_sd_GPa"]),
                                first_peak_strain=x[peak] if peak is not None else None,
                                first_peak_GPa=curve[peak] if peak is not None else None))
                        candidate = first_peak(x,smooth,result,end)
                        summary |= dict(E_GPa=result["E_GPa"], E_status="provisional pending mechanism check")
                        if candidate is not None:
                            summary |= dict(first_peak_GPa=smooth[candidate], first_peak_strain=x[candidate])
                        if crossing:
                            summary |= dict(offset_strain=crossing[0],offset_GPa=crossing[1])
                fits.append(fit_record)
        summary.update(corroborate(summary,frames))
        if "E_GPa" in summary:
            # Check both structural screens only within the fitted interval.
            for kind, key in (("dxa","total_nm"),("twin-screen","candidate_atoms")):
                file = DATA/f"{case}-{kind}.csv"
                if not file.exists():
                    break
                screened={int(r["step"]):float(r[key]) for r in read_csv(file)
                          if frames.get(int(r["step"]))==ROOT/r["source"]}
                if any(screened.get(i)!=0 for i in range(2000,8001,2000)):
                    break
            else:
                summary["E_status"]="apparent slope; no sampled DXA or twin candidates in fit window"
            summary["offset_status"]="sustained crossing" if "offset_GPa" in summary else "no validated sustained crossing"
        summaries.append(summary)
    control = summaries[0]
    for row in summaries:
        for key in ("E_GPa","yield_GPa","UTS_GPa"):
            if key in control and key in row and control[key]:
                row["reduction_"+key] = control[key] - row[key]
                row["reduction_pct_"+key] = 100*(1 - row[key]/control[key])
    for fit in fits:
        if "E_GPa" in fit:
            ref=next((r for r in fits if r["case"]=="D00" and r["start_strain"]==fit["start_strain"]
                      and r["end_strain"]==fit["end_strain"] and r.get("E_GPa")),None)
            if ref:
                fit["reduction_pct_E_GPa"]=100*(1-fit["E_GPa"]/ref["E_GPa"])
    for name, rows, fields in (
        ("peak-sensitivity", sensitivity, ["case","seed","span_pct","points","last_step",
                                           "threshold_GPa","first_peak_strain","first_peak_GPa"]),
        ("npt-blocks", blocks, ["case","seed","end_ps","samples"]),
        ("lateral-blocks", load_blocks, ["case","seed","end_ps"]),
        ("mechanics", summaries, ["case","seed","D_nm","N","f_geo","f_del","f_geo_pct","f_del_pct",
                                  "f_mesh","f_mesh_pct","status","last_step","last_strain","E_GPa","E_status",
                                  "yield_GPa","yield_strain","offset_GPa","offset_strain","first_peak_GPa",
                                  "first_peak_strain","sampled_max_GPa","sampled_max_strain","UTS_GPa","UTS_strain"]),
        ("fit-sensitivity", fits, ["case","seed","start_strain","end_strain","status","E_GPa",
                                   "intercept_GPa","R2","points","residual_sd_GPa","max_abs_residual_GPa",
                                   "offset_GPa","offset_strain"]),
    ):
        save_csv(DATA/(name+".csv"), rows, list(dict.fromkeys(fields+[key for row in rows for key in row])))
    (ROOT/"manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2)+"\n")


if __name__ == "__main__":
    main()
