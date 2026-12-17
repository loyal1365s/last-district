extends Node3D
const Kit=preload("res://kit.gd")
var port=preload("res://port.gd").new()
var hud=preload("res://hud.gd").new()
var audio=preload("res://sound.gd").new()
var cam=Camera3D.new()
var kit=Kit.new()
var hero
var car
var beacon
var cases=[]
var actors=[]
var taken=[]
var mode="title"
var hp=100.0
var heat=0.0
var stage=0
var velocity=0.0
var driving=false
var timer=0.0
var message=""
var home=Vector3(0,0,48)
var ledger=Vector3(0,0,-39)
var radio=Vector3(39,0,48)
var loot=[Vector3(-38,0,18),Vector3(37,0,-17),Vector3(-33,0,-51)]
var path="user://shift1.json"
var last_seen=Vector3.ZERO
func _ready():
	add_child(port)
	port.build()
	add_child(cam)
	add_child(audio)
	hero=port.person(home,"ff952e")
	car=port.coupe(home+Vector3(4,0,5))
	beacon=port.group(ledger)
	for i in range(3):
		port.box(beacon,0,0.4+i*0.65,0,1.25-i*0.32,0.22,1.25-i*0.32,"ffdf86")
	for p in loot+[home]:
		var n=port.group(p)
		port.box(n,0,0.45,0,1.25,0.9,1,"184957")
		port.box(n,0,0.8,0,1.3,0.18,1.06,"52ffcf")
		cases.append(n)
	add_child(hud)
	hud.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	hud.g=self
	reset()
	mode="title"
	camera()
	if "--qa" in OS.get_cmdline_user_args():call_deferred("qa")

func reset():
	for a in actors:a.body.queue_free()
	actors.clear()
	kit=Kit.new()
	hp=100
	heat=0
	stage=0
	taken=[]
	timer=0
	velocity=0
	driving=false
	hero.position=home
	hero.show()
	car.position=home+Vector3(4,0,5)
	car.rotation.y=0
	spawn(Vector3(-4,0,-32),false)
	spawn(Vector3(5,0,-42),false)
	mode="play"
	refresh()

func refresh():
	for i in range(3):cases[i].visible=i not in taken
	beacon.visible=stage<2
	beacon.position=target()
	camera()

func spawn(p,police):
	actors.append({"body":port.person(p,"357aff" if police else "de3432"),"hp":90,"police":police,"delay":1.2,"goal":p})

func camera():
	cam.position=hero.position+Vector3(0,19,14)
	cam.look_at(hero.position+Vector3(0,0,-2))
	cam.fov=59 if driving else 56

func target():
	return ledger if stage==0 else radio
func guards():
	return actors.any(func(a):return not a.police and a.hp>0)
func objective():
	if stage==2:return "On air   /   Shift complete. Explore the quay."
	if stage==0 and guards():return "Clear both red guards at the north register."
	return ("Recover register" if stage==0 else "Deliver to June at southeast radio")+"   •   %d m"%hero.position.distance_to(target())
func say(s):
	message=s
	timer=3
func near(p):
	return hero.position.distance_to(p)<3.5
func hint():
	if driving:return "W/S   Accelerate / reverse      A/D   Steer      Space   Brake"
	if stage<2 and near(target()):return "F    Access register / radio"
	if near(home):return "F    Resupply + armor  $40      •      F5   Save     F9   Load"
	for i in range(3):
		if i not in taken and near(loot[i]):return "F   Salvage case"
	if near(car.position):return "E   Drive coupe"
	return "WASD   Move      Shift   Sprint      R   Reload      F5   Save"

func interact():
	if driving:return
	if stage<2 and near(target()):
		if guards():
			say("The guards still have the register locked.")
			return
		stage+=1
		if stage==1:say("Mara   /   Eli signed it too. June, keep the channel open.")
		else:
			kit.cash+=300
			say("June   /   You're live, Mara. Read every name.    +$300")
		refresh()
	elif near(home):
		if kit.cash<40:say("Find mint salvage cases to pay for supplies.")
		else:
			kit.cash-=40
			kit.stock=[48,90,24]
			kit.armor=50
			hp=100
			say("Armor fitted. Health and reserves restored.")
	else:
		for i in range(3):
			if i not in taken and near(loot[i]):
				taken.append(i)
				kit.cash+=40
				say("Salvage complete   +$40" if taken.size()==3 else "Recovered cargo   +$40")
				refresh()
				break

func enter_exit():
	if driving:
		for dir in [car.basis.x,-car.basis.x,car.basis.z,-car.basis.z]:
			var p=car.position+dir*2.9
			if port.valid(p,0.5):
				hero.position=p
				driving=false
				velocity=0
				hero.show()
				break
	elif near(car.position):
		driving=true
		hero.hide()
		hero.position=car.position

func _input(e):
	if not e is InputEventKey or not e.pressed or e.echo:return
	var k=e.keycode
	if k==KEY_F9:
		load_game()
		return
	if mode!="play":
		if k==KEY_Q:get_tree().quit()
		if k==KEY_ENTER or (mode=="pause" and k==KEY_ESCAPE):
			if mode=="pause":mode="play"
			else:reset()
		return
	match k:
		KEY_ESCAPE:mode="pause"
		KEY_F5:save_game()
		KEY_E:enter_exit()
		KEY_F:interact()
		KEY_R:kit.reload_mag()
		KEY_1,KEY_2,KEY_3:
			kit.slot=k-KEY_1
			kit.reload_time=0

func axis(a,b):
	return float(Input.is_key_pressed(a))-float(Input.is_key_pressed(b))

func drive(dt,power,steer):
	velocity=move_toward(velocity,0 if Input.is_key_pressed(KEY_SPACE) else power*(22 if power>0 else 9),dt*(35 if Input.is_key_pressed(KEY_SPACE) else 11))
	car.rotation.y+=steer*dt*1.85*clamp(velocity/4,-1,1)
	var p=car.position-car.basis.z*velocity*dt
	if port.valid(p,2.5):car.position=p
	else:
		hp-=abs(velocity)*0.35
		velocity=0
	hero.position=car.position

func walk(dt):
	var d=Vector3(axis(KEY_D,KEY_A),0,axis(KEY_S,KEY_W)).normalized()*dt*(10 if Input.is_key_pressed(KEY_SHIFT) else 6)
	step_foot(d)
	aim()

func step_foot(d):
	for i in range(4):
		var limb=hero.get_child([0,1,3,4][i])
		limb.position.z=(-0.06 if i%2 else 0.0)+(sin(Time.get_ticks_msec()*0.014)*0.18*(1 if i<2 else -1) if d.length()>0 else 0.0)
	for delta in [Vector3.RIGHT*d.x,Vector3.BACK*d.z]:
		var p=hero.position+delta
		if port.valid(p,0.5) and p.distance_to(car.position)>1.55:hero.position=p

func aim():
	camera()
	var mouse=get_viewport().get_mouse_position()
	var point=Plane(Vector3.UP,1).intersects_ray(cam.project_ray_origin(mouse),cam.project_ray_normal(mouse))
	if point!=null:
		point.y=0
		if hero.position.distance_to(point)>0.05:hero.look_at(point)
	if Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT):shoot()

func shoot():
	if not kit.fire():return
	audio.pulse(kit.gun()[6])
	heat=14
	last_seen=hero.position
	var best=null
	var reach=kit.gun()[3]
	for a in actors:
		if a.hp<=0:continue
		var v=a.body.position-hero.position
		var along=v.dot(-hero.basis.z)
		if along>0 and along<reach and abs(v.dot(hero.basis.x))<0.75+along*(0.14 if kit.slot==2 else 0.025) and port.clear(hero.position,a.body.position):
			best=a
			reach=along
	if best:
		best.hp-=kit.gun()[2]
		if best.hp<=0:best.body.hide()
		else:best.delay+=0.18
	var beam=port.box(port,0,0,0,0.05,0.05,reach,"ffdf86")
	beam.transform=hero.transform
	beam.position+=Vector3.UP*1.25-hero.basis.z*reach*0.5
	get_tree().create_timer(0.06).timeout.connect(beam.queue_free)

func think(dt):
	heat=max(0,heat-dt)
	if heat>0 and not actors.any(func(a):return a.police and a.hp>0):
		var p=hero.position
		p.z+=22 if p.z<0 else -22
		if not port.valid(p,1):p.x=0
		spawn(p,true)
	for a in actors.duplicate():
		if a.police and (heat==0 or a.hp<=0):
			a.body.queue_free()
			actors.erase(a)
			continue
		if a.hp<=0:continue
		var b=a.body
		var distance=b.position.distance_to(hero.position)
		var seen=distance<(26 if a.police else 18) and port.clear(b.position,hero.position)
		if seen:
			a.goal=hero.position
			if a.police:last_seen=a.goal
		elif a.police:a.goal=last_seen
		if b.position.distance_to(a.goal)>0.1:b.look_at(a.goal)
		if (not seen or distance>8) and b.position.distance_to(a.goal)>0.4:
			var next=b.position-b.basis.z*dt*(4.2 if a.police else 2.1)
			if port.valid(next,0.4):b.position=next
		a.delay-=dt
		if seen and distance<11 and a.delay<=0:
			a.delay=1.35
			var damage=4 if driving else 9
			var soak=min(kit.armor,damage)
			kit.armor-=soak
			hp-=damage-soak
			audio.pulse(130)

func _process(dt):
	hud.queue_redraw()
	if mode!="play":return
	dt=min(dt,0.05)
	timer-=dt
	kit.update(dt)
	beacon.rotation.y+=dt
	if driving:drive(dt,axis(KEY_W,KEY_S),axis(KEY_A,KEY_D))
	else:walk(dt)
	think(dt)
	camera()
	if hp<=0:mode="dead"

func save_game():
	if heat>0 or driving or hp<=0:
		say("Stop on foot and wait for search to end.")
		return
	var f=FileAccess.open(path,FileAccess.WRITE)
	if not f:
		say("Checkpoint write failed.")
		return
	f.store_string(JSON.stringify([stage,taken,kit.cash,kit.armor,kit.rounds,kit.stock,hp,hero.position.x,hero.position.z,car.position.x,car.position.z,car.rotation.y,actors[0].hp,actors[1].hp,kit.slot]))
	say("Checkpoint saved.")

func load_game():
	if not FileAccess.file_exists(path):return
	var s=JSON.parse_string(FileAccess.get_file_as_string(path))
	if not s is Array or s.size()!=15:return
	reset()
	stage=int(s[0])
	taken=s[1].map(func(i):return int(i))
	kit.cash=int(s[2])
	kit.armor=int(s[3])
	kit.rounds=s[4]
	kit.stock=s[5]
	hp=s[6]
	hero.position=Vector3(s[7],0,s[8])
	car.position=Vector3(s[9],0,s[10])
	car.rotation.y=s[11]
	for i in range(2):
		actors[i].hp=s[12+i]
		actors[i].body.visible=actors[i].hp>0
	kit.slot=int(s[14])
	refresh()
	say("Checkpoint loaded.")

func qa():
	path="user://qa.json"
	reset()
	hero.position=car.position
	enter_exit()
	for i in range(60):drive(1.0/60,1,0)
	assert(driving and car.position.z<49)
	enter_exit()
	assert(not driving)
	for p in loot:
		hero.position=p
		interact()
		interact()
	assert(kit.cash==120)
	hero.position=home
	interact()
	assert(kit.armor==50)
	hero.position=ledger
	interact()
	assert(stage==0)
	for i in range(2):
		kit.slot=i
		hero.look_at(actors[i].body.position)
		for j in range(6):
			kit.update(0.3)
			if actors[i].hp>0:shoot()
	assert(not guards())
	think(0.1)
	assert(actors.size()==3)
	kit.slot=2
	kit.update(1)
	shoot()
	kit.reload_mag()
	kit.update(3)
	assert(kit.rounds[2]==6 and kit.stock[2]==23)
	interact()
	assert(stage==1)
	think(15)
	assert(actors.size()==2)
	save_game()
	reset()
	load_game()
	assert(stage==1 and not guards() and taken.size()==3 and kit.slot==2)
	hero.position=radio
	interact()
	interact()
	assert(stage==2 and kit.cash==380)
	hp=0
	_process(0.01)
	assert(mode=="dead")
	reset()
	assert(guards() and hp==100)
	# Traverse both legs on foot at simulation speed without teleporting.
	for i in range(680):
		step_foot(Vector3.FORWARD*0.1)
		think(0.01)
	for i in range(2):
		hero.look_at(actors[i].body.position)
		for shot in range(3):
			kit.update(0.3)
			shoot()
			think(0.3)
	assert(not guards())
	for i in range(190):
		step_foot(Vector3.FORWARD*0.1)
		think(0.01)
	interact()
	assert(stage==1)
	for i in range(870):
		step_foot(Vector3.BACK*0.1)
		think(0.01)
	for i in range(390):
		step_foot(Vector3.RIGHT*0.1)
		think(0.01)
	interact()
	assert(stage==2 and hp>0)
	print("Route complete, HP ",hp)
	mode="title"
	await get_tree().create_timer(1.0).timeout
	print("PASS harbor integration ",Time.get_ticks_msec()," ms")
	get_tree().quit()
