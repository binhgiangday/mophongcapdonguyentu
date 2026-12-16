import numpy as np,pandas as pd,matplotlib.pyplot as plt,re,glob
from io import StringIO
from pathlib import Path
def blocks(file):
 text=Path(file).read_text()
 assert not re.search(r'(?i)ERROR:|lost atoms:|\b(?:nan|inf)\b',text),file
 out=[]
 for m in re.finditer(r'^ *Step +[^\n]+\n(?: *\d+ +[^\n]+\n)+',text,re.M):
  a=pd.read_csv(StringIO(m[0]),sep=r'\s+')
  assert np.isfinite(a).all().all(),file
  if 'Lz' in a:
   assert (a[['Lx','Ly','Lz']]>0).all().all()
   assert len(a)==1 or a[['Lx','Ly','Lz']].pct_change().abs().max().max()<.02
  out.append(a)
 return out
def plot(ds,name):
 fields=['Temp','Pxx','Pyy','Pzz','PotEng','Lx','Ly','Lz']
 fig,axs=plt.subplots(4,2,figsize=(9,8),layout='constrained')
 for label,a,n in ds:
  for ax,k in zip(axs.flat,fields):
   scale=1e4 if k.startswith('P') and k!='PotEng' else n if k=='PotEng' else 1
   ax.plot(a.Step/1000,a[k]/scale,label=label,lw=1)
   ax.set_ylabel(k+' ('+('K' if k=='Temp' else 'eV/atom' if k=='PotEng' else 'Å' if k.startswith('L') else 'GPa')+')')
   ax.grid(alpha=.2)
 for ax in axs[-1]:ax.set_xlabel('Stage time (ps)')
 axs[0,0].legend(fontsize=7,ncol=2)
 fig.savefig(name+'.png',dpi=160)
 plt.close(fig)
eq=[];load=[];summary=[];audit=[]
for file in sorted(glob.glob('*.log')+glob.glob('snapshot/*.log')):
 if not Path(file).read_text().startswith('LAMMPS'):continue
 data=blocks(file)
 raw=Path(file).read_text()
 audit.append([file,len(data),sum(map(len,data)),data[-1].Step.iloc[-1],raw.count('WARNING:'),int('Total wall time:' in raw)])
pd.DataFrame(audit,columns='log blocks samples last_step warnings finished'.split()).to_csv('checks.csv',index=False)
for d,n in zip([0,15,25,35],[15552,15439,15093,14309]):
 _,a,b=blocks(f'pilot{d}.log')
 assert np.allclose(b.Lz/b.Lz[0]-1,b.Step*.00004,atol=1e-9)
 eq.append((f'{d/10:g} nm',a,n));load.append((f'{d/10:g} nm',b,n))
 t=a.tail(6)
 summary.append([d/10,t.Temp.mean(),t.Temp.std(),t.Pxx.mean(),t.Pyy.mean(),t.Pzz.mean(),b.Temp.mean(),b.Pxx.mean(),b.Pyy.mean()])
pd.DataFrame(summary,columns='nm tail_K sd_K Pxx_bar Pyy_bar Pzz_bar load_K load_Pxx_bar load_Pyy_bar'.split()).to_csv('balance.csv',index=False)
plot(eq,'npt');plot(load,'pull')
for f in glob.glob('snapshot/full35.eq.*log'):
 a=blocks(f)[-1]
 a.to_csv('production35.csv',index=False)
 plot([('3.5 nm production',a,123173)],'production35')
