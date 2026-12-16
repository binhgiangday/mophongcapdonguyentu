from ovito.io import import_file
from ovito.modifiers import DislocationAnalysisModifier as DXA
from ovito.vis import Viewport,TachyonRenderer
import csv
p=import_file('screw.lmp')
def surface(frame,data):data.cell_.pbc=(False,False,True)
p.modifiers.append(surface)
d=DXA(input_crystal_structure=DXA.Lattice.BCC)
p.modifiers.append(d)
a=p.compute()
print(a.attributes['DislocationAnalysis.length.1/2<111>'])
with open('screw.csv','w') as f:
 w=csv.writer(f)
 w.writerow(['line','length_A','bx','by','bz','periodic'])
 for l in a.dislocations.lines:w.writerow([l.id,l.length,*l.true_burgers_vector,l.is_infinite_line])
p.source.data.particles.vis.enabled=False
p.add_to_scene()
v=Viewport(type=Viewport.Type.Ortho,camera_dir=(1,.65,-.5))
v.zoom_all(size=(640,420))
v.render_image(filename='screw.png',size=(640,420),renderer=TachyonRenderer(ambient_occlusion=False,antialiasing=False))
