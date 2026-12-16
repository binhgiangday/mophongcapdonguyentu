"""LaTeX data tables from audited pilot outputs."""
import pandas as pd
s=pd.read_csv('pilot-summary.csv')
r=pd.read_csv('pilot-regions.csv')
def table(name,header,data):
 with open(name+'.tex','w') as f:
  print(r'\begin{center}\small\begin{tabular}{'+'r'*len(data[0])+r'}\toprule',file=f)
  print(header+r'\\\midrule',file=f)
  for row in data:
   print(' & '.join('---' if pd.isna(v) else f'{v:.2f}' for v in row)+r'\\',file=f)
  print(r'\bottomrule\end{tabular}\end{center}',file=f)
table('strength',r'$D$ (nm)& $E$ & $R^2$ & $\sigma_{0.2}$ & First peak & UTS & $\epsilon_{\rm UTS}$ (\%) & UTS loss (\%)',
 s[['D_nm','E_GPa','R2','yield_GPa','first_peak_GPa','UTS_window_GPa','max_pct','UTS_window_GPa_reduction_pct']].values)
rows=[]
for d in [15,25,35]:
 t=r[(r.D_nm==d/10)&(r.strain_pct==10)].iloc[0]
 m=pd.read_csv(f'pilot{d}.micro.csv')
 rows.append([d/10,m.empty_nm3[0],m.empty_nm3[20],m.V_V0.max(),m.V_V0[20],t.belt_GPa,t.remote_GPa])
table('volumes',r'$D$ (nm)& $V_0$ & $V_{20}$ & Max. $V/V_0$ & Final $V/V_0$ & Belt & Remote',rows)
