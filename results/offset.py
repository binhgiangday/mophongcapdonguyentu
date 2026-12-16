import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
fig,axes=plt.subplots(2,2,figsize=(8,4.4),sharex=True,sharey=True,layout='constrained')
rows=[]
for ax,d in zip(axes.flat,[0,15,25,35]):
 a=pd.read_csv(f'pilot{d}.csv')
 x,y=a.strain.values,a.stress_GPa.values
 ax.plot(100*x,y,color='#233651',label='MD')
 for k in [15,25,35]:
  E,b=np.polyfit(x[:k+1],y[:k+1],1)
  z=y-E*(x-.002)-b
  j=np.where((z[:-1]>0)&(z[1:]<=0)&(x[:-1]>=x[k]))[0][0]
  u=np.interp(0,z[j:j+2][::-1],x[j:j+2][::-1])
  s=E*(u-.002)+b
  rows.append([d/10,100*x[k],E,b,100*u,s])
  if k==25:
   ax.plot(100*x[:26],E*x[:26]+b,color='#029487',lw=2,label='Fit')
   ax.plot(100*x,E*(x-.002)+b,'--',color='#bc6328',label='Offset')
   ax.scatter(100*u,s,c='#ad3567',zorder=4)
 ax.set(title=f'{d/10:g} nm',xlim=(0,4),ylim=(-.25,5))
 ax.grid(alpha=.2)
axes[0,0].legend(fontsize=8)
fig.supxlabel('Engineering strain (%)',fontsize=10)
fig.supylabel('Axial stress (GPa)',fontsize=10)
fig.savefig('pilot-offset.png',dpi=180)
pd.DataFrame(rows,columns='D_nm fit_end_pct E_GPa intercept_GPa yield_pct yield_GPa'.split()).to_csv('pilot-sensitivity.csv',index=False)
