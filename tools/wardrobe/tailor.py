from pathlib import Path
import sys
sys.argv.append('Base')
exec((Path(__file__).resolve().parents[1]/'avatar/form.py').read_text().split('for folder,key,kind')[0])
for name in ['female_casualsuit01','male_casualsuit03','male_elegantsuit01','male_casualsuit05']:
 path=root/'art/clothes'/name/(name+'.mhclo')
 assert 'CC0' in path.read_text()[:500]
 HumanService.add_mhclo_asset(str(path),body,'Clothes',subdiv_levels=0,material_type='NONE')
 bpy.context.view_layer.update()
 o=bpy.data.objects['Human.'+name]
 m=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
 print('DATA',name,len(m.vertices),o.location[:],m.uv_layers.keys())
 a=bpy.data.objects.new(name,m)
 bpy.context.collection.objects.link(a)
 a.location=o.location
bpy.ops.wm.save_as_mainfile(filepath=str(root/'patterns.blend'))
