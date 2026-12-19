"""Recover the continuous source BEFORE wardrobe occlusion."""
from pathlib import Path
import bpy,bmesh,os,numpy as np
o=bpy.data.objects['Human']
for mod in list(o.modifiers):
    if mod.name.startswith('Delete.'):o.modifiers.remove(mod)
bpy.context.view_layer.update()
m=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()),preserve_all_data_layers=True,depsgraph=bpy.context.evaluated_depsgraph_get())
bm=bmesh.new();bm.from_mesh(m)
parts=[]
for v in bm.verts:
    if v.tag:continue
    q=[v];v.tag=True
    for a in q:
        for e in a.link_edges:
            b=e.other_vert(a)
            if not b.tag:b.tag=True;q.append(b)
    parts.append(q)
parts.sort(key=len,reverse=True)
print('COMPONENTS',[(len(q),min(v.co.z for v in q),max(v.co.z for v in q)) for q in parts[:8]],flush=True)
print('boundary',len([e for e in bm.edges if e.is_boundary]),'uv',m.uv_layers.keys())
print('head',o.vertex_groups.get('head'),len(m.vertices[0].groups))
bm.free()
a=o.copy();a.modifiers.clear();a.data=m;a.name='Recovered'
bpy.context.collection.objects.link(a)
bpy.ops.wm.save_as_mainfile(filepath=str(Path(os.environ['FIT_OUT'])/'Surface.blend'))
