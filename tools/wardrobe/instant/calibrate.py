"""Preserve original 1.1 neutral M fit and bake static hem corrections for matching sizes."""
from pathlib import Path
import bpy,os,json,numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
src=Path(__file__).resolve().parents[1]/'preview.py'
code=src.read_text()
exec(code[code.index('def coords'):code.index('def dress')])
o=bpy.data.objects
body=o['Forma']
s=bpy.context.scene
for name in ['tee','trousers']:
    m=o[name].data
    m.attributes['fit_M'].data.foreach_set('vector',coords(m.vertices).astype('f').ravel())
def load(name,size):
    m=o[name].data
    o[name].hide_viewport=False
    a=np.empty(3*len(m.vertices),dtype='f')
    m.attributes['fit_'+size].data.foreach_get('vector',a)
    m.vertices.foreach_set('co',a);m.update()
for size in ['S','M','L','XL']:
    load('trousers',size)
    for name in ['tee','shirt','sweat','blazer']:
        load(name,size)
        stats=clear_finish(body,o[name],o['trousers'])
        print(size,name,stats,flush=True)
        m=o[name].data
        m.attributes['fit_'+size].data.foreach_set('vector',coords(m.vertices).astype('f').ravel())
        o[name].hide_viewport=True
bpy.ops.wm.save_as_mainfile(filepath=str(Path(os.environ['FIT_OUT'])/'Calibrated.blend'))
