import numpy as np, pandas as pd, matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from scipy.signal import find_peaks
from io import StringIO
import sys
mode=sys.argv[1]
ds=[0,15,25,35]
colors=['#233651','#007e80','#d47600','#ad3567']
models=pd.read_csv('models.csv')
plt.rcParams.update({'font.size':9,'axes.spines.top':False,'axes.spines.right':False,'axes.grid':True,'grid.alpha':.18,'axes.axisbelow':True})
def save(fig,name):
 fig.tight_layout()
 fig.savefig(name+'.png',dpi=210,bbox_inches='tight')
 plt.close(fig)
for name in ['full','pilot']:
 fig,axes=plt.subplots(1,4,figsize=(8,3.1),sharey=True)
 for ax,d,c in zip(axes,ds,colors):
  p=np.loadtxt(name+str(d)+'.lmp.gz',skiprows=15)[:,2:]/10
  p-=p.max(0)/2+.0826
  p=p[abs(p[:,1])<.18]
  ax.scatter(p[:,0],p[:,2],s=1 if name=='full' else 3,color=c,lw=0)
  ax.set(aspect='equal',title=f'D = {d/10:g} nm',xlabel='X (nm)')
 axes[0].set_ylabel('Z (nm)')
 save(fig,name+'-initial')
if len(sys.argv)>2:sys.exit()
fig,axes=plt.subplots(2,2,figsize=(8,5.6))
rows=[]
for d,c in zip(ds,colors):
 case=mode+str(d)
 raw=open(case+'.log').read().splitlines()
 start=next(j for j,r in enumerate(raw) if r.split()[:2]==['Step','v_eps'])
 a=pd.read_csv(StringIO('\n'.join(raw[start:start+502])),sep=r'\s+')
 a.columns='step strain stress_GPa T_K PE_eV KE_eV total_eV Pxx_bar Pyy_bar Pzz_bar Lx_A Ly_A Lz_A'.split()
 assert len(a)==501 and np.isclose(a.strain.iloc[-1],.2)
 a.to_csv(case+'.csv',index=False)
 x,y=a.strain.values,a.stress_GPa.values
 E,b=np.polyfit(x[:26],y[:26],1)
 fit=E*x[:26]+b
 r2=1-np.sum((y[:26]-fit)**2)/np.sum((y[:26]-y[:26].mean())**2)
 z=y-(E*(x-.002)+b)
 cross=np.where((z[:-1]>0)&(z[1:]<=0)&(x[:-1]>=.01))[0]
 xy=sy=np.nan
 if len(cross):
  j=cross[0]
  xy=x[j]+(x[j+1]-x[j])*z[j]/(z[j]-z[j+1])
  sy=E*(xy-.002)+b
 smooth=a.stress_GPa.rolling(11,center=True,min_periods=1).mean().values
 peaks=find_peaks(smooth,prominence=.25)[0]
 peak=peaks[0] if len(peaks) else None
 m=pd.read_csv(case+'.micro.csv')
 assert len(m)==21
 por=models.loc[(models.series==mode)&(models.D_nm==d/10),'nominal_pct'].item()
 onset=m.loc[m.DXA_nm>0,'strain_pct'].min()
 rows.append([d/10,por,E,b,r2,100*xy,sy,x[peak]*100 if peak else np.nan,smooth[peak] if peak else np.nan,100*x[y.argmax()],y.max(),onset,m.half111_nm.max(),m.loops111.max(),m.empty_nm3.iloc[0],m.V_V0.iloc[-1]])
 kw=dict(color=c,label=f'{d/10:g} nm')
 axes[0,0].plot(x*100,y,**kw)
 axes[0,0].scatter(100*xy,sy,marker='x',color=c)
 if d: axes[0,1].plot(m.strain_pct,m.V_V0,'.-',**kw)
 axes[1,0].plot(m.strain_pct,m.DXA_nm,'.-',**kw)
 axes[1,0].plot(m.strain_pct,m.half111_nm,'--',color=c,lw=1)
 axes[1,1].plot(m.strain_pct,100*m.BCC/m[['BCC','FCC','HCP','ICO','other']].sum(axis=1),'.-',**kw)
for ax,label in zip(axes.flat,['Axial stress (GPa)','Empty volume / initial volume','DXA line length (nm)','PTM BCC (%)']):
 ax.set(xlabel='Engineering strain (%)',ylabel=label)
axes[0,0].legend(ncol=2,fontsize=8)
if all(row[12]==0 for row in rows) and all(pd.isna(row[11]) for row in rows):
 axes[1,0].set_ylim(0,1)
 axes[1,0].text(10,.48,"No lines resolved in any case",ha="center")
save(fig,mode+'-response')
r=pd.DataFrame(rows,columns='D_nm porosity_pct E_GPa intercept_GPa R2 yield_pct yield_GPa peak_pct first_peak_GPa max_pct UTS_window_GPa onset_pct max111_nm maxloops V0_nm3 final_ratio'.split())
for k in ['E_GPa','yield_GPa','first_peak_GPa','UTS_window_GPa']:
 r[k+'_reduction_pct']=100*(1-r[k]/r[k][0])
r.to_csv(mode+'-summary.csv',index=False)
fig,axes=plt.subplots(1,2,figsize=(8,2.45))
for ax,k,label in zip(axes,['E_GPa','yield_GPa'],['Apparent modulus (GPa)','Offset stress (GPa)']):
 ax.plot(r.porosity_pct,r[k],color='0.7')
 ax.scatter(r.porosity_pct,r[k],c=colors)
 ax.set(xlabel='Initial nominal porosity (%)',ylabel=label)
save(fig,mode+'-porosity')
def sections(kind):
 fig,axes=plt.subplots(3,4,figsize=(8,8.3),sharex=True,sharey=True,layout='constrained')
 for j,d in enumerate(ds):
  case=mode+str(d)
  m=pd.read_csv(case+'.micro.csv')
  k=int(m.DXA_nm.idxmax()) if m.DXA_nm.max()>0 else 15
  for row,i in enumerate([0,10,20] if kind=='stress' else [5,k,20]):
   ax=axes[row,j]
   v=np.load(case+str(i).zfill(2)+'.npz')
   x,y,z=v['pos'].T
   ax.grid(False)
   if kind=='stress':
    im=ax.scatter(x,z,c=v['stress'],s=6,cmap='coolwarm',vmin=-12,vmax=24,lw=0)
   else:
    ax.scatter(x,z,c=np.where(v['ptm']==3,'#a1bbca','#dc8127'),s=6,lw=0)
    if len(v['paths']):
     ax.add_collection(LineCollection(v['paths'][:,:,[0,2]],colors='#87216c',linewidths=1.6))
   ax.set(xlim=(-3.2,3.2),ylim=(-5,5),aspect='equal',title=f'{d/10:g} nm  |  {i}%',xticks=[-2,0,2])
   if not j:ax.set_ylabel('Z (nm)')
   if row==2:ax.set_xlabel('X (nm)')
 if kind=='stress':fig.colorbar(im,ax=axes,location='bottom',shrink=.65,aspect=35,label='Local axial virial stress (GPa)',extend='both')
 fig.savefig(mode+'-'+kind+'.png',dpi=190)
 plt.close(fig)
sections('stress')
sections('structure')
