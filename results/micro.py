"""Run with the repository OVITO interpreter, once per completed trajectory."""
import sys,csv
import numpy as np
from ovito.io import import_file
from ovito.modifiers import (ConstructSurfaceModifier as Surface,
 PolyhedralTemplateMatchingModifier as PTM,DislocationAnalysisModifier as DXA)
case=sys.argv[1]
p=import_file(case+'.dump.gz')
assert p.source.num_frames==21
p.modifiers.append(Surface(radius=3.3,identify_regions=True,smoothing_level=0))
p.modifiers.append(PTM(output_orientation=True,rmsd_cutoff=0.1))
# Save PTM types before DXA replaces Structure Type.
def freeze(frame,data):
 data.particles_.create_property('PTM',data=np.array(data.particles['Structure Type']))
p.modifiers.append(freeze)
p.modifiers.append(DXA(input_crystal_structure=DXA.Lattice.BCC))
with open(case+'.micro.csv','w') as out,open(case+'.lines.csv','w') as linefile:
 w=csv.writer(out)
 w.writerow('strain_pct step empty_nm3 cavities V_V0 BCC FCC HCP ICO other DXA_nm half111_nm loops111 Lx_A Ly_A Lz_A'.split())
 lines=csv.writer(linefile)
 lines.writerow('strain_pct id length_nm bx by bz loop infinite'.split())
 for i in range(21):
  a=p.compute(i)
  attrs=a.attributes
  volume=attrs['ConstructSurfaceMesh.empty_volume']/1000
  if not i: v0=volume
  L=np.diag(a.cell[:,:3])
  loops=0
  paths=[]
  for s in a.dislocations.lines:
   b=s.true_burgers_vector
   closed=s.is_loop and not s.is_infinite_line
   loops+=int(closed and np.allclose(np.abs(b),0.5))
   lines.writerow([i,s.id,s.length/10,*b,int(closed),int(s.is_infinite_line)])
   xyz=(s.points-a.cell[:,3])/L
   xyz=(xyz%1-.5)*L/10
   for u,v in zip(xyz,xyz[1:]):
    if np.all(abs(u-v)<L/20):paths.append([u,v])
  w.writerow([i,attrs['Timestep'],volume,attrs['ConstructSurfaceMesh.empty_region_count'],
    volume/v0 if v0 else '',*[attrs['PolyhedralTemplateMatching.counts.'+t] for t in ('BCC','FCC','HCP','ICO','OTHER')],
    attrs['DislocationAnalysis.total_line_length']/10,attrs['DislocationAnalysis.length.1/2<111>']/10,loops,*L])
  out.flush()
  at=a.particles
  pos=(at.positions-a.cell[:,3]-L/2)/10
  mask=abs(pos[:,1])<.26
  np.savez_compressed(case+str(i).zfill(2)+'.npz',pos=pos[mask],ptm=at['PTM'][...][mask],
   stress=at['c_s[3]'][...][mask]/(3.304**3/2)/10000,paths=np.array(paths),L=L/10)
