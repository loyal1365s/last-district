extends SceneTree
func _initialize():
	run.call_deferred()

func run():
	var source:="res://fixtures/AnimationLibrary_Godot_Standard.gltf"
	if not ResourceLoader.exists(source):
		quit(2)
		return
	var scene=load("res://benchmark/Berth.tscn").instantiate()
	root.add_child(scene)
	var asset=load(source)
	if not scene.cast.install(scene,[asset.instantiate(),asset.instantiate(),asset.instantiate(),asset.instantiate()]):
		quit(3)
		return
	var npc=scene.cast.crew[0]
	var pos:Vector3=npc.position
	scene.cast.aiming=true
	for i in 100:await physics_frame
	print("crew ",scene.cast.crew.size()," npc travel ",pos.distance_to(npc.position)," FOV ",scene.eye.fov)
	if pos.distance_to(npc.position)<1 or absf(scene.eye.fov-48)>.1 or not scene.cast.hero.visible:
		quit(4)
		return
	scene.body.position=npc.position+Vector3.BACK*1.6
	scene.cast.aiming=false
	await physics_frame
	pos=npc.position
	for i in 60:await physics_frame
	if pos.distance_to(npc.position)>.12 or scene.eye.fov<64:
		quit(5)
		return
	scene.body.position=Vector3(-3,.08,24)
	scene.review=true
	scene.moving=true
	scene.frame=180
	for i in 645:await physics_frame
	if scene.route.tick!=640 or scene.route.failure!="" or absf(scene.cast.pivot.rotation.y+PI*.5)>.01:
		quit(6)
		return
	print("PASS: approach stop and aim recovery")
	scene.finish_run()
