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
s.cycles.samples=12;s.render.use_persistent_data=True
s['hair']='ponytail01';s['top']='shirt';s['bottom']='jeans';s['outer']='jacket';s['feet']='boots';s['under']='cotton_set'
preset(s,'average')
def body(label,offset=(0,-3,0)):render(label,(0,0,.84),1.88,offset,312,464)
body('average-front')
render('face',(0,-.045,1.495),.327,(1,-3,.03),430,490)
s['outer']=s['top']=s['bottom']=s['feet']=''
for n in designs:
    pick(s,'under',n)
    body(n)
    objs[n].hide_render=True
s['top']='tee';s['bottom']='trousers';s['under']='cotton_set'
refresh(s)
for index in [100,48]:
    objs['tee'].q_opacity=index
    render('opacity'+str(index),(0,0,1.12),.84,(1,-3,0),330,350)
objs['tee'].q_pos=(.026,0,.025);objs['tee'].q_uniform=1.06
render('offset',(0,0,1.12),.84,(1,-3,0),330,350)
s['top']='shirt';s['bottom']='jeans';s['outer']='jacket';s['feet']='boots'
for n in ('average','slim','athletic','muscular','broad','heavy','curvy'):
    preset(s,n)
    for k,d in [('front',(0,-3,0)),('side',(3,0,0)),('rear',(0,3,0))]:
        if (n,k)!=('average','front'):body(n+'-'+k,d)
s['outer']=s['bottom']=s['top']=s['feet']=s['under']=s['hair']=''
for k in bases:s['present_'+k]=False
preset(s,'average')
objs['Features'].hide_render=True
mat=bpy.data.materials.new('Engineering inspection');mat.use_nodes=True
g=mat.node_tree;w=g.nodes.new('ShaderNodeWireframe');w.inputs[0].default_value=.00034
mix=g.nodes.new('ShaderNodeMixRGB');mix.inputs[1].default_value=(.084,.225,.38,1);mix.inputs[2].default_value=(.01,.028,.05,1)
g.links.new(w.outputs[0],mix.inputs[0]);g.links.new(mix.outputs[0],g.nodes['Principled BSDF'].inputs[0])
for i in range(2):objs['Forma'].data.materials[i]=mat
objs['Forma'].modifiers['Surface'].render_levels=0
body('topology')
render('hand',(.452,-.054,.94),.32,(0,-3,.15),330,410)
render('feet',(0,-.015,.075),.49,(1,-3,1),410,290)
