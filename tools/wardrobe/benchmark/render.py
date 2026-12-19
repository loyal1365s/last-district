import os,bpy
from pathlib import Path
from mathutils import Vector
exec(bpy.data.texts['preview.py'].as_string(),globals())
s=bpy.context.scene
tag=Path(bpy.data.filepath).parent.name
dest=Path(os.environ['FIT_OUT'])/'Renders'
cam=s.camera
s.cycles.samples=10;s.render.use_persistent_data=True
def shot(n,pt,span,d,w=432,h=488):
    s.render.resolution_x=w;s.render.resolution_y=h;s.render.resolution_percentage=100
    cam.data.ortho_scale=span
    cam.location=Vector(pt)+Vector(d)
    cam.rotation_euler=(-Vector(d)).to_track_quat('-Z','Y').to_euler()
    s.render.filepath=str(dest/(tag+'-'+n+'.png'))
    bpy.ops.render.render(write_still=True)
def body(n,d=(0,-3,0)):shot(n,(0,0,.865),1.96,d,460,680)
clear_outfit(s);preset(s,'average')
s['hair']='ponytail01' if tag=='A' else 'short02'
assert pick(s,'under','training')
body('front')
dz=cache['current'][:,2].max()-cache['rest'][:,2].max()
shot('face',(0,-.045,1.495+dz),.335,(1,-3,.03))
shot('hand',(.444,-.217,.948+dz*.6),.26,(.6,-3,1))
shot('feet',(0,-.084,.075),.49,(1,-3,1.42),456,332)
shot('skin',(0,-.06,1.47+dz),.157,(2,-3,0))
for name,d in [('side',(3,0,0)),('rear',(0,3,0)),('angle',(2,-3,0))]:body(name,d)
for name in ['slim','heavy']:preset(s,name);body(name)
preset(s,'average')
choose_measure(s,'band','75')
for cup in ['A','E']:
    choose_measure(s,'cup',cup);body('75'+cup,(2,-3,0))
