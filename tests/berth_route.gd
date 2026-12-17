extends SceneTree

var scene
func _initialize():
	run.call_deferred()

func walk(dir:Vector3, ticks:int):
	for i in ticks:
		await physics_frame
		scene.move_body(dir,1.0/60,true)
	print(scene.body.position)

func activate():
	var key:=InputEventKey.new()
	key.physical_keycode=KEY_F
	key.pressed=true
	scene._input(key)

func run():
	scene=load("res://benchmark/Berth.tscn").instantiate()
	root.add_child(scene)
	scene.set_physics_process(false)
	activate()
	if scene.site.opened:
		quit(1)
		return
	await walk(Vector3.FORWARD,200)
	await walk(Vector3.RIGHT,107)
	if not scene.can_open():
		quit(2)
		return
	await walk(Vector3.FORWARD,40)
	await walk(Vector3.RIGHT,30)
	if scene.body.position.x>=9:
		quit(3)
		return
	await walk(Vector3.LEFT,10)
	await walk(Vector3.BACK,40)
	activate()
	if not scene.site.opened:
		quit(4)
		return
	await walk(Vector3.ZERO,200)
	await walk(Vector3.FORWARD,40)
	await walk(Vector3.RIGHT,85)
	if scene.body.position.x<14 or not scene.body.is_on_floor():
		quit(5)
		return
	print("PASS: switch range, closed gate, shutter and interior")
	scene.queue_free()
	await process_frame
	OS.delay_msec(150)
	await process_frame
	quit()
