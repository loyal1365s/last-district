"""Generate full topology macro variations using the same MPFB setup as 1B."""
from pathlib import Path
import numpy as np
exec((Path(__file__).parents[2]/'avatar/form.py').read_text().split('for folder,key,kind')[0])
bpy.context.view_layer.update()
mesh=body.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
assert len(mesh.vertices)==13380
np.save(Path(os.environ['FIT_OUT'])/(name+'.npy'),np.array([v.co[:] for v in mesh.vertices]))
