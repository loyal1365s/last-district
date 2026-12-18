import os,bpy
from pathlib import Path
from mathutils import Vector
exec(bpy.data.texts['preview.py'].as_string(),globals())
s=bpy.context.scene
suffix=s['version'].replace('.','')
dest=Path(os.environ['FIT_OUT'])/'Renders'
s.cycles.samples=36
s.cycles.seed=19
s.render.resolution_x=s.render.resolution_y=480
s.render.resolution_percentage=100
s['tone']='honey';shade(s,'tone')
def shot(label,center,span,offset):
    cam=s.camera;cam.data.ortho_scale=span
    cam.location=Vector(center)+Vector(offset)
    cam.rotation_euler=(-Vector(offset)).to_track_quat('-Z','Y').to_euler()
    s.render.filepath=str(dest/(label+suffix+'.png'))
    bpy.ops.render.render(write_still=True)
shot('face',(0,-.045,1.485),.30,(.65,-3,.12))
shot('cheek',(.032,-.065,1.48),.116,(1.8,-3,.06))
s.cycles.samples=9
s['top']='shirt';s['outer']='jacket';s['bottom']='jeans'
for p in ['average','athletic','heavy']:
    preset(s,p)
    print('OVERLAP',p,intersections(s),flush=True)
    shot('jacket-'+p,(0,0,1.08),1.18,(.72,-3,.15))
