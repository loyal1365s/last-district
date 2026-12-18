extends Node3D
# Expects a skinned character authored on the UAL Standard Godot rest pose.
# No bundled fallback mesh. The source library is a test fixture only.
var tree:=AnimationTree.new()
var skeleton:Skeleton3D
var velocity_blend:=0.0
var aim_weight:=0.0
var ready_weight:=0.0

func clip(key:String)->AnimationNodeAnimation:
	var node:=AnimationNodeAnimation.new()
	node.animation=key
	return node

func bind(actor:Node3D)->bool:
	var players:=actor.find_children("*","AnimationPlayer")
	var rigs:=actor.find_children("*","Skeleton3D")
	if players.size()!=1 or rigs.size()!=1:return false
	var player:=players[0] as AnimationPlayer
	skeleton=rigs[0]
	for bone in ["DEF-hips","DEF-head","DEF-hand.R","DEF-foot.L"]:
		if skeleton.find_bone(bone)<0:return false
	for key in ["Idle","Walk","Jog_Fwd","Sprint","Pistol_Idle","Pistol_Aim_Neutral"]:
		if not player.has_animation(key):return false
		var anim:=player.get_animation(key)
		if anim.length<=0:return false
		for i in anim.get_track_count():
			var path:=anim.track_get_path(i)
			if path.get_subname_count() and skeleton.find_bone(path.get_subname(0))<0:return false
	add_child(actor)
	for mesh in actor.find_children("*","MeshInstance3D",true,false):
		for layer in mesh.mesh.get_surface_count():
			var source=mesh.mesh.surface_get_material(layer)
			if not source is StandardMaterial3D:continue
			var mat:StandardMaterial3D=source.duplicate()
			match source.resource_name:
				"Human":
					mat.roughness=.54
					mat.metallic_specular=.31
					mat.subsurf_scatter_enabled=true
					mat.subsurf_scatter_strength=.085
				"high-poly":mat.roughness=.14
				"ponytail01","eyelashes01","eyebrow004":
					mat.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA_DEPTH_PRE_PASS
					mat.cull_mode=BaseMaterial3D.CULL_DISABLED
					mat.roughness=.57
				"male_casualsuit05":mat.normal_scale=.78
				_:continue
			mesh.set_surface_override_material(layer,mat)
	var blend:=AnimationNodeBlendTree.new()
	var gait:=AnimationNodeBlendSpace1D.new()
	gait.min_space=0
	gait.max_space=6
	for pair in [["Idle",0.0],["Walk",1.55],["Jog_Fwd",3.2],["Sprint",6.0]]:
		gait.add_blend_point(clip(pair[0]),pair[1],-1,pair[0])
	blend.add_node("Gait",gait)
	blend.add_node("Low",clip("Pistol_Idle"))
	blend.add_node("Sight",clip("Pistol_Aim_Neutral"))
	var stance:=AnimationNodeBlend2.new()
	stance.filter_enabled=true
	var spine:=skeleton.find_bone("DEF-spine.001")
	if spine<0:return false
	var root:=player.get_node(player.root_node)
	for i in skeleton.get_bone_count():
		var ancestor:=i
		while ancestor>=0 and ancestor!=spine:ancestor=skeleton.get_bone_parent(ancestor)
		if ancestor==spine:
			stance.set_filter_path(NodePath(str(root.get_path_to(skeleton))+":"+skeleton.get_bone_name(i)),true)
	blend.add_node("Stance",stance)
	blend.add_node("Aim",AnimationNodeBlend2.new())
	blend.connect_node("Aim",0,"Low")
	blend.connect_node("Aim",1,"Sight")
	blend.connect_node("Stance",0,"Gait")
	blend.connect_node("Stance",1,"Aim")
	blend.connect_node("output",0,"Stance")
	add_child(tree)
	tree.tree_root=blend
	tree.anim_player=tree.get_path_to(player)
	tree.root_node=tree.get_path_to(root)
	tree.active=true
	return true

func animate(dt:float,v:Vector3,yaw:float,aim:bool,armed:bool):
	var horizontal:=Vector2(v.x,v.z)
	velocity_blend=move_toward(velocity_blend,horizontal.length(),dt*12)
	aim_weight=move_toward(aim_weight,float(aim),dt*6)
	ready_weight=move_toward(ready_weight,float(armed or aim),dt*6)
	if aim or horizontal.length()>.05:
		rotation.y=lerp_angle(rotation.y,yaw if aim else atan2(-v.x,-v.z),1-exp(-12*dt))
	tree.set("parameters/Gait/blend_position",velocity_blend)
	tree.set("parameters/Stance/blend_amount",ready_weight)
	tree.set("parameters/Aim/blend_amount",aim_weight)
