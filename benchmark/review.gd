extends Node3D
const Berth = preload("res://benchmark/berth.gd")
const FACE = preload("res://reborn/fa.ttf")
var audio:=preload("res://benchmark/harbor_audio.gd").new()
var route:=preload("res://benchmark/traverse.gd").new()
var moving:=OS.get_environment("LD_ROUTE")=="1"
var cast:=preload("res://benchmark/cast.gd").new()
var car:=preload("res://benchmark/estate.gd").new()
var driving:=false
var exiting:=false
var site := Berth.new()
var body := CharacterBody3D.new()
var eye := Camera3D.new()
var hud := Control.new()
var label := Label.new()
var fa := false
var review := false
var station := 0
var frame := 0
var samples: Array[int] = []
var last := 0
var output := ""
const VIEWS = [
	[Vector3(-3,1.72,24),Vector3(8,3,-4),"street"],
	[Vector3(6,1.75,7),Vector3(-18,3,-12),"waterfront"],
	[Vector3(5,1.68,1),Vector3(14,3,-1),"gate"],
	[Vector3(11,1.82,-1),Vector3(22,3.8,10),"warehouse"]
]

func _ready():
	add_child(site)
	add_child(audio)
	add_child(cast)
	add_child(car)
	car.position=Vector3(2,.02,17)
	add_child(body)
	var collider:=CollisionShape3D.new()
	var shape:=CapsuleShape3D.new()
	shape.height=1.84
	shape.radius=.36
	collider.shape=shape
	collider.position.y=.92
	body.add_child(collider)
	body.position=Vector3(-3,.08,24)
	body.add_child(eye)
	eye.position.y=1.68
	eye.current=true
	eye.fov=65
	var layer:=CanvasLayer.new()
	add_child(layer)
	layer.add_child(hud)
	hud.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var map:=Control.new()
	map.position=Vector2(1050,490)
	map.size=Vector2(204,204)
	map.clip_contents=true
	hud.add_child(map)
	map.draw.connect(radar.bind(map))
	hud.add_child(label)
	label.position=Vector2(36,38)
	label.size=Vector2(610,100)
	label.add_theme_font_override("font",FACE)
	label.add_theme_font_size_override("font_size",22)
	label.add_theme_constant_override("outline_size",6)
	output=OS.get_environment("LD_CAPTURE")
	review=not output.is_empty()
	if moving or not review:
		var models:=[]
		for id in ["mara","foreman","courier","watch"]:
			var path:="res://benchmark/cast/%s.tscn"%id
			if ResourceLoader.exists(path):models.append(path)
		if models.size()==1 and models[0].ends_with("/mara.tscn") or models.size()==4:
			if not cast.install(self,models.map(func(path):return load(path).instantiate())):
				push_error("Unsupported cast")
				get_tree().quit(9)
	if review:
		if DisplayServer.get_name()=="headless" or DirAccess.make_dir_recursive_absolute(output)!=OK:
			get_tree().quit(2)
			return
		DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
		RenderingServer.frame_post_draw.connect(record)
		if not moving:place()
	else:
		Input.mouse_mode=Input.MOUSE_MODE_CAPTURED

func place():
	var view=VIEWS[station]
	body.global_position=view[0]-Vector3.UP*1.68
	eye.look_at(view[1])
	fa=station==2
	if station==3:site.opened=true
	body.reset_physics_interpolation()
	eye.reset_physics_interpolation()

func record():
	if station>=VIEWS.size():return
	if station==3 and site.gate.position.y<7.84:return
	frame+=1
	var now:=Time.get_ticks_usec()
	if frame>180:samples.append(now-last)
	last=now
	if moving:
		if route.tick<route.END:return
	elif frame<420:return
	var name:String="moving" if moving else VIEWS[station][2]
	var image:=get_viewport().get_texture().get_image()
	if image==null or image.get_size()!=Vector2i(1920,1080) or image.save_png(output.path_join(name+".png"))!=OK:
		get_tree().quit(3)
		return
	var f:=FileAccess.open(output.path_join(name+".json"),FileAccess.WRITE)
	if not f:
		get_tree().quit(4)
		return
	f.store_string(JSON.stringify({"view":name,"cast_active":cast.active,"distance":route.path_length,"ticks":route.tick,"size":[image.get_width(),image.get_height()],"renderer":RenderingServer.get_current_rendering_method(),"gpu":RenderingServer.get_video_adapter_name(),"engine":Engine.get_version_info().string,"frame_us":samples,"estimated_video_bytes":RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_VIDEO_MEM_USED),"draw_calls":RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME)}))
	f.close()
	samples.clear()
	station+=1
	frame=0
	if moving or station==VIEWS.size():finish_run()
	else:place.call_deferred()

func finish_run():
	if exiting:return
	exiting=true
	set_physics_process(false)
	if RenderingServer.frame_post_draw.is_connected(record):
		RenderingServer.frame_post_draw.disconnect(record)
	audio.queue_free()
	var deadline:=Time.get_ticks_msec()+200
	while Time.get_ticks_msec()<deadline:
		await get_tree().process_frame
	get_tree().quit()

func at_door()->bool:
	var p:=car.to_local(body.position)
	return absf(p.x)<2.3 and absf(p.z)<1.1 and absf(p.y)<.6

func board():
	if driving:
		if absf(car.speed)>.15:return
		var query:=PhysicsShapeQueryParameters3D.new()
		query.shape=body.get_child(0).shape
		query.exclude=[body.get_rid()]
		for side in [-1,1]:
			var pos:=car.to_global(Vector3(side*1.65,.18,0))
			query.transform=Transform3D(Basis.IDENTITY,pos+Vector3.UP*.92)
			if not get_world_3d().direct_space_state.intersect_shape(query).is_empty():continue
			body.position=pos
			body.velocity=Vector3.ZERO
			body.collision_layer=1
			body.collision_mask=1
			body.reset_physics_interpolation()
			eye.make_current()
			driving=false
			return
	elif at_door():
		driving=true
		body.collision_layer=0
		body.collision_mask=0
		car.camera.make_current()

func _input(e):
	if e is InputEventKey and e.pressed and not e.echo and e.physical_keycode==KEY_F8 and not review:
		Input.mouse_mode=Input.MOUSE_MODE_VISIBLE
		get_tree().change_scene_to_file("res://benchmark/Mara.tscn")
		return
	if review or exiting:return
	if not driving and e is InputEventMouseMotion and Input.mouse_mode==Input.MOUSE_MODE_CAPTURED:
		var look:Node3D=cast.pivot if cast.active else eye
		look.rotation.y-=e.screen_relative.x*.0028
		look.rotation.x=clampf(look.rotation.x-e.screen_relative.y*.0028,-1.2,1.2)
	if e is InputEventMouseButton and e.button_index==MOUSE_BUTTON_RIGHT:cast.aiming=e.pressed
	if e is InputEventMouseButton and e.pressed:Input.mouse_mode=Input.MOUSE_MODE_CAPTURED
	if e is InputEventKey and e.pressed and not e.echo:
		match e.physical_keycode:
			KEY_ESCAPE:
				if Input.mouse_mode==Input.MOUSE_MODE_VISIBLE:finish_run()
				else:Input.mouse_mode=Input.MOUSE_MODE_VISIBLE
			KEY_Q:cast.shoulder*=-1
			KEY_G:cast.armed=not cast.armed
			KEY_L:fa=not fa
			KEY_F:
				if can_open():site.opened=true
			KEY_E:pending_board=true
			KEY_R:
				if not driving:body.position=Vector3(-3,.1,24)

var pending_board:=false

func can_open():
	return body.position.x<8.65 and (body.position+Vector3.UP*1.3).distance_to(site.switch_at)<2.1

func _physics_process(dt):
	if pending_board:
		pending_board=false
		board()
	var start:=body.position
	if review and moving and frame>=180:
		route.advance(self,dt)
		if route.failure!="":
			push_error(route.failure)
			get_tree().quit(5)
			return
	if not review:
		var yaw:=cast.pivot.rotation.y if cast.active else eye.rotation.y
		var dir:=Vector3.ZERO
		if Input.mouse_mode==Input.MOUSE_MODE_CAPTURED:
			dir=Vector3(float(Input.is_physical_key_pressed(KEY_D))-float(Input.is_physical_key_pressed(KEY_A)),0,float(Input.is_physical_key_pressed(KEY_S))-float(Input.is_physical_key_pressed(KEY_W))).normalized().rotated(Vector3.UP,yaw)
		if driving:
			dir=dir.rotated(Vector3.UP,-yaw)
			car.drive(dt,-dir.z,-dir.x,Input.is_physical_key_pressed(KEY_SPACE) or Input.mouse_mode!=Input.MOUSE_MODE_CAPTURED)
			body.position=car.position
		else:
			var walk:=Input.is_physical_key_pressed(KEY_CTRL) or (cast.active and cast.aiming)
			move_player(dir,dt,Input.is_physical_key_pressed(KEY_SHIFT),walk)
		audio.drive(car.position,car.speed,driving)
	cast.update(self,dt)
	var delta:=body.position-start
	audio.update(body.position,Vector2(delta.x,delta.z).length() if not driving and body.is_on_floor() else 0.0,site.opened and site.gate.position.y<7.84)
	var line:="Find the amber control beside customs" if not fa else "پنل زرد کنار درِ گمرک را پیدا کنید"
	if can_open():line="F   /   Raise shutter" if not fa else "با کلید \u2066F\u2069 در را باز کنید"
	if site.opened:line="Inspect the cable store" if not fa else "انبار کابل را بررسی کنید"
	if site.opened and body.position.x>14:line="Cable store reached" if not fa else "به انبار کابل رسیدید"
	if driving:
		line=("ترمز و خروج با E" if fa else "Space brake  /  E exit")+"   %d km/h"%roundi(absf(car.speed)*3.6)
	elif at_door():line="ورود به خودرو با E" if fa else "E   /   Drive"
	label.layout_direction=Control.LAYOUT_DIRECTION_RTL if fa else Control.LAYOUT_DIRECTION_LTR
	label.text=("BERTH  07     /     CUSTOMS" if not fa else "اسکلهٔ ۰۷     /     گمرک")+"\n"+line
	hud.get_child(0).queue_redraw()

func radar(map:Control):
	var c:=Vector2(102,102)
	var a:=Vector2(body.position.x,body.position.z)
	var origin:=c-a*2
	map.draw_rect(Rect2(c-Vector2(102,102),Vector2(204,204)),Color("081522ed"))
	map.draw_rect(Rect2(origin+Vector2(-31,-90),Vector2(81,180)),Color("617078"))
	map.draw_rect(Rect2(origin+Vector2(-13,-90),Vector2(26,180)),Color("344451"))
	for r in site.footprints:
		map.draw_rect(Rect2(origin+r.position*2,r.size*2),Color("c4bcb0"))
	var mark:=Vector2(17,0) if site.opened else Vector2(8.7,4)
	map.draw_circle(origin+mark*2,5,Color("ffb649"))
	map.draw_circle(origin+Vector2(car.position.x,car.position.z)*2,4,Color("53def2"))
	var f:=-car.global_basis.z if driving else -eye.global_basis.z
	map.draw_circle(c,5,Color.WHITE)
	map.draw_line(c,c+Vector2(f.x,f.z).normalized()*17,Color.WHITE,3)

func move_player(dir:Vector3,dt:float,fast:bool,walk:bool):
	var speed:=1.55 if walk else (6.0 if fast else 3.2)
	var current:=Vector3(body.velocity.x,0,body.velocity.z)
	var target:=dir.limit_length()*speed
	var rate:=26.0 if current.dot(target)<=0 else 16.0
	apply_motion(current.move_toward(target,rate*dt),dt)

# The recorded route supplies fixed velocities for repeatable gate timing.
func move_body(dir:Vector3,dt:float,fast:bool):
	apply_motion(dir*(6.0 if fast else 3.2),dt)

func apply_motion(v:Vector3,dt:float):
	body.velocity=Vector3(v.x,body.velocity.y-22*dt,v.z)
	# Step up onto the low quay curb only where the raised sweep is clear.
	var travel:Vector3=v*dt
	if body.is_on_floor() and v!=Vector3.ZERO and body.test_move(body.transform,travel):
		var raised:=body.transform.translated(Vector3.UP*.17)
		if not body.test_move(body.transform,Vector3.UP*.17) and not body.test_move(raised,travel):
			body.position.y+=.17
	body.move_and_slide()
	body.position.x=clampf(body.position.x,-15,24.4)
	body.position.z=clampf(body.position.z,-44,44)
	if body.position.x>9 and abs(body.position.z)>15:body.position.x=9
	if body.position.y< -1:body.position=Vector3(-3,.1,24)
