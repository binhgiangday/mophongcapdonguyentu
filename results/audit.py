"""Independent checks and regional stress averages from compressed LAMMPS dumps."""
import gzip,sys
import numpy as np
import pandas as pd
mode=sys.argv[1]
models=pd.read_csv('models.csv')
rows=[]
for d in [0,15,25,35]:
 case=mode+str(d)
 m=pd.read_csv(case+'.micro.csv')
 a=pd.read_csv(case+'.csv')
 raw=open(case+'.log').read().splitlines()
 h=[i for i,l in enumerate(raw) if l.split()[:2]==['Step','Temp']][-1]
 end=next(i for i in range(h,len(raw)) if raw[i].startswith('Loop time'))
 eq=pd.DataFrame([l.split() for l in raw[h+1:end]],columns=raw[h].split()).astype(float)
 eq.to_csv(case+'.eq.csv',index=False)
 with gzip.open(case+'.dump.gz','rt') as f:
  for i in range(21):
   assert f.readline().strip()=='ITEM: TIMESTEP'
   assert int(f.readline())==m.step[i]==a.step[i*25]
   f.readline()
   n=int(f.readline())
   assert n==models.loc[(models.series==mode)&(models.D_nm==d/10),'remaining'].item()
   assert f.readline().strip().endswith('pp pp pp')
   bounds=np.loadtxt(f,max_rows=3)
   L=np.diff(bounds).ravel()
   assert np.isclose(L[2]/a.Lz_A[0],1+i*.01)
   f.readline()
   data=np.loadtxt(f,max_rows=n)
   assert np.isfinite(data).all()
   xyz=data[:,2:5]-bounds.mean(axis=1)
   s=data[:,7]/1e4/(3.304**3/2)
   # Current cell mapped to undeformed cell, nominal equatorial shell.
   u=xyz/L*np.array([3,3,4])*3.304*(6 if mode=='pilot' else 12)
   r=np.linalg.norm(u,axis=1)
   belt=(abs(u[:,2])<4)&(r>=d/2)&(r<d/2+5)
   far=r>0.45*3.304*(18 if mode=='pilot' else 36)
   rows.append([d/10,i,belt.sum(),s[belt].mean(),s[far].mean(),s.mean(),
                np.percentile(s,95),L[2]/L[0]*.75])
  assert not f.read()
pd.DataFrame(rows,columns='D_nm strain_pct belt_count belt_GPa remote_GPa mean_GPa p95_GPa c_a'.split()).to_csv(mode+'-regions.csv',index=False)
