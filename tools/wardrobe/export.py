"""Write independent M inspection meshes. No skeleton or Unreal cloth binding."""
import bpy,os
from pathlib import Path
dest=Path(os.environ['FIT_OUT'])/'static'
dest.mkdir(exist_ok=True)
exec(bpy.data.texts['preview.py'].as_string(),globals())
for top,bottom in [('tee','trousers'),('shirt','trousers'),('jacket','jeans')]:
    dress('average',top,bottom,'M','M')
    for name in (top,bottom):
        o=bpy.data.objects[name]
        bpy.ops.object.select_all(action='DESELECT')
        o.select_set(True)
        bpy.context.view_layer.objects.active=o
        o.modifiers['Finish'].show_render=False
        o.modifiers['Finish'].show_viewport=False
        bpy.ops.export_scene.fbx(filepath=str(dest/(name+'.fbx')),use_selection=True,
            object_types={'MESH'},bake_anim=False,path_mode='COPY',embed_textures=True)
