extends SceneTree

func _initialize():
	run.call_deferred()

func run():
	for path in ["res://benchmark/Mara.tscn","res://benchmark/Berth.tscn"]:
		var scene=load(path).instantiate()
		root.add_child(scene)
		await physics_frame
		var actor=scene.performer if path.ends_with("Mara.tscn") else scene.cast.hero
		if not actor or actor.skeleton.get_bone_count()!=52:
			quit(2)
			return
		var meshes=actor.find_children("*","MeshInstance3D",true,false)
		var player=actor.find_children("*","AnimationPlayer",true,false)[0]
		var changed:=0
		for mesh in meshes:
			if mesh.get_surface_override_material(0):changed+=1
		print(path," meshes ",meshes.size()," surfaces adjusted ",changed," clips ",player.get_animation_list())
		if meshes.size()!=7 or changed<6:
			quit(3)
			return
		if path.ends_with("Mara.tscn"):
			for clip in scene.CLIPS:
				if not player.has_animation(clip):
					quit(4)
					return
				scene.index=scene.CLIPS.find(clip)
				scene.play()
				for v in scene.VIEWS.size():
					scene.view=v
					await process_frame
			scene.queue_free()
			await process_frame
		else:
			scene.review=true
			scene.moving=true
			scene.frame=180
			for i in 645:await physics_frame
			if scene.route.tick!=640 or scene.route.failure!="":
				quit(5)
				return
			print("PASS Mara route ",scene.body.position)
			scene.finish_run()
