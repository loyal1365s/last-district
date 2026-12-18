import bpy,sys,math,os
from mathutils import Vector
from pathlib import Path
root=Path(os.environ['FIT_OUT'])
s=bpy.context.scene
body=bpy.data.objects['Forma']
s.render.engine='CYCLES'
s.cycles.device='CPU'
s.cycles.samples=24
s.cycles.use_denoising=False
s.cycles.max_bounces=4
s.cycles.transparent_max_bounces=16
s.world.use_nodes=True
s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.38,.4,.43,1)
s.world.node_tree.nodes.get('Background').inputs[1].default_value=.55
def point(o,p):
 o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
for pos,power,size in [((-2,-3,3),165,2.4),((2,-2,2),100,2),((1,1,2.5),85,1.4)]:
 bpy.ops.object.light_add(type='AREA',location=pos)
 o=bpy.context.object;o.data.energy=power;o.data.size=size;point(o,(0,0,1))
bpy.ops.object.camera_add()
cam=bpy.context.object;s.camera=cam;cam.data.type='ORTHO'
def render(name,focus,span,angle=0,w=440,h=680,tilt=0):
 s.render.resolution_x=w;s.render.resolution_y=h;s.render.resolution_percentage=100
 cam.location=Vector(focus)+Vector((3*math.sin(angle),-3*math.cos(angle),tilt))
 point(cam,focus);cam.data.ortho_scale=span
 s.render.filepath=str(root/(name+'.png'))
 bpy.ops.render.render(write_still=True)
if 'before' in sys.argv:
 render('before',(0,-.05,1.49),.39,.22,400,400)
else:
 render('face',(0,-.05,1.49),.39,.22,600,600)
 for n,a in [('front',0),('profile',1.57),('rear',math.pi)]:render(n,(0,0,.82),1.81,a)
 render('hand',(.45,-.23,.92),.32,.52,540,540)
 render('feet',(0,-.1,.08),.58,.4,640,430,1.1)
 for name,key,val in [('slim','MassDown',.85),('heavy','MassUp',1),('shoulders','Breadth',.65),('hips','Pelvis',.65)]:
  k=body.data.shape_keys.key_blocks[key];k.value=val
  render(name,(0,0,.82),1.81,.25)
  k.value=0
