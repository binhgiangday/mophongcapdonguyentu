from pathlib import Path
import pandas as pd
a=pd.read_csv('production35.csv')
t=a.Step.iloc[-1]/1000
b=a.tail(10)
s=r'''\section{Production status at the archived checkpoint}
\textbf{D = 3.5 nm.} The $36\times36\times48$ input retains 123,173 sites after removing 1,243. The fixed-volume minimizer stopped at a zero search step with maximum residual component $9.96\times10^{-6}$ eV/\AA. Two MPI ranks ran the 1 fs isotropic NPT stage. The archived log reaches %.1f ps of 30 ps. Its last ten printed samples average %.2f K and %.1f bar hydrostatic pressure, compared with 300.23 K and $-29.5$ bar in the final six pilot samples. The averaging windows differ.
\panel{.88}{production35}{Production NPT only, through the archived log cutoff. No extrapolated points.}
No production tensile strengths or emission strains are available at this cutoff. The queue places the dense control second, followed by 1.5 and 2.5 nm. Restart intervals are 1 ps during NPT and 5 ps under tension. The loading schedule saves coordinates every 0.05 percentage points from 8 to 16\%% and every 0.5 points elsewhere. A separate stress dump uses 1-point spacing. A short restart test verified strain continuity on a small cell.
\clearpage
'''%(t,b.Temp.mean(),b[['Pxx','Pyy','Pzz']].values.mean())
Path('progress.tex').write_text(s)
