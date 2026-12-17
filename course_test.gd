extends SceneTree
var g
func _initialize():
	call_deferred("run")
func ticks(n):
	for i in n:await physics_frame
func run():
	g=load("res://Yard.tscn").instantiate()
	root.add_child(g)
	await ticks(3)
	g.set_play(true)
	var c=g.cam
	var a=g.actor
	c.invert_y=false
	c.side=1
	for pair in [["forward",Vector3.FORWARD],["back",Vector3.BACK],["left",Vector3.LEFT],["right",Vector3.RIGHT]]:
		g.reset_course()
		Input.action_press("ld_"+pair[0])
		await ticks(30)
		Input.action_release("ld_"+pair[0])
		assert((a.position-Vector3(0,0,16)).dot(pair[1])>1.9)
	g.reset_course()
	Input.action_press("ld_forward")
	Input.action_press("ld_right")
	await ticks(30)
	assert(a.position.x>1.3 and a.position.z<14.7 and a.velocity.length()<5.1)
	Input.action_release("ld_right")
	g.reset_course()
	c.yaw=PI/2
	await ticks(30)
	assert(a.position.x< -1.9)
	Input.action_release("ld_forward")
	g.reset_course()
	for i in 36:c.look(Vector2(10/c.sensitivity,0))
	assert(abs(c.yaw)<0.001)
	c.look(Vector2(0,5000))
	assert(is_equal_approx(c.pitch,-1.13))
	c.look(Vector2(0,-5000))
	assert(is_equal_approx(c.pitch,1.25))
	g.reset_course()
	await ticks(40)
	c.side=-1
	Input.action_press("ld_aim")
	var last=c.position
	for i in 40:
		await ticks(1)
		assert(last.distance_to(c.position)<0.75)
		last=c.position
	assert(c.shoulder< -0.7 and c.fov<53)
	Input.action_release("ld_aim")
	await ticks(40)
	assert(c.fov>67)
	g.reset_course()
	Input.action_press("ld_forward")
	await ticks(300)
	assert(a.position.z< -8 and abs(a.position.y)<0.01)
	print("lane ",a.position)
	g.reset_course()
	a.position=Vector3(13,0,10)
	await ticks(1)
	assert(c.distance<1.9 and c.position.z<11.5)
	g.reset_course()
	a.position=Vector3(13,0,16)
	await ticks(90)
	assert(a.position.z>12.9 and a.position.z<13.1)
	Input.action_press("ld_right")
	await ticks(100)
	assert(a.position.x>17 and a.position.z<12)
	print("PASS wall slide, orbit, aim, movement, clearance")
	quit()
