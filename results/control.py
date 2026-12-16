"""Diagnostic only. Remove homogeneous strain by mapping fractional coordinates to the initial box."""
import numpy as np,sys,csv
from ovito.io import import_file
from ovito.modifiers import AffineTransformationModifier as Transform,PolyhedralTemplateMatchingModifier as PTM,DislocationAnalysisModifier as DXA
case=sys.argv[1]
import gzip,tempfile,shutil
tmp=tempfile.NamedTemporaryFile(suffix='.dump')
with gzip.open(case+'.dump.gz') as src: shutil.copyfileobj(src,tmp)
tmp.flush()
p=import_file(tmp.name)
box=np.array(p.compute(0).cell)
p.modifiers.append(Transform(relative_mode=False,target_cell=box))
p.modifiers.append(PTM(rmsd_cutoff=.1))
p.modifiers.append(DXA(input_crystal_structure=DXA.Lattice.BCC))
with open(case+'.control.csv','w') as f:
 w=csv.writer(f)
 w.writerow('strain_pct transformed_BCC_pct transformed_FCC_pct transformed_line_nm transformed_111_nm'.split())
 for i in [0,10,15,20]:
  a=p.compute(i)
  assert np.allclose(box,a.cell)
  w.writerow([i,*[100*a.attributes['PolyhedralTemplateMatching.counts.'+t]/a.particles.count for t in ('BCC','FCC')],
   a.attributes['DislocationAnalysis.total_line_length']/10,a.attributes['DislocationAnalysis.length.1/2<111>']/10])
