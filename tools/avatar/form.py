"""Blender 4.3.2 background worker. Run via generate.py."""
import os, sys, pathlib, bpy, bl_ext
root=pathlib.Path(os.environ["FIT_ROOT"])
bl_ext.__path__=[str(root/"bl_ext")]
import bl_ext.local.mpfb as addon
bpy.context.preferences.addons.new().module=addon.__name__
addon.register()
from bl_ext.local.mpfb.services import TargetService, HumanService

name=sys.argv[-1]
variants={"Base":{}, "Masculine":{"gender":1.0}, "Maturity":{"age":.81},
          "MassUp":{"weight":.76},"MassDown":{"weight":.24},"Athletic":{"muscle":.85}}
params=TargetService.get_default_macro_info_dict()
params.update(age=.5,gender=0.,height=.56,weight=.5,muscle=.5,
              race={"asian":.60,"african":.14,"caucasian":.26})
params.update(variants[name])
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()
body=HumanService.create_human(macro_detail_dict=params)
HumanService.add_builtin_rig(body,'game_engine')
for folder,key,kind in [('clothes','female_sportsuit01','Clothes'),('eyes','high-poly','Eyes'),
                         ('hair','bob02','Hair'),('eyebrows','eyebrow008','Eyebrows'),
                         ('eyelashes','eyelashes03','Eyelashes')]:
    path=root/'art'/folder/key/(key+'.mhclo')
    HumanService.add_mhclo_asset(str(path),body,kind,subdiv_levels=0,material_type='NONE')
bpy.context.view_layer.update()
import numpy as np
def points(mesh):
    a=np.empty(len(mesh.vertices)*3,dtype=np.float32)
    mesh.vertices.foreach_get("co",a)
    return a.reshape(-1,3)
deps=bpy.context.evaluated_depsgraph_get()
data={}
for obj in bpy.context.scene.objects:
    if obj.type!='MESH':continue
    if obj==body:
        mask=next(m for m in body.modifiers if m.name.startswith('Delete.'))
        mask.show_viewport=False
        bpy.context.view_layer.update()
        data['surface']=points(body.evaluated_get(deps).data)
        mask.show_viewport=True
    if obj==body or 'suit' in obj.name:
        sub=obj.modifiers.new('Finish','SUBSURF')
        sub.levels=1
        sub.render_levels=2
    bpy.context.view_layer.update()
    evaluated=obj.evaluated_get(deps)
    data[obj.name]=points(evaluated.data)
    print('FIT',obj.name,obj.location[:],data[obj.name].shape,data[obj.name].min(0),data[obj.name].max(0))
np.savez(root/(name+'.npz'),**data)
if name=='Base':
    bpy.ops.wm.save_as_mainfile(filepath=str(root/'tailor.blend'))
