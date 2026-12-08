from pathlib import Path

import numpy as np
from ovito.io import import_file
from ovito.vis import TachyonRenderer, Viewport

pipeline = import_file("cu.lammpstrj")
assert pipeline.num_frames == 3, pipeline.num_frames
for frame, timestep in enumerate((0, 5, 10)):
    data = pipeline.compute(frame)
    assert data.attributes["Timestep"] == timestep, data.attributes
    assert data.particles.count == 108, data.particles.count
    assert np.isfinite(data.particles.positions).all()
    if frame == 0:
        initial_positions = np.array(data.particles.positions)
    if frame == pipeline.num_frames - 1:
        assert not np.allclose(data.particles.positions, initial_positions)

pipeline.add_to_scene()
viewport = Viewport(type=Viewport.Type.Perspective, camera_dir=(-1, -1, -1))
viewport.zoom_all()
image = Path("cu.png")
viewport.render_image(filename=str(image), size=(600, 450), renderer=TachyonRenderer())
assert image.read_bytes().startswith(b"\x89PNG\r\n\x1a\n")
print("OVITO verified 108 copper atoms over 3 frames and rendered cu.png")
