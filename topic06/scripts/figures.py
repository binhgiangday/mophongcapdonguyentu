"""Build publication plots and atomistic slices from validated production data."""
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from matplotlib.ticker import MaxNLocator
import numpy as np

from geometry import coordinates
from series import CASES, DATA, LIVE, ROOT, read_csv, save_csv

OUT = ROOT/"figures"
COLORS = dict(zip(CASES, ("#162b44","#177773","#a9581e","#7346a1")))
LABELS = dict(zip(CASES, ("D00 · 0 nm","D15 · 1.5 nm","D25 · 2.5 nm","D35 · 3.5 nm")))
plt.rcParams.update({"font.size":9,"axes.spines.top":False,"axes.spines.right":False,
                     "figure.constrained_layout.use":True,"pdf.fonttype":42})


def table(name):
    path = DATA/f"{name}.csv"
    return read_csv(path) if path.exists() else []


def arr(data, key):
    return np.array([float(row[key]) if row.get(key) else np.nan for row in data])


def save(fig,name):
    OUT.mkdir(exist_ok=True)
    fig.savefig(OUT/f"{name}.pdf",dpi=300)
    fig.savefig(OUT/f"{name}.png",dpi=300)
    plt.close(fig)


def geometries():
    figure, axes = plt.subplots(1,4,figsize=(9,3.4),sharex=True,sharey=True)
    length = np.array([118.944,118.944,158.592])
    for case,ax in zip(CASES,axes):
        path = LIVE/case/"build.data"
        if not path.exists():
            continue
        xyz = coordinates(path)
        xyz = ((xyz/length)%1-0.5)*length/10
        sel = abs(xyz[:,1])<=0.18
        ax.scatter(xyz[sel,0],xyz[sel,2],s=1.65,c=COLORS[case],rasterized=True,linewidths=0)
        ax.set(title=LABELS[case],xlabel="X (nm)",aspect="equal")
        ax.set_xlim(-6,6)
        ax.set_ylim(-8,8)
    axes[0].set_ylabel("Z (nm), loading axis")
    save(figure,"build-xz")


def equilibration():
    figure, axes = plt.subplots(2,2,figsize=(7.5,5.0),sharex=True)
    for case in CASES:
        rows = table(f"{case}-eq")
        if not rows:
            continue
        time = arr(rows,"time_ps")
        axes[0,0].plot(time,arr(rows,"temperature_K"),color=COLORS[case],label=LABELS[case],lw=0.9)
        axes[0,1].plot(time,arr(rows,"PE_eV")/arr(rows,"N"),color=COLORS[case],lw=0.9)
        for key,color in zip(("Pxx_bar","Pyy_bar","Pzz_bar"),("#326999","#bd6e33","#413052")):
            axes[1,0].plot(time,arr(rows,key)/1000,color=color,lw=0.7,label=key[:3])
        axes[1,1].plot(time,arr(rows,"volume_A3")/arr(rows,"volume_A3")[0],color=COLORS[case],lw=0.9)
    for ax,label in zip(axes.flat,("Temperature (K)","Potential energy (eV/atom)",
                                  "Normal pressure (kbar)","Box volume / build volume")):
        ax.set_ylabel(label)
        ax.grid(alpha=0.16)
    for ax in axes[1,:]:
        ax.set_xlabel("NPT time (ps)")
    axes[0,0].legend(frameon=False)
    handles, labels = axes[1,0].get_legend_handles_labels()
    axes[1,0].legend(handles[:3],labels[:3],frameon=False,ncol=3)
    save(figure,"npt")


def loading():
    figure, (ax,zoom) = plt.subplots(1,2,figsize=(8.0,3.5))
    for case in CASES:
        rows=table(f"{case}-pull")
        if not rows:
            continue
        x=100*arr(rows,"strain")
        y=arr(rows,"stress_GPa")
        summary=next(row for row in table("mechanics") if row["case"]==case)
        for panel in (ax,zoom):
            panel.plot(x,y,label=LABELS[case],color=COLORS[case],lw=1)
        smooth=table(f"{case}-smoothed")
        if smooth:
            ax.plot(100*arr(smooth,"strain"),arr(smooth,"smooth_GPa"),color=COLORS[case],lw=1.3,alpha=0.8)
        for marker,key in (("x","first_peak"),("o","offset"),("s","UTS")):
            if summary.get(key+"_strain"):
                ax.scatter(float(summary[key+"_strain"])*100,float(summary[key+"_GPa"]),
                           marker=marker,color=COLORS[case],zorder=5)
    ax.legend(frameon=False)
    ax.set(title="Production loading")
    zoom.set(xlim=(-0.01,1.05),title="Small-strain interval")
    limits = [line.get_ydata()[(line.get_xdata()<=1.05)&(line.get_xdata()>=-0.01)] for line in zoom.lines]
    if limits and any(len(x) for x in limits):
        ys = np.concatenate(limits)
        zoom.set_ylim(ys.min()-0.08,ys.max()+0.08)
    for panel in (ax,zoom):
        panel.set(xlabel="Engineering strain (%)",ylabel="Axial Cauchy stress (GPa)")
        panel.xaxis.set_major_locator(MaxNLocator(nbins=6))
        panel.grid(alpha=0.2)
    save(figure,"loading")


def mechanics():
    fits = table("fit-sensitivity")
    summaries = table("mechanics")
    main = [row for row in fits if row.get("E_GPa") and float(row["start_strain"])==0.001]
    if main:
        figure, axes = plt.subplots(1,len(main),figsize=(max(4,3*len(main)),3),squeeze=False)
        for ax, row in zip(axes.flat,main):
            case = row["case"]
            raw=table(f"{case}-pull")
            x=arr(raw,"strain")
            mask=x<=max(0.035,float(row.get("offset_strain") or 0)*1.2)
            e,b=float(row["E_GPa"]),float(row["intercept_GPa"])
            ax.plot(100*x[mask],arr(raw,"stress_GPa")[mask],c=COLORS[case],lw=1,label="MD")
            ax.plot([0.1,0.8],b+e*np.array([0.001,0.008]),c="#167167",lw=1.8,label="Elastic fit")
            ax.plot(100*x[mask],b+e*(x[mask]-.002),"--",c="#9d5b31",label="0.2% offset")
            ax.set(title=LABELS[case],xlabel="Engineering strain (%)",ylabel="Axial stress (GPa)")
            ax.legend(frameon=False,fontsize=8)
        save(figure,"fit-offset")
    if not any(row.get("E_GPa") for row in summaries):
        return
    figure, axes = plt.subplots(2,3,figsize=(10,5.3),sharex=True)
    fields = (("E_GPa","Apparent modulus (GPa)"),("UTS_GPa","UTS (GPa)"),
              ("yield_GPa","Yield stress (GPa)"),("reduction_pct_E_GPa","Modulus reduction (%)"),
              ("reduction_pct_UTS_GPa","UTS reduction (%)"),("reduction_pct_yield_GPa","Yield reduction (%)"))
    for ax,(key,label) in zip(axes.flat,fields):
        points = [row for row in summaries if row.get(key)]
        ax.set_ylabel(label)
        ax.grid(alpha=.18)
        ax.set_xlim(-.09,1.32)
        if not points:
            ax.text(0.5,0.5,"No verified yield" if "yield" in key else "Unavailable",
                    transform=ax.transAxes,ha="center",color="#566474")
            ax.set_yticks([])
        for row in points:
            f,value = float(row["f_geo_pct"]),float(row[key])
            color=COLORS[row["case"]]
            ax.scatter(f,value,c=color,s=25)
            if row.get("f_mesh_pct"):
                ax.scatter(float(row["f_mesh_pct"]),value,edgecolors=color,facecolors="none",s=50)
            ax.annotate(row["case"],(f,value),xytext=(0,6),ha="center",fontsize=8,textcoords="offset points")
        ax.margins(y=.18)
    for ax in axes[-1]:
        ax.set_xlabel("Initial porosity (%)")
    figure.suptitle("Filled: geometric porosity     Open: mesh porosity at 3.3 Å",fontsize=10)
    save(figure,"porosity-effects")


def micro_plots():
    figure, axes=plt.subplots(1,3,figsize=(9,3.4))
    detected = False
    for case in CASES:
        mesh=[r for r in table(f"{case}-mesh") if r["probe_A"]=="3.3" and r.get("V_V0")]
        if mesh:
            detected=True
            axes[0].plot(100*arr(mesh,"strain"),arr(mesh,"V_V0"),".-",color=COLORS[case],label=LABELS[case])
            axes[0].plot(100*arr(mesh,"strain"),arr(mesh,"box_V_V0"),":",color=COLORS[case])
            axes[0].plot(100*arr(mesh,"strain"),arr(mesh,"affine_V_V0"),"--",color=COLORS[case])
        defects=table(f"{case}-dxa")
        if defects:
            axes[1].plot(100*arr(defects,"strain"),arr(defects,"total_nm"),".-",color=COLORS[case])
            axes[1].plot(100*arr(defects,"strain"),arr(defects,"half111_nm"),"--",color=COLORS[case])
        regions=table(f"{case}-region-stress")
        if regions:
            for label,style in (("equator","-"),("pole","--"),("remote",":")):
                rows=[r for r in regions if r["region"]==label and r["shell_A"]=="5"]
                axes[2].plot(100*arr(rows,"strain"),arr(rows,"mean_GPa"),style,marker=".",
                             color=COLORS[case],label=f"{case} {label}")
    for ax,label in zip(axes,("Relative volume","DXA line length (nm)","Mean virial stress (GPa)")):
        ax.set(xlabel="Engineering strain (%)",ylabel=label)
        ax.grid(alpha=0.16)
    if detected:
        axes[0].legend(frameon=False)
        if axes[2].lines:
            axes[2].legend(frameon=False,fontsize=7)
        save(figure,"microstructure")
    else:
        plt.close(figure)


def panels(supplement_only=False):
    for case in CASES:
        folders = sorted((LIVE/"panels"/case).glob("*.npz"),key=lambda path:int(path.stem))
        if not folders:
            continue
        case_summary = next(r for r in table("mechanics") if r["case"]==case)
        wanted = {0,200000,int(folders[-1].stem)}
        for row in table(f"{case}-dxa"):
            if float(row["total_nm"])>0:
                point=int(row["step"])
                wanted.update((point-2000,point,point+2000))
                break
        if table(f"{case}-bands"):
            onset=int(table(f"{case}-bands")[0]["step"])
            wanted.update((onset-2000,onset,onset+2000))
        for key in ("first_peak_strain","UTS_strain"):
            if case_summary.get(key):
                point = float(case_summary[key])*1e6
                step = int(min(folders,key=lambda path:abs(int(path.stem)-point)).stem)
                wanted.update([step-2000,step,step+2000])
        # Rebuild previously exported intermediate views with the same normalization.
        existing = {int(p.stem.split("-")[-1]) for p in OUT.glob(f"{case}-slices-*.png")}
        wanted = existing-wanted if supplement_only else wanted|existing
        for path in [p for p in folders if int(p.stem) in wanted]:
            step = int(path.stem)
            figure, axes = plt.subplots(2,3,figsize=(8,5.5))
            figure.suptitle(f"{LABELS[case]} · seed 84532 · step {step} · strain {step/10000:.2f}%")
            with np.load(path) as snapshot:
                pts,bcc,sigma,segments = (snapshot[key] for key in ("points","bcc","sigma","segments"))
            for row,(normal,project,title) in enumerate(((1,[0,2],"XZ"),(2,[0,1],"XY"))):
                selected = abs(pts[:,normal])<=0.26
                xy = pts[selected][:,project]
                for j,ax in enumerate(axes[row]):
                    ax.set(xlim=(-4.5,4.5),ylim=(-4.5,4.5),aspect="equal",
                           xlabel="X (nm)",ylabel=("Z" if row==0 else "Y")+" (nm)")
                    ax.set_title(f"{title} · "+("PTM" if j==0 else "DXA" if j==1 else "Virial axial stress"))
                    if j==2:
                        image=ax.scatter(*xy.T,c=sigma[selected],s=5.2,cmap="RdBu_r",vmin=-12,vmax=12,
                                         linewidths=0,rasterized=True)
                    else:
                        colors = np.where(bcc[selected],"#537f9c","#d67b37") if j==0 else "#b1b5b5"
                        ax.scatter(*xy.T,c=colors,s=5.2,linewidths=0,rasterized=True)
                        if j==1 and len(segments):
                            clipped=clip_segments(segments, normal, 0.26)
                            ax.add_collection(LineCollection(clipped[:,:,project],colors="#741a95",lw=1.0))
                    ax.plot([2.8,3.8],[-3.9,-3.9],color="black",lw=1.6)
                    ax.text(3.3,-3.7,"1 nm",ha="center",fontsize=7)
            figure.colorbar(image,ax=axes[:,2],label="GPa",shrink=0.83)
            save(figure,f"{case}-slices-{step:06d}")


def matched_panels():
    available = [{int(path.stem) for path in (LIVE/"panels"/case).glob("*.npz")}
                 for case in CASES]
    common = set.intersection(*available)
    if not common:
        return
    for requested in (0, 100000, 200000):
        if requested not in common:
            continue
        figure, axes = plt.subplots(2,4,figsize=(9.5,5.5),sharex=True,sharey=True)
        figure.suptitle(f"Seed 84532 · step {requested} · engineering strain {requested/10000:.2f}%")
        for j,case in enumerate(CASES):
            with np.load(LIVE/"panels"/case/f"{requested}.npz") as data:
                points,sigma = data["points"],data["sigma"]
            for i,(normal,pair) in enumerate(((1,[0,2]),(2,[0,1]))):
                ax=axes[i,j]
                mask=abs(points[:,normal])<=0.26
                xy=points[mask][:,pair]
                image=ax.scatter(*xy.T,c=sigma[mask],s=5.2,cmap="RdBu_r",vmin=-12,vmax=12,
                                 linewidths=0,rasterized=True)
                ax.set(xlim=(-4.5,4.5),ylim=(-4.5,4.5),aspect="equal")
                ax.plot([2.8,3.8],[-3.9,-3.9],color="black",lw=1.5)
                ax.text(3.3,-3.7,"1 nm",ha="center",fontsize=7)
            axes[0,j].set_title(LABELS[case])
            axes[1,j].set_xlabel("X (nm)")
        axes[0,0].set_ylabel("Z (nm)")
        axes[1,0].set_ylabel("Y (nm)")
        figure.colorbar(image,ax=axes,label="Axial virial stress (GPa)",shrink=0.85)
        save(figure,f"same-strain-{requested:06d}")


def clip_segments(segments, normal, half_width):
    result = []
    for segment in segments:
        a,b=segment
        delta=b[normal]-a[normal]
        if delta==0:
            if abs(a[normal])<=half_width:
                result.append(segment)
            continue
        t0,t1=sorted(((half_width-a[normal])/delta,(-half_width-a[normal])/delta))
        t0,t1=max(0,t0),min(1,t1)
        if t0<=t1:
            result.append([a+t0*(b-a),a+t1*(b-a)])
    return np.asarray(result).reshape(-1,2,3)


def main():
    geometries()
    equilibration()
    loading()
    mechanics()
    micro_plots()
    panels()
    matched_panels()


if __name__=="__main__":
    main()
