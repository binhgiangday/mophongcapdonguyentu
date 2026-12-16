from ovito.io import import_file
from ovito.modifiers import PolyhedralTemplateMatchingModifier as PTM,DislocationAnalysisModifier as DXA,AtomicStrainModifier as Strain
from ovito.pipeline import StaticSource
import numpy as np,csv
with open('residual.csv','w') as f:
 w=csv.writer(f)
 w.writerow('diameter_nm BCC_pct line_nm D2median_A2 D2p95_A2 shear_p95'.split())
 for d in [35,0]:
  p=import_file(f'pilot{d}.residual.gz')
  s=Strain(cutoff=4.8,output_nonaffine_squared_displacements=True)
  s.reference=StaticSource(data=import_file(f'pilot{d}.dump.gz').compute(0))
  p.modifiers.append(s)
  p.modifiers.append(PTM(rmsd_cutoff=.1))
  p.modifiers.append(DXA(input_crystal_structure=DXA.Lattice.BCC))
  a=p.compute()
  w.writerow([d/10,100*a.attributes['PolyhedralTemplateMatching.counts.BCC']/a.particles.count,a.attributes['DislocationAnalysis.total_line_length']/10,*np.percentile(a.particles['Nonaffine Squared Displacement'],[50,95]),np.percentile(a.particles['Shear Strain'],95)])
