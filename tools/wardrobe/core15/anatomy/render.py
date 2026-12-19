import os,bpy
from pathlib import Path
from mathutils import Vector
before=os.environ.get('OLD')=='1'
exec(bpy.data.texts['Baseline.py' if before else 'preview.py'].as_string(),globals())
if before:
 for o in objs:
    if 'Studio clearance' in o.modifiers:o.modifiers['Studio clearance'].show_render=False
if before:objs['Forma'].data.materials[0]=bpy.data.materials['Reference skin']
s=bpy.context.scene
dest=Path(os.environ['FIT_OUT'])/'Renders'
s.cycles.samples=10
cam=s.camera
def render(label,focus,span,offset,w,h):
    s.render.resolution_x=w;s.render.resolution_y=h;s.render.resolution_percentage=100
    cam.data.ortho_scale=span
    cam.location=Vector(focus)+Vector(offset)
    cam.rotation_euler=(-Vector(offset)).to_track_quat('-Z','Y').to_euler()
    s.render.filepath=str(dest/(('old-' if before else '')+label+'.png'))
    bpy.ops.render.render(write_still=True)
s.cycles.samples=14;s.render.use_persistent_data=True
def full(n,d):render(n,(0,0,.84),1.88,d,432,640)
angles={'front':(0,-3,0),'rear':(0,3,0),'left':(-3,0,0),'side':(3,0,0)}
s['hair']='ponytail01'
clear_outfit(s);preset(s,'average')
pick(s,'under','training')
full('training',(0,-3,0));full('rear',(0,3,0))
render('portrait',(0,-.045,1.495),.318,(1.8,-3,.03),434,488)
render('hand',(.444,-.217,.948),.238,(.6,-3,1),410,412)
cam.data.clip_start=.889
render('palm',(.455,-.238,.929),.216,(-.712,.266,-.650),378,410)
cam.data.clip_start=.01
render('feet',(0,-.084,.075),.49,(1,-3,1.42),456,332)
if not before:
 for n,pt,span,d in [('face',(0,-.045,1.495),.318,(1,-3,.03)),('neck',(0,-.035,1.37),.19,(1,-3,0)),('shoulder',(.178,-.02,1.293),.24,(1,-3,.4)),('chest',(0,-.04,1.30),.355,(0,-3,.3)),('waist',(0,0,.995),.356,(0,-3,.07)),('back',(0,0,1.31),.42,(0,3,.75)),('arm',(.293,-.055,1.18),.255,(0,-3,0)),('hand',(.438,-.04,.985),.31,(0,-3,.1)),('thigh',(.131,0,.538),.278,(1,-3,0)),('knee',(.13,0,.44),.23,(0,-3,0)),('shin',(.129,0,.28),.33,(1,-3,0)),('feet',(0,-.07,.07),.51,(1,-3,1))]:
    if n not in ['hand','feet']:render(n,pt,span,d,384,420)
 pick(s,'under','cotton_set');full('cotton',(1,-3,0))
 s['top']='shirt';s['bottom']='jeans';s['outer']='jacket';refresh(s)
 full('outer',(1,-3,0))
clear_outfit(s);pick(s,'under','training');pick(s,'bottom','trousers')
choose_measure(s,'band','75')
s.cycles.samples=12
for c in ['AA','A','B','C','D','E','F']:
 if before and c not in ['AA','C','F']:continue
 choose_measure(s,'cup',c)
 for k,d in [('side',(3,0,0)),('front',(0,-3,0)),('angle',(2,-3,0)),('detail',(2,-2,.07))]:
    close=k=='detail'
    render('75'+c+'-'+k,(0,-.05,1.159 if close else 1.2),.53 if close else 1.05,d,396,444)
