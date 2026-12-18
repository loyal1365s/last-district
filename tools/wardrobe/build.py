import bpy,bmesh,os,sys,json
from pathlib import Path
from mathutils.kdtree import KDTree
here=Path(__file__).resolve().parent
root=Path(os.environ['FIT_ROOT'])
out=Path(os.environ.get('FIT_OUT','outfits')).resolve()
out.mkdir(exist_ok=True,parents=True)
sys.path.insert(0,str(here))
from fit import tape_data
cat=json.loads((here/'catalog.json').read_text())
body=bpy.data.objects['Forma']
# Suppress the previous sports kit while keeping the original morph indices.
mask=body.vertex_groups.new(name='Studio body')
mask.add(list({v for f in body.data.polygons if body.data.materials[f.material_index].name!='female_sportsuit01' for v in f.vertices}),1,'REPLACE')
mod=body.modifiers.new('Wardrobe','MASK');mod.vertex_group=mask.name
body.modifiers.move(len(body.modifiers)-1,0)
kd=KDTree(len(body.data.vertices))
for i in {v for f in body.data.polygons if body.data.materials[f.material_index].name=='Human' for v in f.vertices}:kd.insert(body.data.vertices[i].co,i)
kd.balance()
with bpy.data.libraries.load(str(root/'patterns.blend')) as (src,dst):
 dst.objects=list(set(x[1] for x in cat.values()))
for name,(slot,source,spec,k,thick) in cat.items():
 m=bpy.data.objects[source].data.copy()
 bm=bmesh.new();bm.from_mesh(m)
 for v in bm.verts:
    if v.tag:continue
    region=[v];v.tag=True
    for u in region:
        for e in u.link_edges:
            a=e.other_vert(u)
            if not a.tag:a.tag=True;region.append(a)
    remove=(max(a.co.z for a in region)>1.1)!=(slot=="top")
    for u in region:u.select=remove
 bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.select],context='VERTS')
 bm.to_mesh(m);bm.free()
 assert m.uv_layers.active and len(m.vertices)>500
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
    node.image=bpy.data.images.load(str(root/'art/clothes'/source/(source+'_'+suffix+'.png')),check_existing=True)
    if suffix!='diffuse':node.image.colorspace_settings.name='Non-Color'
    return node.outputs[0]
 link(tex('diffuse'),bs.inputs['Base Color'])
 noise=new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=580
 bump=new('ShaderNodeBump');bump.inputs['Distance'].default_value=.00028;bump.inputs['Strength'].default_value=.35
 link(noise.outputs[0],bump.inputs['Height'])
 if (root/'art/clothes'/source/(source+'_normal.png')).exists():
    n=new('ShaderNodeNormalMap');link(tex('normal'),n.inputs['Color']);link(n.outputs[0],bump.inputs['Normal'])
 link(bump.outputs[0],bs.inputs['Normal'])
 rough=new('ShaderNodeMath');rough.operation='MULTIPLY_ADD';rough.inputs[1].default_value=.23;rough.inputs[2].default_value=.57
 link(noise.outputs[0],rough.inputs[0]);link(rough.outputs[0],bs.inputs['Roughness'])
 sub=o.modifiers.new('Finish','SUBSURF');sub.levels=1;sub.render_levels=2
 edge=o.modifiers.new('Hem','SOLIDIFY');edge.thickness=thick;edge.offset=1
for file in ['fit.py','preview.py']:bpy.data.texts.load(str(here/file),internal=True)
bpy.data.texts.new('data').write(json.dumps([cat,tape_data(here.parents[1]/'app/FittingRoom/Source/FittingRoom/Tapes.inl'),json.loads((here/'locale.json').read_text())]))
exec((here/'preview.py').read_text())
exec((here.parent/'avatar/studio.py').read_text().split("if 'before'")[0])
s.cycles.samples=10
initialize(s)
print('INIT',dress('average','tee','trousers','M','M'))
for area in bpy.context.screen.areas:
 if area.type=="VIEW_3D":
    space=area.spaces.active;space.region_3d.view_perspective="CAMERA";space.overlay.show_overlays=False;space.show_region_ui=True;space.shading.color_type="TEXTURE"
cam.location=(0,-3,.82);point(cam,(0,0,.82));cam.data.ortho_scale=1.81
s.render.resolution_x=440;s.render.resolution_y=680
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Fitting.blend'))
