from ovito.io import import_file
from ovito.modifiers import SliceModifier,PolyhedralTemplateMatchingModifier as PTM,ColorCodingModifier,ComputePropertyModifier
from ovito.vis import Viewport,TachyonRenderer
import numpy as np
for kind in ['stress','ptm']:
 p=import_file('pilot35.dump.gz')
 if kind=='ptm':p.modifiers.append(PTM(rmsd_cutoff=.1))
 else:
  def stress(frame,data):data.particles_.create_property('GPa',data=np.array(data.particles['c_s[3]'])/(3.304**3/2)/10000)
  p.modifiers.append(stress)
  p.modifiers.append(ColorCodingModifier(property='GPa',start_value=-12,end_value=24,gradient=ColorCodingModifier.BlueWhiteRed()))
 p.modifiers.append(SliceModifier(normal=(0,1,0),distance=29.736,slab_width=5.2,inverse=False))
 p.add_to_scene()
 v=Viewport(type=Viewport.Type.Front)
 v.zoom_all(size=(440,600))
 v.render_image(filename='ovito-'+kind+'.png',frame=10 if kind=='stress' else 15,size=(440,600),renderer=TachyonRenderer(ambient_occlusion=False,antialiasing=False))
 p.remove_from_scene()
