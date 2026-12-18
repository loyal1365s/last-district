"""Separate the two kit islands and remap old skin bindings to the new vertex order."""
import bpy,bmesh,numpy as np,os
from pathlib import Path
out=Path(os.environ['FIT_OUT'])
body=bpy.data.objects['Forma']
base=body.data
n=len(base.vertices)
attr=base.attributes.new('origin_id','INT','POINT')
attr.data.foreach_set('value',np.arange(n,dtype='i'))
groups={body.vertex_groups['Base '+s].index:s for s in ('top','bottom')}
parts={v.index:next((groups[g.group] for g in v.groups if g.group in groups and g.weight>.5),'body') for v in base.vertices}
for name in ['Base top','Base bottom']:body.modifiers.remove(body.modifiers[name])
objs=[body]
for slot in ['top','bottom']:
    o=body.copy();o.data=base.copy();o.name='base_'+slot
    bpy.context.collection.objects.link(o);objs.append(o)
order=[]
for ob,part in zip(objs,['body','top','bottom']):
    mesh=ob.data
    bm=bmesh.new();bm.from_mesh(mesh)
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if parts[v.index]!=part],context='VERTS')
    bm.to_mesh(mesh);bm.free()
    order.extend(a.value for a in mesh.attributes['origin_id'].data)
    mesh.attributes.remove(mesh.attributes['origin_id'])
    assert len(mesh.shape_keys.key_blocks)==17
    print(part,len(mesh.vertices),flush=True)
    if part!='body':
        mat=bpy.data.materials.new(ob.name);mat.use_nodes=True
        bs=mat.node_tree.nodes.get('Principled BSDF')
        bs.inputs['Roughness'].default_value=.74;bs.inputs['Sheen Weight'].default_value=.22
        noise=mat.node_tree.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=480
        bump=mat.node_tree.nodes.new('ShaderNodeBump');bump.inputs['Distance'].default_value=.00022
        mat.node_tree.links.new(noise.outputs[0],bump.inputs['Height'])
        mat.node_tree.links.new(bump.outputs[0],bs.inputs['Normal'])
        mesh.materials.clear();mesh.materials.append(mat)
        for f in mesh.polygons:f.material_index=0
        ob.hide_viewport=ob.hide_render=True
assert sorted(order)==list(range(n))
new=np.argsort(order)
for o in bpy.context.scene.objects:
    if o.type=='MESH' and 'bind' in o.data.attributes:
        for i in o.data.attributes['bind'].data:i.value=int(new[i.value])
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Split.blend'))
