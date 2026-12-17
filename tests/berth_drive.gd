extends SceneTree
func _initialize():
	run.call_deferred()

func run():
	var scene=load("res://benchmark/Berth.tscn").instantiate()
	root.add_child(scene)
	scene.set_physics_process(false)
	await physics_frame
	scene.board()
	if scene.driving:
		quit(1)
		return
	scene.body.position=Vector3(.32,.02,17)
	scene.board()
	if not scene.driving or not scene.car.camera.current:
		quit(2)
		return
	for i in 90:
		await physics_frame
		scene.car.drive(1.0/60,1,.25 if i>60 else 0,false)
	scene.board()
	print(scene.car.position," speed ",scene.car.speed," yaw ",scene.car.rotation.y)
	if not scene.driving or scene.car.position.z>13 or scene.car.rotation.y<.03:
		quit(3)
		return
	for i in 55:
		await physics_frame
		scene.car.drive(1.0/60,0,0,true)
	scene.board()
	if scene.driving or not scene.eye.current or scene.body.collision_mask!=1:
		quit(4)
		return
	print("PASS: proximity, entry, steering, speed lockout, braking and exit")
	scene.finish_run()
