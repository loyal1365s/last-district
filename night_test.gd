extends SceneTree
func _initialize():call_deferred("run")
func wait_ticks(n):
	for i in n:await physics_frame
func run():
	if not OS.get_cmdline_user_args().has("--test-night"):
		quit(2)
		return
	var g=load("res://Night.tscn").instantiate()
	root.add_child(g)
	await wait_ticks(5)
	var path="user://night_test_"+str(Time.get_ticks_usec())+".json"
	g.story.path=path
	assert(g.ui.page=="title" and g.story.read_save()==null)
	g.ui.choose("settings")
	g.ui.cancel()
	g.ui.fa=true
	g.ui.apply()
	assert(g.ui.t("new")=="بازی جدید")
	g.ui.fa=false
	g.ui.apply()
	g.begin(null)
	g.ui.show_page("pause")
	g.ui.choose("equip")
	g.ui.choose("gun0")
	assert(g.ui.page=="play")
	await wait_ticks(45)
	var a=g.actor
	assert(a.is_on_floor())
	a.velocity.y=8
	await wait_ticks(10)
	assert(a.position.y>.5)
	await wait_ticks(60)
	assert(a.is_on_floor())
	g.ui.show_page("map")
	g.ui.cancel()
	a.position=g.target()
	g.interact()
	assert(g.story.stage==1)
	a.position=g.car.position
	g.vehicle()
	Input.action_press("ld_forward")
	await wait_ticks(60)
	assert(g.driving and g.car.speed>5)
	Input.action_release("ld_forward")
	g.car.position=g.target()
	g.car.speed=0
	await wait_ticks(2)
	g.vehicle()
	assert(not g.driving and g.story.stage==2)
	var guard=g.enemies[0]
	var original=guard.position
	guard.position=Vector3(26,3,-68)
	a.position=Vector3(26,0,-52)
	assert(not g.exposed_to(guard))
	a.position=Vector3(26,0,-73)
	assert(g.exposed_to(guard))
	guard.position=original
	g.shoot()
	assert(g.story.mag[0]==0)
	g.equip(1)
	await wait_ticks(25)
	for d in g.enemies:
		a.position=d.position+Vector3(0,0,6)
		a.position.y=0
		for i in 2:
			await wait_ticks(20)
			g.cam.position=a.position+Vector3.UP*1.35
			g.cam.look_at(d.position)
			g.shoot()
	print("drones ",g.story.drones)
	assert(g.story.stage==3)
	g.reload()
	await wait_ticks(90)
	assert(g.story.mag[1]==12)
	g.equip(2)
	await wait_ticks(25)
	g.shoot()
	assert(g.story.mag[2]==29)
	for stage in [3,4]:
		a.position=g.target()
		g.interact()
	assert(g.story.stage==5)
	g.begin(g.story.read_save())
	assert(g.story.stage==5 and g.story.gun==2)
	await wait_ticks(70)
	print("PASS Night Tide")
	await g.shutdown()
