import bpy,os,glob
from mathutils import Matrix
objects=list(bpy.context.scene.objects)
rig=bpy.data.objects['Human.rig']
for o in objects:
 if o.type!='MESH':continue
 key=o.name.split('.')[-1]
 path={'Human':'skins/young_caucasian_female/*diffuse.png','high-poly':'eyes/materials/brown_eye.png'}.get(key,'*/'+key+'/'+key+'*.png')
 files=glob.glob('art/'+path)
 m=bpy.data.materials.new(key)
 m.use_nodes=True
 o.data.materials.clear()
 o.data.materials.append(m)
 n=m.node_tree.nodes
 link=m.node_tree.links.new
 bs=n.get('Principled BSDF')
 bs.inputs['Roughness'].default_value={'Human':.49,'high-poly':.18,'ponytail01':.4}.get(key,.71)
 for f in files:
  if '_ao.' in f:continue
  tex=n.new('ShaderNodeTexImage')
  tex.image=bpy.data.images.load(os.path.abspath(f))
  if '_normal' in f:
   tex.image.colorspace_settings.name='Non-Color'
   normal=n.new('ShaderNodeNormalMap')
   link(tex.outputs[0],normal.inputs['Color'])
   link(normal.outputs[0],bs.inputs['Normal'])
  else:
   link(tex.outputs[0],bs.inputs['Base Color'])
   if key in ['ponytail01','eyelashes01','eyebrow004']:
    link(tex.outputs[1],bs.inputs['Alpha'])
    m.surface_render_method='DITHERED'
 for mod in list(o.modifiers):
  if mod.type=='MASK':mod.show_render=True
bpy.ops.import_scene.gltf(filepath=os.path.abspath('rig/AnimationLibrary_Godot_Standard.gltf'))
src=bpy.data.objects['Rig']
names=dict(Hips='hips',Spine='spine.001',Spine1='spine.002',Spine2='spine.003',Head='head',Neck='neck')
for side in ['Left','Right']:
 for a,b in zip('Shoulder Arm ForeArm Hand UpLeg Leg Foot ToeBase'.split(),'shoulder upper_arm forearm hand thigh shin foot toe'.split()):
  names[side+a]=b+'.'+side[0]
pairs=[]
for bone in rig.pose.bones:
 k=bone.name.split(':')[-1]
 if k in names:
  bone.name='DEF-'+names[k]
  pairs.append((bone,src.pose.bones[bone.name]))
 else:bone.name=k
rig.animation_data_create()
for key in ['Idle_Loop','Walk_Loop','Jog_Fwd_Loop','Sprint_Loop','Pistol_Idle_Loop','Pistol_Aim_Neutral','Driving_Loop','Interact']:
 a=bpy.data.actions[key+'_Rig']
 src.animation_data.action=a
 dest=bpy.data.actions.new(key)
 rig.animation_data.action=dest
 previous={}
 for frame in range(int(a.frame_range[0]),int(a.frame_range[1])+1):
  bpy.context.scene.frame_set(frame)
  posed={}
  for t,s in pairs:
   # Transfer rest-relative orientations in armature space, retaining target limb lengths.
   q=s.matrix.to_quaternion() @ s.bone.matrix_local.to_quaternion().inverted() @ t.bone.matrix_local.to_quaternion()
   if 'upper_arm' in t.name or 'forearm' in t.name or 'hand.' in t.name:
    q=s.matrix.to_quaternion() @ s.bone.matrix_local.to_quaternion().inverted() @ t.bone.vector.rotation_difference(s.bone.vector) @ t.bone.matrix_local.to_quaternion()
   posed[t.name]=q
   t.rotation_mode='QUATERNION'
   rest=t.bone.matrix_local.to_quaternion()
   if t.parent:
    t.rotation_quaternion=rest.inverted() @ t.parent.bone.matrix_local.to_quaternion() @ posed[t.parent.name].inverted() @ q
   else:
    t.rotation_quaternion=rest.inverted() @ q
    t.location=rest.inverted() @ ((s.matrix.translation-s.bone.head_local)*.9)
   if t.name in previous and t.rotation_quaternion.dot(previous[t.name])<0:
    t.rotation_quaternion.negate()
   previous[t.name]=t.rotation_quaternion.copy()
   t.keyframe_insert('rotation_quaternion',frame=frame)
   if t.name=='DEF-hips':t.keyframe_insert('location',frame=frame)
 rig.animation_data.action=None
 tr=rig.animation_data.nla_tracks.new()
 tr.name=key
 tr.strips.new(key,0,dest)
 tr.mute=True
bpy.ops.object.select_all(action='DESELECT')
for o in objects:o.select_set(True)
bpy.context.view_layer.objects.active=rig
bpy.ops.export_scene.gltf(filepath=os.path.abspath('MaraBody.glb'),use_selection=True,export_apply=True,export_animation_mode='NLA_TRACKS',export_force_sampling=True)
