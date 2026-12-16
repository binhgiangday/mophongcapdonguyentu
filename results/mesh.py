from ovito.io import import_file
from ovito.modifiers import ConstructSurfaceModifier
from ovito.vis import Viewport,TachyonRenderer
p=import_file('pilot35.dump.gz')
p.source.data.particles.vis.enabled=False
m=ConstructSurfaceModifier(radius=3.3,identify_regions=True,smoothing_level=0)
m.vis.show_cap=False
m.vis.surface_color=(.2,.53,.78)
m.vis.reverse_orientation=True
m.vis.highlight_edges=True
p.modifiers.append(m)
p.add_to_scene()
v=Viewport(type=Viewport.Type.Ortho,camera_dir=(.4,1,-.25))
v.zoom_all(size=(500,520))
v.render_image(filename='mesh.png',size=(500,520),frame=20,renderer=TachyonRenderer(ambient_occlusion=False,antialiasing=False))
