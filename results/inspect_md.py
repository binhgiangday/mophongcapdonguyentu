import csv,numpy as np,sys
from ovito.io import import_file
from ovito.modifiers import AtomicStrainModifier as Strain,PolyhedralTemplateMatchingModifier as PTM,ConstructSurfaceModifier as Mesh
from ovito.pipeline import Pipeline,StaticSource
from ovito.vis import Viewport,TachyonRenderer
def render(p,name):
 p.add_to_scene()
 v=Viewport(type=Viewport.Type.Ortho,camera_dir=(.25,1,-.2))
 v.zoom_all(size=(480,520))
 v.render_image(filename=name+'.png',size=(480,520),renderer=TachyonRenderer(ambient_occlusion=False,antialiasing=False))
 p.remove_from_scene()
for d in [35,0,15,25]:
 p=import_file(f'pilot{d}.dump.gz')
 p.modifiers.append(Strain(cutoff=4.8,output_nonaffine_squared_displacements=True))
 with open(f'local{d}.csv','w') as f:
  w=csv.writer(f)
  w.writerow('strain_pct shear_median shear_p95 D2median_A2 D2p95_A2 rotMedian_deg rot95_deg bcc08_pct bcc10_pct bcc14_pct V28_nm3 V30_nm3 V33_nm3 V35_nm3'.split())
  for i in range(21):
   a=p.compute(i)
   row=[i]
   for name in ['Shear Strain','Nonaffine Squared Displacement']:
    row.extend(np.percentile(a.particles[name],[50,95]))
   q=Pipeline(source=StaticSource(data=a))
   q.modifiers.append(PTM(rmsd_cutoff=0,output_orientation=True,output_rmsd=True))
   b=q.compute()
   mask=np.array(b.particles.structure_types)==3
   rms=np.array(b.particles['RMSD'])
   ori=np.abs(np.array(b.particles['Orientation'])[mask&(rms<=.1)])
   # Max quaternion dot over cubic symmetry operations
   top=np.sort(ori)[:,-2:]
   cos=np.maximum.reduce([top[:,1],top.sum(1)/np.sqrt(2),ori.sum(1)/2])
   row.extend(np.percentile(np.degrees(2*np.arccos(cos.clip(0,1))),[50,95]))
   row.extend([100*np.mean(mask&(rms<=t)) for t in [.08,.1,.14]])
   if d:
    for r in [2.8,3.,3.3,3.5]:
     u=Pipeline(source=StaticSource(data=a))
     u.modifiers.append(Mesh(radius=r,identify_regions=True,smoothing_level=0))
     m=u.compute().surfaces['surface']
     j=m.locate_point(a.cell[:,3]+a.cell[:,:3]@np.full(3,.5))
     row.append(m.regions['Volume'][j]/1000 if j is not None and j>=0 and not m.regions['Filled'][j] else np.nan)
     if d==35 and i==20 and r==3.3:
      u.source.data.particles.vis.enabled=False
      render(u,'mesh')
   w.writerow(row)
   f.flush()
