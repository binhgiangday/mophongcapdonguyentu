"""Check individual Sigma3 bands in the periodic parent reference frame."""
import sys
from itertools import product, permutations
import numpy as np
from series import LIVE, DATA, stages, save_csv
from twins import cubic_group, twin_screen


def extract(case, steps, replay=None):
    from ovito.io import import_file
    from ovito.modifiers import PolyhedralTemplateMatchingModifier as PTM
    _,files=stages(case,"pull")
    out=LIVE/case/"bands-ptm"
    if replay:
        out=replay/"bands-ptm"
        files.update({step:replay/f"frame.{step}.gz" for step in steps})
    out.mkdir(exist_ok=True)
    for step in [0,*steps]:
        target=out/f"{step}.npz"
        if target.exists():
            continue
        pipe=import_file(str(files[step]))
        if step:
            pipe.modifiers.append(PTM(output_orientation=True,output_rmsd=True,rmsd_cutoff=0))
        data=pipe.compute()
        atoms=data.particles
        lengths=np.diag(data.cell[:,:3])
        xyz=(np.asarray(atoms.positions)-data.cell[:,3])%lengths
        fields=dict(ids=np.asarray(atoms.identifiers),xyz=xyz,lengths=lengths)
        if step:
            def capture(picked,relative):
                fields.update(picked=picked,relative=relative)
            twin_screen(np.asarray(atoms["Orientation"]),(np.asarray(atoms.structure_types)==3)&(np.asarray(atoms["RMSD"])<=0.1),
                        xyz-lengths/2,None,None,export=capture)
        np.savez(target,**fields)
        print(step,len(fields.get("picked",[])),flush=True)


def fit(case,steps,replay=None):
    from scipy.spatial import cKDTree
    from scipy.sparse.csgraph import connected_components
    out=LIVE/case/"bands-ptm"
    if replay:
        out=replay/"bands-ptm"
    ref=np.load(out/"0.npz")
    x,cell=ref["xyz"],ref["lengths"]
    tree=cKDTree(x,boxsize=cell)
    normals=np.array([np.array(h)*[1,i,j] for h in sorted(set(permutations((1,1,2))))
                      for i,j in product((-1,1),repeat=2)])
    directions=np.sign(normals)*np.where(abs(normals)==2,-1,1)
    n=normals/np.sqrt(6)
    d=directions/np.sqrt(3)
    variants=(2*n[:,:,None]*n[:,None,:]-np.eye(3))[:,None]@cubic_group()
    rows=[]
    previous={}
    for step in steps:
        data=np.load(out/f"{step}.npz")
        assert np.array_equal(data["ids"],ref["ids"])
        idx=data["picked"]
        if not len(idx):
            previous={}
            continue
        # Fit current neighbor vectors to the parent shell within 4 A.
        dist,neighbors=tree.query(x[idx],k=16)
        vectors=(x[neighbors]-x[idx,None]+cell/2)%cell-cell/2
        box=data["lengths"]
        y=data["xyz"]
        moved=(y[neighbors]-y[idx,None]+box/2)%box-box/2
        weights=(dist<4)[:,:,None]
        design=np.linalg.pinv(vectors*weights)
        gradients=(design@(moved*weights)).transpose(0,2,1)
        # Remove the mean cell extension for the shear-direction check.
        deviation=gradients*(cell/box)[None,:,None]-np.eye(3)
        score=np.einsum("nij,kj,ki->nk",deviation,n,d)
        traces=data["relative"].reshape(-1,9)@variants.reshape(-1,9).T
        compatible=traces.reshape(-1,12,24).max(axis=2)>=1+2*np.cos(np.deg2rad(8))
        magnitude=np.where(compatible,abs(score),0)
        assignment=magnitude.argmax(axis=1)
        groups={}
        for k in range(12):
            select=np.flatnonzero((assignment==k)&(magnitude[:,k]>=0.25))
            if len(select)<40:
                continue
            local=cKDTree(x[idx[select]],boxsize=cell)
            graph=local.sparse_distance_matrix(local,4.1,output_type="coo_matrix")
            count,labels=connected_components(graph,directed=False)
            for label in range(count):
                subset=select[labels==label]
                if len(subset)<40:
                    continue
                members=idx[subset]
                # Local PCA avoids fitting through a periodic wrap or multiple bands.
                group=cKDTree(x[members],boxsize=cell)
                patches=group.query_ball_tree(group,10)
                angles=[]
                for center,patch in enumerate(patches):
                    if len(patch)<20:
                        continue
                    points=(group.data[patch]-group.data[center]+cell/2)%cell-cell/2
                    values,axes=np.linalg.eigh(np.cov(points.T))
                    if values[0]<0.35*values[1]:
                        angles.append(np.rad2deg(np.arccos(min(1,abs(axes[:,0]@n[k])))))
                shear=deviation[subset]@n[k]
                alignment=np.abs(shear@d[k])/np.linalg.norm(shear,axis=1)
                ids=set(members.tolist())
                normal_error=np.median(angles) if angles else None
                shear_angle=np.rad2deg(np.arccos(np.clip(np.median(alignment),0,1)))
                passes=(len(ids)>=100 and len(angles)>=len(ids)/2 and
                        normal_error<=10 and shear_angle<=15)
                overlap=max((len(ids&old)/min(len(ids),len(old)) for old in previous.get(k,[])),default=0)
                if passes:
                    groups.setdefault(k,[]).append(ids)
                rows.append(dict(case=case,seed=84532,step=step,plane=str(normals[k]),
                    direction=str(directions[k]),cluster=label,atoms=len(ids),planar_patches=len(angles),
                    normal_error_deg=normal_error,
                    shear_angle_deg=shear_angle,passes_geometry=passes,
                    projected_shear=np.median(score[subset,k]),prior_overlap=overlap))
        previous=groups
    if rows:
        stem=f"{case}-replay-{replay.name}" if replay else case
        save_csv(DATA/f"{stem}-bands.csv",rows,list(rows[0]))


if __name__=="__main__":
    action,case,*steps=sys.argv[1:]
    replay=None
    if action.startswith("replay-"):
        action=action.removeprefix("replay-")
        replay=LIVE/"replays"/case/steps.pop(0)
        if not replay.is_dir():
            raise FileNotFoundError(replay)
    {"extract":extract,"fit":fit}[action](case,list(map(int,steps)),replay)
