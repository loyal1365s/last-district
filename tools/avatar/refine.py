import bpy, os, math
from pathlib import Path
from mathutils.bvhtree import BVHTree
import numpy as np
root=Path(os.environ['FIT_OUT'])
asset=root/'Forma'
asset.mkdir(exist_ok=True)
obj=bpy.data.objects['Forma']
mesh=obj.data
parts={}
for f in mesh.polygons:
    parts.setdefault(mesh.materials[f.material_index].name,set()).update(f.vertices)
def ease(x):
    v=max(0,min(1,x))
    return v*v*(3-2*v)
for i in parts['bob02']:
    x,y,z=mesh.vertices[i].co
    sweep=ease((-y-.075)/.05)*ease((1.615-z)/.073)*ease((.04-x)/.045)
    for key in mesh.shape_keys.key_blocks:
        p=key.data[i].co
        p.x-=.044*sweep*ease((x+.09)/.06)
        p.y-=.006*sweep
for mat in mesh.materials:
    bs=mat.node_tree.nodes.get('Principled BSDF')
    if mat.name=='bob02':
        mix=mat.node_tree.nodes.new('ShaderNodeMixRGB')
        mix.blend_type='MULTIPLY'
        mix.inputs[0].default_value=1
        mix.inputs[2].default_value=(.095,.043,.028,1)
        link=mat.node_tree.links.new
        link(bs.inputs['Base Color'].links[0].from_socket,mix.inputs[1])
        link(mix.outputs[0],bs.inputs['Base Color'])
        bs.inputs['Anisotropic'].default_value=.42
        bs.inputs['Specular IOR Level'].default_value=.27
    if mat.name=='Human':
        bs.inputs['Subsurface Scale'].default_value=.0015
        bs.inputs['Specular IOR Level'].default_value=.3
    if mat.name=='high-poly':
        color=bs.inputs["Base Color"].links[0].from_node
        mat.node_tree.links.new(color.outputs["Alpha"],bs.inputs["Alpha"])
        bs.inputs['Coat Weight'].default_value=.42
        bs.inputs['Coat Roughness'].default_value=.08
# Preserve rig weights and fitted seams for all shape keys.
bpy.ops.object.select_all(action='DESELECT')
obj.select_set(True)
obj.find_armature().select_set(True)
bpy.ops.export_scene.fbx(filepath=str(asset/'Forma.fbx'),use_selection=True,use_mesh_modifiers=False,add_leaf_bones=False,bake_anim=False,path_mode='RELATIVE',axis_forward='-Y',axis_up='Z')
bpy.ops.wm.save_as_mainfile(filepath=str(asset/'Forma.blend'))
