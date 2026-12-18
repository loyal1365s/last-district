import bpy,math,os,json
from pathlib import Path
from mathutils import Vector
root=Path(os.environ['FIT_OUT'])
exec(bpy.data.texts['preview.py'].as_string(),globals())
s=bpy.context.scene
cam=s.camera
def point(o,p):
 o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
def render(name,focus,span,angle=0,w=440,h=680,tilt=0):
 s.render.resolution_x=w;s.render.resolution_y=h;s.render.resolution_percentage=100
 cam.location=Vector(focus)+Vector((3*math.sin(angle),-3*math.cos(angle),tilt))
 point(cam,focus);cam.data.ortho_scale=span
 s.render.filepath=str(root/(name+'.png'))
 bpy.ops.render.render(write_still=True)
checks={}
for label,profile,top,lower,size in [('regular','average','tee','trousers','M'),('shirt','average','shirt','trousers','M'),('jacket','average','jacket','jeans','M'),('slim','slim','tee','trousers','M'),('heavy','heavy','tee','trousers','M'),('tight','average','tee','trousers','S'),('loose','average','tee','trousers','XL')]:
 checks[label]=dress(profile,top,lower,size,size)
 (root/'checks.json').write_text(json.dumps(checks,indent=2))
 render(label,(0,0,.82),1.81,0)
 if label=='regular':
    render('side',(0,0,.82),1.81,1.57)
    render('rear',(0,0,.82),1.81,math.pi)
 if label=='shirt':render('detail',(0,-.05,1.21),.54,.4,560,520)
