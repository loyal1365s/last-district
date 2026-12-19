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
for n in designs:
 pick(s,'under',n)
 for k in ['front','side']:full(n+'-'+k,angles[k])
 render(n+'-strap',(.104,-.03,1.267),.228,(1,-3,1),250,250)
 render(n+'-edge',(.136,-.03,.86),.254,(2,-3,.4),250,250)
pick(s,'under','training')
for n,pt,span,d in [('face',(0,-.045,1.495),.318,(1,-3,.03)),('neck',(0,-.035,1.37),.19,(1,-3,0)),('shoulder',(.178,-.02,1.293),.24,(1,-3,.4)),('chest',(0,-.04,1.30),.355,(0,-3,.3)),('waist',(0,0,.995),.356,(0,-3,.07)),('hand',(.438,-.04,.985),.31,(0,-3,.1)),('thigh',(.131,0,.538),.278,(1,-3,0)),('shin',(.129,0,.28),.33,(1,-3,0))]:
 render(n,pt,span,d,320,350)
s['top']='shirt';s['bottom']='jeans';s['outer']='jacket';s['feet']='boots';s['under']='cotton_set'
for n in ['average','athletic','heavy']:
 preset(s,n)
 for k in ['front','side','rear']:full(n+'-'+k,angles[k])
s['head']='fedora';refresh(s)
for n in ['start','moved']:
 render(n,(0,0,1.51),.52,(1,-3,.1),320,360)
 objs['fedora'].q_pos=(.043,.005,.034);objs['fedora'].q_rot=(.08,.14,.12)
