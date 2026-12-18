extends Node3D
const CLIPS=["Idle","Walk","Jog_Fwd","Sprint","Pistol_Idle","Pistol_Aim_Neutral","Driving","Interact"]
const VIEWS=["Front","Profile","Back","Face","Hair","Jacket","Boots"]
var site:=preload("res://benchmark/berth.gd").new()
var performer:=preload("res://benchmark/performer.gd").new()
var camera:=Camera3D.new()
var caption:=Label.new()
var player:AnimationPlayer
var view:=0
var index:=0
var daylight:=false
var sun:DirectionalLight3D
var environment:Environment
var orbit:=0.0

func _ready():
	add_child(site)
	add_child(performer)
	var path:="res://benchmark/cast/mara.tscn"
	if not ResourceLoader.exists(path) or not performer.bind(load(path).instantiate()):
		push_error("Mara unavailable")
		get_tree().quit(11)
		return
	player=performer.find_children("*","AnimationPlayer",true,false)[0]
	performer.tree.active=false
	performer.position=Vector3(-2,0,12)
	performer.rotation.y=PI
	add_child(camera)
	camera.current=true
	camera.near=.025
	camera.fov=36
	sun=site.find_children("*","DirectionalLight3D",true,false)[0]
	environment=site.find_children("*","WorldEnvironment",true,false)[0].environment
	add_child(caption)
	caption.position=Vector2(24,24)
	caption.add_theme_constant_override("outline_size",6)
	play()

func play():
	player.play(CLIPS[index],.18)
	player.advance(0)
	update_caption()

func update_caption():
	caption.text="MARA    /    %s    /    %s    /    %s    /    %s"%[VIEWS[view],CLIPS[index],"Daylight" if daylight else "Harbor",RenderingServer.get_current_rendering_method()]

func _process(dt):
	if not player:return
	if not player.is_playing():player.play(CLIPS[index])
	orbit+=dt*(float(Input.is_key_pressed(KEY_D))-float(Input.is_key_pressed(KEY_A)))
	var height:float=[.87,.87,.87,1.53,1.5,1.18,.22][view]
	var radius:float=[3.25,3.25,3.25,.72,.86,1.35,1.15][view]
	var angle:float=[0.0,PI/2,PI,0.0,PI,0.0,.6][view]+orbit
	var focus:=performer.position+Vector3.UP*height
	if view in [3,4]:
		var s:=performer.skeleton
		focus=s.global_transform*s.get_bone_global_pose(s.find_bone("DEF-head")).origin+Vector3.UP*.10
	camera.position=focus+Vector3(sin(angle),0,cos(angle))*radius
	camera.look_at(focus)

func _input(e):
	if not e is InputEventKey or not e.pressed or e.echo:return
	match e.physical_keycode:
		KEY_ESCAPE:get_tree().quit()
		KEY_TAB:get_tree().change_scene_to_file("res://benchmark/Berth.tscn")
		KEY_H:caption.visible=not caption.visible
		KEY_V:
			view=(view+1)%VIEWS.size()
			orbit=0
		KEY_L:
			daylight=not daylight
			sun.rotation_degrees=Vector3(-47,28,0) if daylight else Vector3(-16,72,0)
			sun.light_color=Color.WHITE if daylight else Color("ffd3a0")
			environment.ambient_light_color=Color.WHITE if daylight else Color("b1c7e4")
			environment.fog_enabled=not daylight
		KEY_SPACE:player.speed_scale=1 if player.speed_scale==0 else 0
		_:
			if e.physical_keycode>=KEY_1 and e.physical_keycode<=KEY_8:
				index=e.physical_keycode-KEY_1
				play()
	update_caption()
