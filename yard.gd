extends Node3D

var art = preload("res://port.gd").new()
var actor = preload("res://runner.gd").new()
var cam = preload("res://orbit.gd").new()
var panel := Label.new()
var dot := Label.new()
var playing := false
var testing := "--course" in OS.get_cmdline_user_args()

func solid(x,z,w,h,l,color,base=0.0):
	var body := StaticBody3D.new()
	add_child(body)
	body.position = Vector3(x,base+h/2,z)
	var shape := BoxShape3D.new()
	shape.size = Vector3(w,h,l)
	var col := CollisionShape3D.new()
	col.shape = shape
	body.add_child(col)
	art.box(body,0,0,0,w,h,l,color)

func build():
	add_child(art)
	solid(0,0,44,1,56,"435369",-1)
	for signum in [-1,1]:
		solid(signum*22,0,1,3,56,"25374c")
		solid(0,signum*28,44,3,1,"25374c")
		solid(signum*8,-10,8,6,10,"366174")
		solid(signum*1.25,1,0.5,3,10,"c46239")
		for i in range(-4,6,2):
			art.box(self,signum*0.8,0.012,i,0.09,0.02,1,"ffdf86")
		for j in range(4):
			art.box(self,signum*(5+j*2),4,-4.96,1.5,1,0.1,"ffdf86")
		for z in [-21,12]:
			solid(signum*13,z,6,4,1,"2c8883")
	for i in 3:
		solid(-10+i*3,8,2,0.5+i*0.65,2,"bd603c")
	for z in range(-26,25,3):
		art.box(self,0,0.012,z,0.12,0.02,1,"ffdf86")
	var sun := DirectionalLight3D.new()
	add_child(sun)
	sun.rotation_degrees = Vector3(-46,-32,0)
	sun.shadow_enabled = true
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color("93bbc9")
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color("bbcbee")
	env.ambient_light_energy = 0.65
	var sky := WorldEnvironment.new()
	sky.environment = env
	add_child(sky)
	add_child(actor)
	actor.model = art.person(Vector3.ZERO,"ff9829")
	actor.model.reparent(actor,false)
	add_child(cam)
	cam.current = true
	reset_course()

func reset_course():
	actor.position = Vector3(0,0,16)
	actor.velocity = Vector3.ZERO
	actor.rotation = Vector3.ZERO
	cam.yaw = 0
	cam.pitch = -0.18
	cam.rotation = Vector3(-0.18,0,0)
	cam.position = actor.position + Vector3.UP*1.57 + cam.basis.z*3.9
	actor.reset_physics_interpolation()
	cam.reset_physics_interpolation()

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
	actions()
	build()
	var layer := CanvasLayer.new()
	add_child(layer)
	for label in [panel,dot]:
		layer.add_child(label)
		label.add_theme_color_override("font_shadow_color",Color.BLACK)
		label.add_theme_constant_override("shadow_offset_y",2)
	panel.position=Vector2(32,30)
	panel.add_theme_font_size_override("font_size",20)
	var style := StyleBoxFlat.new()
	style.bg_color=Color("101c2be8")
	style.border_width_left=5
	style.border_color=Color("ffad55")
	style.set_content_margin_all(18)
	panel.add_theme_stylebox_override("normal",style)
	dot.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	dot.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	dot.vertical_alignment=VERTICAL_ALIGNMENT_CENTER
	dot.text="+"
	set_play(false)

func set_play(value):
	playing=value
	Input.mouse_mode=Input.MOUSE_MODE_CAPTURED if value else Input.MOUSE_MODE_VISIBLE
	dot.hide()
	show_help()

func show_help():
	var info="Mouse %.2f   /   Y %s   /   %s"%[cam.sensitivity,"inverted" if cam.invert_y else "normal","right" if cam.side>0 else "left"]
	panel.text=info+"     ESC   Menu" if playing else "LAST DISTRICT    /    0.2   CONTROLLER LAB\n\nENTER   Start / resume      X   Exit\nWASD   Run      Ctrl   Walk      Shift   Sprint\nMouse   Look      Hold RMB   Aim      Q   Shoulder\n- / =   Sensitivity      I   Invert Y      R   Reset course\n\n"+info+"\n\nFollow the dashes through the orange lane."

func _notification(what):
	if what==NOTIFICATION_APPLICATION_FOCUS_OUT and playing:set_play(false)

func _input(event):
	if playing and event is InputEventMouseMotion:
		cam.look(event.screen_relative)
	elif event.is_action_pressed("ld_menu"):set_play(not playing)
	elif event.is_action_pressed("ld_start"):set_play(true)
	elif not playing and event.is_action_pressed("ld_exit"):get_tree().quit()
	elif event.is_action_pressed("ld_reset"):reset_course()
	else:
		if event.is_action_pressed("ld_swap"):cam.side *= -1
		elif event.is_action_pressed("ld_invert"):cam.invert_y=not cam.invert_y
		elif event.is_action_pressed("ld_more"):cam.sensitivity=minf(0.5,cam.sensitivity+0.02)
		elif event.is_action_pressed("ld_less"):cam.sensitivity=maxf(0.04,cam.sensitivity-0.02)
		else:return
		cam.save()
		show_help()

func _physics_process(dt):
	if not playing:return
	var aim=Input.is_action_pressed("ld_aim")
	actor.drive_input(dt,cam.yaw,aim)
	cam.follow(actor.position,aim,dt)
	if aim:actor.rotation.y=cam.rotation.y
	dot.visible=aim
	actor.model.visible=cam.distance>0.85
