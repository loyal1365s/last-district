"""Non-destructive 1.3 upgrade. Run in Blender 4.3.2."""
import bpy,os,json
from pathlib import Path
from mathutils.kdtree import KDTree
here=Path(__file__).parent
root=Path(os.environ['FIT_ROOT'])
out=Path(os.environ['FIT_OUT'])
styles=json.loads((here/'appearance.json').read_text())['styles']
body=bpy.data.objects['Forma']
rig=body.find_armature()
hair_ids={i for f in body.data.polygons if body.data.materials[f.material_index].name=='bob02' for i in f.vertices}
group=body.vertex_groups.new(name='Original bob')
group.add(list(hair_ids),1,'REPLACE')
mask=body.modifiers.new('Bob visibility','MASK')
mask.vertex_group=group.name
mask.invert_vertex_group=True
body.modifiers.move(len(body.modifiers)-1,0)
mask.show_viewport=mask.show_render=False
with bpy.data.libraries.load(str(root/'hair14.blend')) as (src,dst):
    dst.objects=styles[1:]
keys=body.data.shape_keys.key_blocks
kd=KDTree(len(hair_ids))
for i in hair_ids:kd.insert(keys[0].data[i].co,i)
kd.balance()
pristine=body.data.materials["bob02"].copy()
for name in styles:
    mat=body.data.materials['bob02']
    if name!='bob02':
        o=bpy.data.objects[name]
        bpy.context.collection.objects.link(o)
        mat=pristine.copy();mat.name=name
        o.data.materials.clear();o.data.materials.append(mat)
        for f in o.data.polygons:f.use_smooth=True;f.material_index=0
        path=root/'art/hair'/name/(name+'_diffuse.png')
        mat.node_tree.nodes['Image Texture'].image=bpy.data.images.load(str(path))
        vg=o.vertex_groups.new(name='head')
        vg.add(list(range(len(o.data.vertices))),1,'REPLACE')
        o.modifiers.new('Head','ARMATURE').object=rig
        # Follow the same scalp translation as the original hairstyle.
        o.shape_key_add(name='Basis')
        near=[kd.find(v.co)[1] for v in o.data.vertices]
        for k in list(keys)[1:]:
            sk=o.shape_key_add(name=k.name,from_mix=False)
            sk.slider_min=-1
            for v,j in zip(sk.data,near):v.co+=k.data[j].co-keys[0].data[j].co
        o.hide_viewport=o.hide_render=True
    g=mat.node_tree;link=g.links.new
    rgb=g.nodes.new('ShaderNodeRGB');rgb.name='Hair tint';rgb.location=(-380,-420)
    tex=g.nodes['Image Texture']
    value=g.nodes.new('ShaderNodeRGBToBW');value.location=(-630,200)
    link(tex.outputs[0],value.inputs[0])
    contrast=g.nodes.new('ShaderNodeMath');contrast.operation='MULTIPLY_ADD'
    contrast.inputs[1].default_value=1.6;contrast.inputs[2].default_value=.31
    contrast.location=(-450,180);link(value.outputs[0],contrast.inputs[0])
    mix=g.nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1
    mix.location=(-200,100);link(contrast.outputs[0],mix.inputs[1]);link(rgb.outputs[0],mix.inputs[2])
    bs=g.nodes['Principled BSDF'];link(mix.outputs[0],bs.inputs['Base Color'])
    bs.inputs['Roughness'].default_value=.49
# Shared vertex and morph data, separate material slot and garment offset.
for name in ['base_top','base_bottom']:
    o=bpy.data.objects[name]
    liner=o.copy();liner.name='lining_'+name
    bpy.context.collection.objects.link(liner)
    liner.material_slots[0].link='OBJECT'
    liner.material_slots[0].material=o.data.materials[0].copy()
    mat=liner.material_slots[0].material
    mat.name=liner.name
    mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.105,.125,.15,1)
    mat.diffuse_color=(.105,.125,.15,1)
    d=o.modifiers.new('Textile thickness','DISPLACE');d.mid_level=0;d.strength=.0009
    o.data.materials[0].surface_render_method='DITHERED'
# Preserve region fields and packed normal/roughness maps from 1.3.
g=bpy.data.materials['Human'].node_tree;bs=g.nodes['Principled BSDF'];link=g.links.new
def node(kind,label,x,y):
    n=g.nodes.new('ShaderNode'+kind);n.name=n.label=label;n.location=(x,y);return n
uv=g.nodes['Bind UV'].outputs['UV']
pores=node('TexVoronoi','Pore cells',-1220,-1120)
pores.inputs['Scale'].default_value=790
link(uv,pores.inputs['Vector'])
ramp=node('ValToRGB','Pore falloff',-950,-1120)
ramp.color_ramp.elements[0].position=.045;ramp.color_ramp.elements[1].position=.31
ramp.color_ramp.interpolation='EASE';link(pores.outputs['Distance'],ramp.inputs[0])
bump=node('Bump','Pore depth',-320,-1060)
bump.inputs['Distance'].default_value=.000094;bump.inputs['Strength'].default_value=.39
link(ramp.outputs[0],bump.inputs['Height']);link(g.nodes['Micro relief'].outputs[0],bump.inputs['Normal'])
link(bump.outputs[0],bs.inputs['Normal'])
fine=g.nodes['Micro relief'];fine.inputs['Distance'].default_value=.00008
fine.inputs['Strength'].default_value=.37
grain=node('TexNoise','Oil variation',-1220,820)
grain.inputs['Scale'].default_value=96;grain.inputs['Detail'].default_value=4
link(uv,grain.inputs[0])
bias=node('Math','Oil bias',-990,840);bias.operation='MULTIPLY_ADD'
bias.inputs[1].default_value=.23;bias.inputs[2].default_value=-.103
link(grain.outputs[0],bias.inputs[0])
rough=node('Math','Regional finish',-395,840);rough.operation='ADD'
link(g.nodes['Local roughness'].outputs[0],rough.inputs[0]);link(bias.outputs[0],rough.inputs[1])
limit=node('Clamp','Skin gloss limits',-160,850)
limit.inputs['Min'].default_value=.37;limit.inputs['Max'].default_value=.72
link(rough.outputs[0],limit.inputs[0]);link(limit.outputs[0],bs.inputs['Roughness'])
g.nodes['Micro reflectance'].inputs[1].default_value=.44
bs.inputs['Subsurface Weight'].default_value=.12
bs.inputs['Subsurface Scale'].default_value=.00135
bs.inputs['Subsurface Radius'].default_value=(1,.43,.22)
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Stage.blend'))
