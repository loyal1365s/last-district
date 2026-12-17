extends Node3D
const Story=preload("res://reborn/story.gd")
var story=Story.new()
var world=preload("res://reborn/quay.gd").new()
var audio=preload("res://reborn/mixer.gd").new()
var actor=preload("res://runner.gd").new()
var cam=preload("res://orbit.gd").new()
var car=preload("res://reborn/car.gd").new()
var ui=preload("res://reborn/interface.gd").new()
var driving=false
var timer=0.0
var message=""
var cooldown=0.0
var reload_time=0.0
var flash=0.0
var draw_time=0.0
var incoming=2.0
var jump_timer=0.0
var was_air=false
var elapsed=0.0
var steps=0.0
var enemies=[]
var guns=[]
var beacon=Label3D.new()
var anim
var muzzle=OmniLight3D.new()
var look_at_spawn=true
func actions():
	var keys = {"forward":KEY_W,"back":KEY_S,"left":KEY_A,"right":KEY_D,
		"fast":KEY_SHIFT,"walk":KEY_CTRL,"swap":KEY_Q,"invert":KEY_I,
		"more":KEY_EQUAL,"less":KEY_MINUS,"menu":KEY_ESCAPE,"start":KEY_ENTER,
		"reset":KEY_R,"exit":KEY_X,"aim":0}
	for id in keys:
		var action = "ld_"+id
		if InputMap.has_action(action):continue
		InputMap.add_action(action)
		var e
		if id=="aim":
			e=InputEventMouseButton.new()
			e.button_index=MOUSE_BUTTON_RIGHT
		else:
			e=InputEventKey.new()
			e.physical_keycode=keys[id]
		InputMap.action_add_event(action,e)

func _ready():
	get_tree().auto_accept_quit=false
	if OS.get_cmdline_user_args().has("--test-night"):story.path="user://night-probe.json"
	actions()
	for n in [world,audio,actor,car,cam]:add_child(n)
	actor.collision_mask=5
	actor.model=world.person("Rogue_Hooded",Vector3.ZERO)
	actor.model.reparent(actor,false)
	actor.model.rotation.y=PI
	anim=actor.model.get_node("AnimationPlayer")
	var hand=actor.model.get_node("Rig/Skeleton3D/handslot_r")
	for child in hand.get_children():child.hide()
	hand.show()
	for i in 2:
		var length=.25+.29*i
		var gun=world.extrude(hand,[Vector2(-.04,-.1),Vector2(.025,-.1),Vector2(.045,.015),Vector2(length,.025),Vector2(length,.082),Vector2(.07,.1),Vector2(.06,.12),Vector2(.035,.12),Vector2(.03,.1),Vector2(-.06,.1),Vector2(-.06,.02)],.055,"213440" if i else "546374")
		gun.rotation.y=-PI/2
		if i:world.extrude(gun,[Vector2(.13,.04),Vector2(.17,-.16),Vector2(.23,-.15),Vector2(.2,.04)],.045,"354250")
		guns.append(gun)
	actor.add_child(muzzle)
	muzzle.position=Vector3(.32,1.3,-1)
	muzzle.light_color=Color.ORANGE
	muzzle.omni_range=4
	muzzle.hide()
	for i in 3:
		var d=StaticBody3D.new()
		add_child(d)
		d.collision_layer=8
		d.position=world.sites[2]+Vector3(i*5-6,2.1,-5-i%2*4)
		var shape=CollisionShape3D.new()
		shape.shape=SphereShape3D.new()
		shape.shape.radius=.87
		d.add_child(shape)
		world.extrude(d,[Vector2(-1,0),Vector2(-.93,.18),Vector2(-.42,.12),Vector2(-.24,.32),Vector2(.24,.32),Vector2(.42,.12),Vector2(.93,.18),Vector2(1,0),Vector2(.3,-.13),Vector2(.15,-.32),Vector2(-.15,-.32),Vector2(-.3,-.13)],.7,"202737")
		world.get_node("Details").box(d,0,0,.37,.48,.18,.1,"ff573b")
		enemies.append(d)
	add_child(beacon)
	beacon.text="◆"
	beacon.billboard=BaseMaterial3D.BILLBOARD_ENABLED
	beacon.modulate=Color.GOLD
	beacon.no_depth_test=true
	beacon.fixed_size=true
	beacon.pixel_size=.0007
	actor.position=Vector3(-19,0,77)
	car.position=Vector3(-9,0,68)
	add_child(ui)
func begin(data):
	story=Story.new()
	if OS.get_cmdline_user_args().has("--test-night"):story.path="user://night-probe.json"
	driving=false
	actor.position=Vector3(-12,.2,76)
	car.position=Vector3(-9,.02,68)
	car.rotation.y=0
	if data:
		story.restore(data)
		var p=data.pose
		actor.position=Vector3(p[0],.2,p[1])
		car.position=Vector3(p[2],.02,p[3])
		car.rotation.y=p[4]
		driving=data.driving
	actor.velocity=Vector3.ZERO
	actor.rotation.y=0
	car.speed=0
	cam.yaw=0
	cam.pitch=-.18
	cam.rotation=Vector3(-.18,0,0)
	cam.blend=0
	cooldown=0
	flash=0
	incoming=2
	equip(story.gun)
	actor.visible=not driving
	for i in 3:
		enemies[i].visible=story.drones[i]>0 and story.stage<3
		enemies[i].collision_layer=8 if enemies[i].visible else 0
	actor.reset_physics_interpolation()
	car.reset_physics_interpolation()
	look_at_spawn=true
	note("d"+str(story.stage))
	ui.show_page("play")
	if not data:save()
func save():
	return story.write(actor.position,car.position,car.rotation.y,driving)
func note(key):
	message=key
	timer=7
func target():
	if story.stage==1 and not driving:return car.position
	if story.stage==2:
		for d in enemies:
			if d.visible:return d.position
	return world.sites[mini(story.stage,4)]
func advance():
	story.stage+=1
	note("d"+str(story.stage))
	audio.fx("click")
	save()
func equip(slot):
	story.gun=slot
	reload_time=0
	draw_time=.32
	for gun in guns:gun.hide()
func interact():
	if not driving and story.stage in [0,3,4] and actor.position.distance_to(target())<4:advance()
func vehicle():
	if driving:
		var point=car.exit_point()
		if point==null:
			note("blocked")
			return
		driving=false
		actor.position=point
		actor.reset_physics_interpolation()
		car.speed=0
		actor.show()
	elif actor.position.distance_to(car.position)<4:
		driving=true
		actor.hide()
		actor.velocity=Vector3.ZERO
		actor.position=car.position
		cam.yaw=car.rotation.y
func reload():
	var k=story.gun
	if k and story.mag[k]<[0,12,30][k] and story.reserve[k] and reload_time<=0:
		reload_time=1.35
		audio.fx("load")
func ray(a,b):
	return get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(a,b,13))
func spark(p,color):
	var l=OmniLight3D.new()
	add_child(l)
	l.position=p
	l.light_color=color
	l.light_energy=6
	l.omni_range=2.5
	create_tween().tween_property(l,"light_energy",0,.22).finished.connect(l.queue_free)
func exposed_to(drone):
	var chest=actor.global_position+Vector3.UP*1.35
	if drone.global_position.distance_to(chest)>=23:return false
	# Ignore the drone layer and the occupied vehicle, but respect parked cover.
	var query=PhysicsRayQueryParameters3D.create(drone.global_position,chest,1 if driving else 5)
	return get_world_3d().direct_space_state.intersect_ray(query).is_empty()

func shoot():
	var k=story.gun
	if not k or driving or cooldown>0 or draw_time>0 or reload_time>0:return
	if story.mag[k]<=0:
		reload()
		return
	story.mag[k]-=1
	cooldown=.27 if k==1 else .095
	flash=.075
	audio.fx("pistol" if k==1 else "auto")
	var end=cam.position-cam.basis.z*90
	var sight=ray(cam.position,end)
	var start=actor.position+Vector3.UP*1.35
	var hit=ray(start,start.direction_to(sight.get("position",end))*91+start)
	cam.pitch=minf(cam.pitch+.015,1.25)
	if hit:
		spark(hit.position,Color.ORANGE)
		var idx=enemies.find(hit.collider)
		if idx>=0 and story.stage==2:
			story.drones[idx]=max(0,story.drones[idx]-(45 if k==1 else 24))
			audio.fx("hit")
			if story.drones[idx]==0:
				enemies[idx].hide()
				enemies[idx].collision_layer=0
				if story.drones.max()==0:advance()
func _notification(what):
	if what==NOTIFICATION_WM_CLOSE_REQUEST:shutdown()
	if what==NOTIFICATION_APPLICATION_FOCUS_OUT and is_instance_valid(ui) and ui.page=="play":ui.show_page("pause")
func _input(e):
	if e is InputEventKey and e.pressed and not e.echo:
		if e.keycode==KEY_ESCAPE:
			ui.cancel()
			return
		if e.keycode==KEY_M and ui.page in ["play","map"]:
			ui.show_page("map" if ui.page=="play" else "play")
			return
		if ui.page=="map":
			ui.zoom=clampf(ui.zoom+(.25 if e.keycode==KEY_EQUAL else -.25),.75,2)
			ui.map.queue_redraw()
		if ui.page!="play":return
		match e.physical_keycode:
			KEY_1,KEY_2,KEY_3:equip(e.physical_keycode-KEY_1)
			KEY_E:vehicle()
			KEY_F:interact()
			KEY_R:reload()
			KEY_Q:
				cam.side*=-1
				cam.save()
			KEY_SPACE:
				if not driving and actor.is_on_floor():actor.velocity.y=8
			KEY_F5:note("saved" if save() else "error")
	if ui.page=="play" and e is InputEventMouseMotion:cam.look(e.screen_relative)
func pose(aim):
	var id="Idle"
	var speed=Vector2(actor.velocity.x,actor.velocity.z).length()
	var prefix="1H_" if story.gun==1 else "2H_"
	if speed>.3:id="Running_A" if speed>3 else "Walking_A"
	if aim and story.gun:id=prefix+"Ranged_Aiming"
	if flash>0:id=prefix+"Ranged_Shoot"
	if reload_time>0:id=prefix+"Ranged_Reload"
	if draw_time>0:id="Interact"
	if not actor.is_on_floor():
		was_air=true
		id="Jump_Start" if actor.velocity.y>4 else "Jump_Idle"
	elif was_air:
		was_air=false
		jump_timer=.18
		audio.fx("step")
	if jump_timer>0:id="Jump_Land"
	if anim.current_animation!=id:anim.play(id,.12)
	anim.speed_scale=clampf(speed/5,.8,1.6) if id=="Running_A" else 1
	for i in 2:guns[i].visible=story.gun==i+1 and draw_time<.16
func _physics_process(dt):
	elapsed+=dt
	audio.mix(dt,ui.page=="title",driving and ui.page=="play",car.speed)
	if ui.page=="title":
		beacon.hide()
		cam.position=Vector3(5+sin(elapsed*.13)*5,4,83)
		cam.look_at(Vector3(-16,1,65))
		return
	if ui.page!="play":return
	world.animate(elapsed)
	timer-=dt
	jump_timer-=dt
	steps-=dt
	draw_time-=dt
	cooldown-=dt
	flash-=dt
	var k=story.gun
	if reload_time>0:
		reload_time-=dt
		if reload_time<=0:
			var n=min([0,12,30][k]-story.mag[k],story.reserve[k])
			story.mag[k]+=n
			story.reserve[k]-=n
	var aim=not driving and Input.is_action_pressed("ld_aim")
	var trigger=Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT) and k!=0 and not driving
	if driving:
		var stop=Input.is_key_pressed(KEY_SPACE)
		if stop and abs(car.speed)>10 and steps<=0:
			audio.fx("brake")
			steps=.55
		actor.collision_layer=0
		car.drive(dt,Input.get_axis("ld_back","ld_forward"),Input.get_axis("ld_right","ld_left"),stop)
		actor.position=car.position
		if abs(car.speed)>1:cam.yaw=lerp_angle(cam.yaw,car.rotation.y,dt*2)
		if story.stage==1 and actor.position.distance_to(target())<9:advance()
	else:
		actor.collision_layer=2
		actor.drive_input(dt,cam.yaw,aim or trigger)
		if actor.is_on_floor() and actor.velocity.length()>1 and steps<=0:
			audio.fx("step",-19)
			steps=.35 if actor.velocity.length()<6 else .23
		pose(aim)
	cam.follow(actor.position,aim,dt,driving)
	if look_at_spawn:
		cam.reset_physics_interpolation()
		look_at_spawn=false
	if aim or trigger:actor.rotation.y=cam.rotation.y
	if trigger:shoot()
	muzzle.visible=flash>0
	actor.model.visible=cam.distance>.85
	if story.stage==2:
		incoming-=dt
		for i in 3:
			var drone=enemies[i]
			if not drone.visible:continue
			drone.position.y=2.6+sin(elapsed*2+i)*.45
			if incoming<=0 and exposed_to(drone):
				incoming=2.5
				story.hp-=6
				audio.fx("hit")
				spark(actor.position+Vector3.UP,Color.RED)
				if story.hp<=0:
					ui.show_page("retry")
					return
	beacon.visible=story.stage<5
	beacon.position=target()+Vector3.UP*2.7
	var dist=actor.position.distance_to(target())
	var tip=""
	if driving:tip=ui.t("out")
	elif story.stage in [0,3,4] and dist<4:tip=ui.t("use")
	elif actor.position.distance_to(car.position)<4:tip=ui.t("enter")
	ui.cross.visible=not driving and k>0
	var status=ui.t("gun"+str(k))
	if k:status+="   "+ui.num(int(story.mag[k]))+" / "+ui.num(int(story.reserve[k]))
	if reload_time>0:status=ui.t("reload")
	if driving:status=ui.num(roundi(abs(car.speed)*3.6))+" "+ui.t("km")
	ui.hud.text=ui.t("mission")+"   •   "+ui.t("hp")+" "+ui.num(story.hp)+"    /    "+status+"\n"+ui.t("o"+str(story.stage))
	if story.stage<5:ui.hud.text+="   "+ui.num(roundi(dist))+" "+ui.t("m")
	if story.stage<5:
		var delta=target()-actor.position
		var angle=wrapf(atan2(delta.x,-delta.z)+cam.rotation.y,-PI,PI)
		ui.hud.text+="   "+["↑","↗","→","↘","↓","↙","←","↖"][posmod(roundi(angle*4/PI),8)]
	ui.prompt.text=tip+"\n"+(ui.t(message) if timer>0 else "")

func shutdown():
	set_physics_process(false)
	for p in audio.get_children():
		p.stop()
		p.stream=null
	await get_tree().create_timer(.35).timeout
	get_tree().quit()
