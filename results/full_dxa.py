"""Analyze a completed, uninterrupted production position trajectory."""
import csv,sys,glob,numpy as np
from ovito.io import import_file
from ovito.modifiers import DislocationAnalysisModifier as DXA,PolyhedralTemplateMatchingModifier as PTM,ConstructSurfaceModifier as Mesh
from ovito.pipeline import Pipeline,StaticSource
d=int(sys.argv[1])
path,=glob.glob(f'live/full{d}.pull.*.xyz.gz')
p=import_file(path)
expected=sorted(set(range(0,200001,5000))|set(range(80000,160001,500)))
assert p.source.num_frames==len(expected)
p.modifiers.append(PTM(output_orientation=True,output_rmsd=True,rmsd_cutoff=0))
p.modifiers.append(DXA(input_crystal_structure=DXA.Lattice.BCC))
# Keep PTM results before DXA overwrites structure types.
def save(frame,data):
 data.particles_.create_property('Fit',data=np.array(data.particles.structure_types))
p.modifiers.insert(1,save)
with open(f'prod{d}-lines.csv','w') as g,open(f'prod{d}-defects.csv','w') as f:
 w=csv.writer(f);l=csv.writer(g)
 l.writerow('step id bx by bz length_nm loop periodic'.split())
 w.writerow('step strain_pct BCC08_pct BCC10_pct BCC14_pct DXA_nm half111_nm loops111 V28_nm3 V30_nm3 V33_nm3 V35_nm3'.split())
 for i,step in enumerate(expected):
  a=p.compute(i)
  assert a.attributes['Timestep']==step
  assert a.particles.count=={0:124416,15:124303,25:123957,35:123173}[d]
  if i==0:L=a.cell[2,2]
  assert abs(a.cell[2,2]/L-1-step*1e-6)<1.e-6
  loops=0
  for s in a.dislocations.lines:
   b=s.true_burgers_vector
   closed=s.is_loop and not s.is_infinite_line
   loops+=int(closed and np.allclose(np.abs(b),.5))
   l.writerow([step,s.id,*b,s.length/10,int(closed),int(s.is_infinite_line)])
  mask=np.array(a.particles['Fit'])==3
  rms=np.array(a.particles['RMSD'])
  row=[step,step/10000,*[100*np.mean(mask&(rms<=t)) for t in [.08,.1,.14]],a.attributes['DislocationAnalysis.total_line_length']/10,a.attributes['DislocationAnalysis.length.1/2<111>']/10,loops]
  if d and step%10000==0:
   for r in [2.8,3.,3.3,3.5]:
    q=Pipeline(source=StaticSource(data=a))
    q.modifiers.append(Mesh(radius=r,identify_regions=True,smoothing_level=0))
    m=q.compute().surfaces['surface']
    j=m.locate_point(a.cell[:,3]+a.cell[:,:3]@np.full(3,.5))
    row.append(m.regions['Volume'][j]/1000 if j is not None and j>=0 and not m.regions['Filled'][j] else np.nan)
  w.writerow(row);f.flush();g.flush()
