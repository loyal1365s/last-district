import os,bpy,sys,shutil
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from shape import controls,load,shapes,np
root=Path(os.environ['FIT_ROOT'])
files=load(root)
out=root/'output'
tex=out/'Textures'
tex.mkdir(exist_ok=True,parents=True)
maps={'Human': 'skins/young_asian_female/young_lightskinned_female_diffuse3.png',
      'female_sportsuit01':'clothes/female_sportsuit01/female_sportsuit01_diffuse.png',
      'high-poly':'eyes/materials/green_eye.png','bob02':'hair/bob02/bob02_diffuse.png',
      'eyebrow008':'eyebrows/eyebrow008/eyebrow008.png','eyelashes03':'eyelashes/eyelashes03/eyelashes03.png'}
deps=bpy.context.evaluated_depsgraph_get()
objects=[]
for original in list(bpy.context.scene.objects):
    if original.type!='MESH':continue
    name=original.name.split('.')[-1]
    mat=bpy.data.materials.new(name)
    mat.use_nodes=True
    graph=mat.node_tree
    bs=graph.nodes.get("Principled BSDF")
    bs.inputs['Roughness'].default_value={'Human':.49,'high-poly':.14,'bob02':.46}.get(name,.72)
    if name=='Human':bs.inputs['Subsurface Weight'].default_value=.065
    path=root/'art'/maps[name]
    def texture(p):
        shutil.copy2(p,tex/p.name)
        node=graph.nodes.new('ShaderNodeTexImage')
        node.image=bpy.data.images.load(str(tex/p.name))
        return node
    color=texture(path)
    link=graph.links.new
    link(color.outputs[0],bs.inputs['Base Color'])
    if name in ('bob02','eyebrow008','eyelashes03'):
        link(color.outputs[1],bs.inputs['Alpha'])
    if name=='female_sportsuit01':
        normal=texture(path.with_name('female_sportsuit01_normal.png'))
        normal.image.colorspace_settings.name='Non-Color'
        converter=graph.nodes.new('ShaderNodeNormalMap')
        link(normal.outputs[0],converter.inputs[1])
        link(converter.outputs[0],bs.inputs['Normal'])
        shutil.copy2(path.with_name('female_sportsuit01_ao.png'),tex)
    if name in ("Human","female_sportsuit01"):
        from surface import microdetail
        microdetail(tex,mat,name!="Human")
    original.data.materials.clear()
    original.data.materials.append(mat)
    bpy.context.view_layer.update()
    obj=original.copy()
    obj.data=bpy.data.meshes.new_from_object(original.evaluated_get(deps),preserve_all_data_layers=True,depsgraph=deps)
    obj.modifiers.clear()
    bpy.context.collection.objects.link(obj)
    obj.modifiers.new('Deform','ARMATURE').object=original.find_armature()
    obj.shape_key_add(name='Basis')
    basis,*deltas=shapes(files,original.name)
    assert len(obj.data.vertices)==len(basis) and obj.data.uv_layers.active
    for k,d in zip(controls,deltas):
        key=obj.shape_key_add(name=k,from_mix=False)
        key.slider_min=-1 if k in controls[5:] else 0
        key.data.foreach_set('co',(basis+d).astype('f').ravel())
    objects.append((original,obj))
bpy.ops.object.select_all(action='DESELECT')
for original,obj in objects:
    bpy.data.objects.remove(original,do_unlink=True)
    obj.select_set(True)
active=objects[0][1]
bpy.context.view_layer.objects.active=active
bpy.ops.object.join()
active.name='Forma'
active.data.name='Forma'
for face in active.data.polygons:face.use_smooth=True
rig=active.find_armature()
rig.select_set(True)
print('OUTPUT',len(rig.data.bones),len(active.data.vertices),len(active.data.shape_keys.key_blocks),len(active.data.materials),sum(len(p.vertices)-2 for p in active.data.polygons))
bpy.ops.export_scene.fbx(filepath=str(out/'Forma.fbx'),use_selection=True,use_mesh_modifiers=False,add_leaf_bones=False,bake_anim=False,path_mode='RELATIVE',axis_forward='-Y',axis_up='Z')
sub=active.modifiers.new('Source refinement','SUBSURF')
sub.levels=1
sub.render_levels=2
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Forma.blend'))
