import os,bpy,json,numpy as np
from pathlib import Path
from mathutils.kdtree import KDTree
out=Path(os.environ['FIT_OUT'])
with bpy.data.libraries.load(str(out/'Legs.blend')) as (src,dst):dst.objects=['Legs']
legs=bpy.data.objects['Legs']
bpy.context.collection.objects.link(legs)
mesh=legs.data
mesh.materials.clear()
mesh.materials.append(bpy.data.objects['Forma'].data.materials['Human'])
for f in mesh.polygons:f.material_index=0;f.use_smooth=True
for v in mesh.vertices:
    # Taper the covered transition inside the hem.
    z=v.co.z
    scale=1-.12*np.clip((z-.68)/.07,0,1)
    v.co.x+=(v.co.x-np.sign(v.co.x)*.098)*(scale-1)
    v.co.y*=scale
legs.modifiers.new('Finish','SUBSURF').render_levels=2
body=bpy.data.objects['Forma']
kd=KDTree(len(body.data.vertices))
for v in body.data.vertices:
    if v.co.z<.96:kd.insert(v.co,v.index)
kd.balance()
mesh.attributes.new('bind','INT','POINT')
mesh.attributes.new('pattern','FLOAT_VECTOR','POINT')
for v in mesh.vertices:
    mesh.attributes['pattern'].data[v.index].vector=v.co
for name in ['Legs','trousers','jeans','skirt','shorts','boots','shoes']:
    m=bpy.data.objects[name].data
    for v in m.vertices:
        m.attributes['bind'].data[v.index].value=kd.find(m.attributes['pattern'].data[v.index].vector)[1]
legs.hide_render=legs.hide_viewport=True
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Ready.blend'))
