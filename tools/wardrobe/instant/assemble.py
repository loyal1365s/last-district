import os,json,bmesh,bpy
from pathlib import Path
from mathutils.kdtree import KDTree
here=Path(__file__).resolve().parent
root=Path(os.environ['FIT_ROOT'])
out=Path(os.environ['FIT_OUT']).resolve()
out.mkdir(exist_ok=True,parents=True)
extra=json.loads((here/'additions.json').read_text())
data=bpy.data.texts['data']
cat,tapes,words=json.loads(data.as_string())
cat['jacket'][0]='outer'
cat.update(extra['items'])
for lang in words:words[lang].update(extra['labels'][lang])
data.clear();data.write(json.dumps([cat,tapes,words,extra['slots'],extra['over']]))
body=bpy.data.objects['Forma']
skin=[tuple(f.vertices) for f in body.data.polygons if body.data.materials[f.material_index].name=='Human']
kd=KDTree(len(body.data.vertices))
for i in {v for f in skin for v in f}:kd.insert(body.data.vertices[i].co,i)
kd.balance()
def components(bm):
 for v in bm.verts:
    if v.tag:continue
    q=[v];v.tag=True
    for u in q:
        for e in u.link_edges:
            a=e.other_vert(u)
            if not a.tag:a.tag=True;q.append(a)
    yield q
# The original sports kit lives on disconnected islands of the rigged mesh.
bm=bmesh.new();bm.from_mesh(body.data)
tops=[];bottoms=[]
for q in components(bm):
 if any(body.data.materials[f.material_index].name=='female_sportsuit01' for f in q[0].link_faces):
    (tops if max(v.co.z for v in q)>1.05 else bottoms).extend(v.index for v in q)
bm.free()
assert tops and bottoms
for n,ids in [('Base top',tops),('Base bottom',bottoms)]:
 group=body.vertex_groups.new(name=n);group.add(ids,1,'REPLACE')
 md=body.modifiers.new(n,'MASK');md.vertex_group=n;md.invert_vertex_group=True
 body.modifiers.move(len(body.modifiers)-1,0)
body.modifiers.remove(body.modifiers['Wardrobe'])
with bpy.data.libraries.load(str(root/'extra.blend')) as (src,dst):
 dst.objects=[x[1] for x in extra['items'].values()]
for name,(slot,source,spec,k,thick) in extra['items'].items():
 m=bpy.data.objects[source].data.copy()
 bm=bmesh.new();bm.from_mesh(m)
 remove=[]
 for q in components(bm):
    if slot in ('top','bottom') and (max(v.co.z for v in q)>1.1)!=(slot=='top'):remove.extend(q)
 bmesh.ops.delete(bm,geom=remove,context='VERTS')
 bm.to_mesh(m);bm.free()
 assert m.uv_layers.active and len(m.vertices)>300
 o=bpy.data.objects.new(name,m);bpy.context.collection.objects.link(o)
 m.attributes.new('pattern','FLOAT_VECTOR','POINT')
 m.attributes.new('bind','INT','POINT')
 for v in m.vertices:
    m.attributes['pattern'].data[v.index].vector=v.co
    m.attributes['bind'].data[v.index].value=kd.find(v.co)[1]
 for f in m.polygons:f.use_smooth=True;f.material_index=0
 mat=bpy.data.materials.new(name);mat.use_nodes=True;m.materials.clear();m.materials.append(mat)
 g=mat.node_tree;new=g.nodes.new;link=g.links.new
 bs=g.nodes.get('Principled BSDF')
 bs.inputs['Sheen Weight'].default_value=.18
 def tex(suffix):
    node=new('ShaderNodeTexImage')
    node.image=bpy.data.images.load(str(root/'art/clothes'/source/((source if slot!='head' else 'fedora')+'_'+suffix+'.png')),check_existing=True)
    if suffix!='diffuse':node.image.colorspace_settings.name='Non-Color'
    return node.outputs[0]
 link(tex('diffuse'),bs.inputs['Base Color'])
 noise=new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=580
 bump=new('ShaderNodeBump');bump.inputs['Distance'].default_value=.00028;bump.inputs['Strength'].default_value=.35
 link(noise.outputs[0],bump.inputs['Height'])
 if (root/'art/clothes'/source/((source if slot!='head' else 'fedora')+'_normal.png')).exists():
    n=new('ShaderNodeNormalMap');link(tex('normal'),n.inputs['Color']);link(n.outputs[0],bump.inputs['Normal'])
 link(bump.outputs[0],bs.inputs['Normal'])
 rough=new('ShaderNodeMath');rough.operation='MULTIPLY_ADD';rough.inputs[1].default_value=.23;rough.inputs[2].default_value=.57
 link(noise.outputs[0],rough.inputs[0]);link(rough.outputs[0],bs.inputs['Roughness'])
 sub=o.modifiers.new('Finish','SUBSURF');sub.levels=1;sub.render_levels=2
 edge=o.modifiers.new('Hem','SOLIDIFY');edge.thickness=thick;edge.offset=1
# Remove the sewn-in shirt islands from the existing jacket.
m=bpy.data.objects['jacket'].data
bm=bmesh.new();bm.from_mesh(m)
bmesh.ops.delete(bm,geom=[v for q in components(bm) if len(q)<1000 for v in q],context='VERTS')
bm.to_mesh(m);bm.free()
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Stage.blend'))
