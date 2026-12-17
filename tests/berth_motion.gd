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
	scene.audio.drive(Vector3.ONE,10,true)
	if scene.audio.engine.pitch_scale<=1 or not scene.audio.engine.playing:
		quit(7)
		return
	scene.queue_free()
	await process_frame
	OS.delay_msec(150)
	await process_frame
	quit()
