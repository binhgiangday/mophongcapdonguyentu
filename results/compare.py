from quality import blocks,plot
import glob,numpy as np,pandas as pd,matplotlib.pyplot as plt
from scipy.signal import find_peaks
summary=[];sensitivity=[]
fig,axs=plt.subplots(1,2,figsize=(9,3.4),layout='constrained')
for d in [0,15,25,35]:
 files=glob.glob(f'live/full{d}.pull.*log')
 if not files:continue
 b=blocks(files[-1])[-1]
 n={0:124416,15:124303,25:123957,35:123173}[d]
 eq=blocks(glob.glob(f'live/full{d}.eq.*log')[0])[-1]
 eq.to_csv(f'prod{d}-eq.csv',index=False)
 eq[eq.Step>0].groupby((eq.Step-1)//5000).mean().to_csv(f'prod{d}-blocks.csv')
 plot([(f'{d/10:g} nm',eq,n)],f'prod{d}-npt')
 plot([(f'{d/10:g} nm',b,n)],f'prod{d}-pull')
 b.to_csv(f'prod{d}-loading.csv',index=False)
 x=b.v_eps.values;y=b.v_sig.values
 assert np.allclose(x,b.Step*1e-6,atol=1.e-9)
 pilot=pd.read_csv(f'pilot{d}.csv')
 label=f'{d/10:g} nm'
 axs[0].plot(x*100,y,label=label)
 axs[1].plot(100*pilot.strain,pilot.stress_GPa,label=label)
 if b.Step.iloc[-1]<10000:continue
 for lim in [.006,.01,.014]:
  if x[-1]<lim-1e-8:continue
  mask=x<=lim+1.e-9
  E,c=np.polyfit(x[mask],y[mask],1)
  z=y-(E*(x-.002)+c)
  j=np.flatnonzero((z[:-1]>0)&(z[1:]<=0)&(x[:-1]>=lim-1e-9))
  u=np.interp(0,z[j[0]:j[0]+2][::-1],x[j[0]:j[0]+2][::-1]) if j.size else np.nan
  sensitivity.append([d/10,lim*100,E,c,u*100,E*(u-.002)+c])
  if lim==.01:base=sensitivity[-1]
 if b.Step.iloc[-1]==200000:
  smooth=b.v_sig.rolling(41,center=True,min_periods=1).mean().values
  peaks=find_peaks(smooth,prominence=.25)[0]
  pk=peaks[0] if peaks.size else None
  summary.append(base+[x[pk]*100 if pk else np.nan,smooth[pk] if pk else np.nan,100*x[y.argmax()],y.max()])
for ax,t in zip(axs,['Production','Pilot']):
 ax.set(title=t,xlabel='Strain (%)',ylabel='Axial stress (GPa)')
 ax.grid(alpha=.2);ax.legend()
fig.savefig('comparison.png',dpi=180)
cols='D_nm end_pct E_GPa intercept_GPa proof_pct proof_GPa'.split()
pd.DataFrame(sensitivity,columns=cols).to_csv('prod-sensitivity.csv',index=False)
s=pd.DataFrame(summary,columns=cols+' peak_pct peak_GPa max_pct UTS_GPa'.split())
if 0 in s.D_nm.values:
 for k in ['E_GPa','proof_GPa','peak_GPa','UTS_GPa']:s[k+'_loss_pct']=100*(1-s[k]/s[k].iloc[0])
s.to_csv('prod-summary.csv',index=False)
