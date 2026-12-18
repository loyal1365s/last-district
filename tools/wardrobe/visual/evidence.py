import os,bpy
from pathlib import Path
from mathutils import Vector
exec(bpy.data.texts['preview.py'].as_string(),globals())
s=bpy.context.scene
root=Path(os.environ['FIT_OUT'])/'Renders'
root.mkdir(exist_ok=True)
def render(label,profile,top,bottom,outer='',tone='sand',angle=0,close=False):
    for slot,name in zip(('top','bottom','outer'),(top,bottom,outer)):s[slot]=name
    s['tone']=tone;shade(s,'tone')
    preset(s,profile)
    s.cycles.samples=18 if close else 8
    s.render.resolution_x,s.render.resolution_y=(490,490) if close else (350,510)
    s.render.resolution_percentage=100
    cam=s.camera;cam.data.ortho_scale=.45 if close else 1.86
    center=Vector((0,-.045,1.48)) if close else Vector((0,0,.82))
    cam.location=center+Vector((3*math.sin(angle),-3*math.cos(angle),.05))
    cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler()
    s.render.filepath=str(root/(label+'.png'))
    bpy.ops.render.render(write_still=True)
render('skin','average','','',tone='honey',angle=.25,close=True)
render('base','average','','')
s['base_top']='berry';s['base_bottom']='sage'
for k in bases:shade(s,k)
for name in list(profiles)[:7]:render(name,name,'','',tone='honey')
render('coat','athletic','tee','jeans','jacket','umber',.24)
render('side','natural','shirt','skirt','','sand',1.57)
render('rear','slim','sweat','shorts','','pearl',3.14159)
render('deep','average','shirt','trousers',tone='deep',angle=-.28,close=True)
