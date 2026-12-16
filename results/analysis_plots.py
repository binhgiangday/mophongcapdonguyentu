from quality import blocks
import pandas as pd,numpy as np,matplotlib.pyplot as plt
fig,ax=plt.subplots(2,2,figsize=(8,5),layout='constrained')
fig2,ar=plt.subplots(1,3,figsize=(9,2.6),sharey=True,layout='constrained')
rows=[]
for j,d in enumerate([0,15,25,35]):
 a=pd.read_csv(f'local{d}.csv')
 assert len(a)==21
 for axis,k in zip(ax.flat,['shear_p95','D2p95_A2','rot95_deg','bcc10_pct']):
  axis.plot(a.strain_pct,a[k],label=f'{d/10:g} nm')
 if j:
  for k in [28,30,33,35]:
   V=a[f'V{k}_nm3']
   assert V.notna().all()
   ar[j-1].plot(a.strain_pct,V/V[0],label=f'{k/10:g} Å')
   rows.append([d/10,k/10,V[0],V.iloc[-1],V.iloc[-1]/V[0]])
  ar[j-1].set(title=f'{d/10:g} nm',xlabel='Strain (%)')
for axis,k in zip(ax.flat,['Atomic shear, P95','D²min, P95 (Å²)','BCC rotation, P95 (°)','BCC fraction (%)']):
 axis.set(xlabel='Strain (%)',ylabel=k)
ax[0,0].legend(fontsize=8)
ar[0].set_ylabel('Central V/V₀')
ar[0].legend(fontsize=7)
fig.savefig('local.png',dpi=170)
fig2.savefig('probe.png',dpi=170)
pd.DataFrame(rows,columns='D_nm radius_A V0_nm3 V20_nm3 ratio'.split()).to_csv('probe.csv',index=False)
fig3,axes=plt.subplots(1,2,figsize=(8,3),layout='constrained')
for axis,d in zip(axes,[0,35]):
 _,_,forward,reverse,hold=blocks(f'reverse{d}.log')
 assert hold.Step.iloc[-1]==13000
 for a,label in zip([forward,reverse,hold],['Loading','Reverse','Free relaxation']):
  axis.plot(a.v_eps*100,a.v_sig,label=label,lw=1)
  a.to_csv(f'unload{d}-{label.split()[0]}.csv',index=False)
 print(d,hold.tail(101).v_eps.mean(),hold.tail(101).v_sig.mean(),np.max(abs(forward.v_sig-pd.read_csv(f'pilot{d}.csv').stress_GPa)))
 axis.set(title=f'{d/10:g} nm',xlabel='Strain (%)',ylabel='Axial stress (GPa)')
axes[0].legend(fontsize=8)
fig3.savefig('unload.png',dpi=170)
