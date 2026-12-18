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
s.visual_hair='ponytail01';s['hair_color']='espresso'
s['tone']='honey';shade(s,'tone')
s['top']='shirt';s['bottom']='jeans';s['outer']='jacket';s['feet']='boots'
preset(s,'athletic')
render('outfit',(0,0,.84),1.89,(1.6,-3,.18),460,680)
s['top']=s['bottom']=s['outer']=s['feet']=''
s.visual_base_top='berry';s.visual_base_bottom='sage'
preset(s,'average')
for value in (0,55,100):
    s.alpha_base_top=value
    s.alpha_base_bottom=value
    render('opacity'+str(value),(0,0,1.08),.77,(.55,-3,.04),360,390)
s['top']='tee';s['bottom']='trousers'
for style_id,shade_id in [('short02','gray'),('braid01','brown'),('long01','blond')]:
    s.visual_hair=style_id;s['hair_color']=shade_id;refresh(s)
    render(style_id,(0,0,1.4),.62,(2.2,-2.8,.18),370,410)
