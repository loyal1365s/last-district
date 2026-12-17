extends SceneTree
func _initialize():
	run.call_deferred()

func run():
	var source:="res://fixtures/AnimationLibrary_Godot_Standard.gltf"
	if not ResourceLoader.exists(source):
		printerr("Missing UAL test-only fixture")
		quit(2)
		return
	var actor=load(source).instantiate()
	var rig=preload("res://benchmark/performer.gd").new()
	root.add_child(rig)
	if not rig.bind(actor):
		quit(3)
		return
	var index:int=rig.skeleton.find_bone("DEF-thigh.L")
	var hand:int=rig.skeleton.find_bone("DEF-hand.R")
	var last:Quaternion=rig.skeleton.get_bone_pose_rotation(index)
	var prev:Quaternion=rig.skeleton.get_bone_pose_rotation(hand)
	for speed in [0.0,1.55,3.2,6.0,0.0,0.0]:
		var aim:bool=speed==0 and rig.ready_weight>0
		var ready:bool=speed==6 or aim
		var travel:=0.0
		var reach:=0.0
		for i in 70:
			rig.animate(1.0/60,Vector3.FORWARD*speed,1.0,aim,ready)
			await process_frame
			var pose:Quaternion=rig.skeleton.get_bone_pose_rotation(index)
			var wrist:Quaternion=rig.skeleton.get_bone_pose_rotation(hand)
			travel+=pose.angle_to(last)
			reach+=wrist.angle_to(prev)
			prev=wrist
			last=pose
		print(speed," thigh ",travel," wrist ",reach," aim ",rig.aim_weight)
		if (ready and rig.ready_weight<.99) or (aim and rig.aim_weight<.99) or (speed>0 and travel<.2) or (aim and absf(rig.rotation.y-1)>.01):
			quit(4)
			return
	quit()
