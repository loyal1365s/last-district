import os,bpy
from pathlib import Path
from mathutils import Vector
exec(bpy.data.texts['preview.py'].as_string(),globals())
s=bpy.context.scene
out=Path(os.environ['FIT_OUT'])
s.render.resolution_x=s.render.resolution_y=236;s.render.resolution_percentage=100
s.cycles.samples=10
cam=s.camera
for name in styles:
    s['hair']=name;s['hair_color']='espresso';hair_update(s)
    target=Vector((0,0,1.426 if name in ('long01','braid01','ponytail01') else 1.49))
    cam.data.ortho_scale=.55 if target.z<1.46 else .39
    off=Vector((2.8,1.8,.26)) if name in ('long01','braid01','ponytail01') else Vector((1.1,-3,.12))
    cam.location=target+off
    cam.rotation_euler=(-off).to_track_quat('-Z','Y').to_euler()
    s.render.filepath=str(out/'Thumbnails'/(name+'.png'))
    bpy.ops.render.render(write_still=True)
