from pathlib import Path
import sys
sys.argv.append('Base')
exec((Path(__file__).resolve().parents[2]/'avatar/form.py').read_text().split('for folder,key,kind')[0])
for name in ['female_casualsuit02','female_elegantsuit01','male_casualsuit02','male_elegantsuit01','fedora01','fedora_cocked','shoes01','shoes03']:
 path=root/'art/clothes'/name/(name+'.mhclo')
 assert 'CC0' in path.read_text()[:500]
 before=set(bpy.data.objects)
 HumanService.add_mhclo_asset(str(path),body,'Clothes',subdiv_levels=0,material_type='NONE')
 bpy.context.view_layer.update()
 o=next(x for x in bpy.data.objects if x not in before and x.type=="MESH")
 m=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
 print('DATA',name,len(m.vertices),o.location[:],m.uv_layers.keys())
 a=bpy.data.objects.new(name,m)
 bpy.context.collection.objects.link(a)
 a.location=o.location
bpy.ops.wm.save_as_mainfile(filepath=str(root/'extra.blend'))
