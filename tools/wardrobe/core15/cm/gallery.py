import os,bpy
from pathlib import Path
from mathutils import Vector
exec(bpy.data.texts['preview.py'].as_string(),globals())
s=bpy.context.scene
dest=Path(os.environ['FIT_OUT'])/'Renders'
s.cycles.samples=10
cam=s.camera
def render(label,focus,span,offset,w,h):
    s.render.resolution_x=w;s.render.resolution_y=h;s.render.resolution_percentage=100
    cam.data.ortho_scale=span
    cam.location=Vector(focus)+Vector(offset)
    cam.rotation_euler=(-Vector(offset)).to_track_quat('-Z','Y').to_euler()
    s.render.filepath=str(dest/(label+'.png'))
    bpy.ops.render.render(write_still=True)
s.cycles.samples=6;s.render.use_persistent_data=True
def full(n,d):render(n,(0,0,.84),1.88,d,312,464)
angles={'front':(0,-3,0),'rear':(0,3,0),'left':(-3,0,0),'side':(3,0,0)}
tool_command(s,'inspect')
for n,d in angles.items():full('surface-'+n,d)
tool_command(s,'inspect')
s['hair']='ponytail01'
preset(s,'average')
for k in bases:update_state(s,k,'restore')
full('base',(1,-3,0))
pick(s,'under','training')
full('training',(0,-3,0))
for n,pt,span,d in [('face',(0,-.045,1.495),.318,(1,-3,.03)),('neck',(0,-.035,1.37),.19,(1,-3,0)),('shoulder',(.178,-.02,1.293),.24,(1,-3,.4)),('chest',(0,-.04,1.30),.355,(0,-3,.3)),('waist',(0,0,.995),.356,(0,-3,.07)),('back',(0,0,1.31),.42,(0,3,.75)),('arm',(.293,-.055,1.18),.255,(0,-3,0)),('hand',(.438,-.04,.985),.31,(0,-3,.1)),('thigh',(.131,0,.538),.278,(1,-3,0)),('knee',(.13,0,.44),.23,(0,-3,0)),('shin',(.129,0,.28),.33,(1,-3,0)),('feet',(0,-.07,.07),.51,(1,-3,1))]:
 render(n,pt,span,d,320,350)
s['top']='shirt';s['bottom']='jeans';s['outer']='jacket';refresh(s)
full('outer',(0,-3,0))
tool_command(s,'inspect');full('clear-technical',(0,-3,0));tool_command(s,'inspect')
tool_command(s,'previous');full('restored',(0,-3,0))
clear_outfit(s);pick(s,'under','training');pick(s,'bottom','trousers')
choose_measure(s,'band','75')
for cup in [*chart['delta'],'manual']:
 choose_measure(s,'cup',cup)
 if cup=='manual':s.cm_chest=91.4
 for n,off in [('front',(0,-3,0)),('side',(3,0,0)),('angle',(2,-3,0))]:
    render('75'+cup+'-'+n,(0,0,1.2),1.04,off,330,410)
