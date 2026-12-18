extends SceneTree

func _initialize():
	run.call_deferred()

func run():
	var scene=load("res://benchmark/Berth.tscn").instantiate()
	root.add_child(scene)
	scene.review=true
	scene.moving=true
	scene.frame=180
	var heard:=false
	for i in 645:
		await physics_frame
		heard=heard or scene.audio.motor.playing
	print(scene.route.tick," ticks, ",scene.route.path_length," m, ",scene.audio.steps," steps, motor ",heard)
	if not heard or not scene.audio.interior or scene.audio.steps<40 or scene.audio.motor.playing or scene.route.tick!=640 or scene.route.failure!="":
		quit(6)
		return
	scene.set_physics_process(false)
	for speed in [1.55,3.2,6.0,0.0]:
		for i in 30:
			await physics_frame
			var before:=Vector2(scene.body.velocity.x,scene.body.velocity.z)
			scene.move_player(Vector3.ZERO if speed==0 else Vector3(1,0,-1),1.0/60,speed==6,speed==1.55)
			var after:=Vector2(scene.body.velocity.x,scene.body.velocity.z)
			if before.distance_to(after)>26.01/60:
				quit(8)
				return
		print("horizontal speed ",Vector2(scene.body.velocity.x,scene.body.velocity.z).length())
		if absf(Vector2(scene.body.velocity.x,scene.body.velocity.z).length()-speed)>.01:
			quit(9)
			return
	scene.audio.drive(Vector3.ONE,10,true)
	if scene.audio.engine.pitch_scale<=1 or not scene.audio.engine.playing:
		quit(7)
		return
	scene.queue_free()
	await process_frame
	OS.delay_msec(150)
	await process_frame
	quit()
