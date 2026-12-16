import numpy as np,csv,itertools
from ovito.io import import_file
from ovito.modifiers import PolyhedralTemplateMatchingModifier as PTM
# Reference is initial axis-aligned matrix. q_target^-1 q modulo cubic group.
with open('orientations.csv','w') as f:
 w=csv.writer(f);w.writerow('D_nm strain_pct BCC near_Sigma3'.split())
 for d in [35,0,15,25]:
  import gzip,tempfile,shutil
  tmp=tempfile.NamedTemporaryFile(suffix='.dump')
  with gzip.open(f'pilot{d}.dump.gz') as src: shutil.copyfileobj(src,tmp)
  tmp.flush()
  p=import_file(tmp.name)
  p.modifiers.append(PTM(output_orientation=True,rmsd_cutoff=.1))
  for i in [10,15,18,19,20]:
   a=p.compute(i)
   keep=np.array(a.particles.structure_types)==3
   q=np.array(a.particles['Orientation'])[keep]
   v,s=q[:,:3],q[:,3:]
   best=np.zeros(len(q))
   for axis in itertools.product([-1,1],repeat=3):
    u=-np.array(axis)/np.sqrt(12)
    t=np.sqrt(.75)
    r=np.abs(np.column_stack((t*v+s*u+np.cross(u,v),t*s[:,0]-v@u)))
    top=np.sort(r)[:,-2:]
    best=np.maximum.reduce([best,top[:,1],top.sum(1)/np.sqrt(2),r.sum(1)/2])
   flag=best>np.cos(np.radians(5)/2)
   w.writerow([d/10,i,len(q),sum(flag)])
   if i==20:
    np.savetxt(f'twin{d}.csv',np.column_stack((np.array(a.particles.positions)[keep][flag],q[flag])),delimiter=',',header='x_A,y_A,z_A,qx,qy,qz,qw',comments='')
