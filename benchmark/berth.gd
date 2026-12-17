extends Node3D
# One metre per unit. Road runs north. West edge is the quay.
const FINISH = preload("res://benchmark/surface.gdshader")
const STEEL = "334651"
const CEMENT = "92918b"
const RUST = "9c4631"
const GOLD = "edb655"
var materials := {}
var footprints: Array[Rect2] = []
var gate := AnimatableBody3D.new()
var opened := false
var switch_at := Vector3(8.7,1.3,4)
var lamp: OmniLight3D
var clock := 0.0

func finish(color: String, kind: int) -> Material:
	var key := color+str(kind)
	if materials.has(key): return materials[key]
	var mat: Material
	if kind==1 and ResourceLoader.exists("res://benchmark/diff.jpg"):
		var road:=ShaderMaterial.new()
		road.shader=preload("res://benchmark/road.gdshader")
		for pair in [["diffuse_map","diff"],["normal_map","nor_gl"],["arm_map","arm"]]:
			var tex:=load("res://benchmark/%s.jpg"%pair[1]) as Texture2D
			if not tex or tex.get_size()!=Vector2(2048,2048):
				push_error("Invalid asphalt map: "+str(pair[1]))
				return null
			road.set_shader_parameter(pair[0],tex)
		print("BERTH_PBR_2048")
		mat=road
	elif kind == 5 or kind == 6:
		var simple := StandardMaterial3D.new()
		simple.albedo_color=Color(color)
		if kind==5:
			simple.emission_enabled=true
			simple.emission=Color(color)
			simple.emission_energy_multiplier=3
		else:
			simple.metallic=.67
			simple.roughness=.12
		mat=simple
	else:
		var s := ShaderMaterial.new()
		s.shader=FINISH
		s.set_shader_parameter("pigment",Color(color))
		s.set_shader_parameter("surface",kind)
		s.set_shader_parameter("metal",.66 if kind in [2,3] else .0)
		s.set_shader_parameter("gloss",.42 if kind==2 else .0)
		mat=s
	materials[key]=mat
	return mat

func collision(parent: PhysicsBody3D,size: Vector3):
	var c:=CollisionShape3D.new()
	var shape:=BoxShape3D.new()
	shape.size=size
	c.shape=shape
	parent.add_child(c)

func panel(p:Vector3,size:Vector3,color:String,kind:=0,solid:=false,parent:Node3D=self):
	var n:=MeshInstance3D.new()
	var mesh:=BoxMesh.new()
	mesh.size=size
	n.mesh=mesh
	n.material_override=finish(color,kind)
	parent.add_child(n)
	n.position=p
	if solid:
		var body:=StaticBody3D.new()
		parent.add_child(body)
		body.position=p
		collision(body,size)
		if p.y>.25 and p.y-size.y*.5<1.8:
			var extent:=Vector2(size.x,size.z)
			footprints.append(Rect2(Vector2(p.x,p.z)-extent*.5,extent))
	return n

func pipe(a:Vector3,b:Vector3,r:float,color:String,solid:=false):
	var n:=MeshInstance3D.new()
	var cyl:=CylinderMesh.new()
	cyl.top_radius=r
	cyl.bottom_radius=r
	cyl.height=a.distance_to(b)
	cyl.radial_segments=16
	n.mesh=cyl
	n.material_override=finish(color,2)
	add_child(n)
	n.position=(a+b)*.5
	n.quaternion=Quaternion(Vector3.UP,a.direction_to(b))
	if solid:
		var body:=StaticBody3D.new()
		add_child(body)
		body.transform=n.transform
		collision(body,Vector3(r*2,cyl.height,r*2))

func light(p:Vector3,color:String,power:float,radius:float)->OmniLight3D:
	var l:=OmniLight3D.new()
	add_child(l)
	l.position=p
	l.light_color=Color(color)
	l.light_energy=power
	l.omni_range=radius
	return l

func lettering(p:Vector3,caption:String,scale_px:float):
	var signboard:=Label3D.new()
	add_child(signboard)
	signboard.text=caption
	signboard.rotation.y=-PI/2
	signboard.position=p
	signboard.font_size=64
	signboard.pixel_size=scale_px
	signboard.modulate=Color("fce5b5")
	signboard.outline_size=2

func warehouse():
	# Two independently collidable wing walls flank the six metre opening.
	for s in [-1,1]:
		panel(Vector3(9,4,s*9),Vector3(.32,8,12),STEEL,2,true)
		panel(Vector3(17,4,s*15),Vector3(16,8,.35),CEMENT,0,true)
		panel(Vector3(8.75,1,s*9),Vector3(.25,2,12),CEMENT,0,true)
		for j in 3:
			var z:float=s*(5+j*4)
			panel(Vector3(8.8,5.55,z),Vector3(.15,2.1,3.55),"243744",6)
			for k in range(-2,3):
				panel(Vector3(8.67,5.55,z+k*.84),Vector3(.1,2.32,.06),STEEL,2)
			panel(Vector3(8.65,5.55,z),Vector3(.1,.07,3.6),STEEL,2)
			panel(Vector3(8.59,4.4,z),Vector3(.5,.12,3.85),RUST,2)
		for i in 23:
			panel(Vector3(8.8,3.2,s*(3.25+.51*i)),Vector3(.14,2.3,.045),STEEL,2)
		pipe(Vector3(8.3,.1,s*14),Vector3(8.3,8,s*14),.12,RUST,true)
		for x in [11,23]:
			pipe(Vector3(x,.1,s*5),Vector3(x,1,s*5),.14,GOLD,true)
			pipe(Vector3(x,.65,s*5),Vector3(x,.8,s*5),.15,STEEL)
	panel(Vector3(25,4,0),Vector3(.35,8,30),CEMENT,0,true)
	panel(Vector3(17,8,0),Vector3(17,.28,31),STEEL,2,true)
	panel(Vector3(9,6.6,0),Vector3(.35,3,6),RUST,2,true)
	panel(Vector3(8,5.22,0),Vector3(2.6,.18,7),STEEL,2,true)
	lettering(Vector3(8.79,6.7,0),"CUSTOMS    /    07",.009)
	for z in range(-12,13,4):
		for h in [6.8,7.7]:
			panel(Vector3(17,h,z),Vector3(16,.13,.16),RUST,2)
		for i in 8:
			pipe(Vector3(9+i*2,6.8 if i%2 else 7.7,z),Vector3(11+i*2,7.7 if i%2 else 6.8,z),.055,STEEL)
		panel(Vector3(17,6.6,z),Vector3(4,.07,.17),"c4ebff",5)
		if z%8==0:light(Vector3(17,5.9,z),"b3dcff",2.4,10)
	for x in [12,22]:
		panel(Vector3(x,.137,0),Vector3(.12,.008,26),GOLD,4)
	for z in [-11,-8,8,11]:
		for i in 4:
			var x:=13+i*2.35
			pipe(Vector3(x,.95,z-1.3),Vector3(x,.95,z+1.3),.82,"768389",true)
			for offset in [-1,1]:
				pipe(Vector3(x,.95,z+offset),Vector3(x,.95,z+offset+.08),.86,RUST)
	add_child(gate)
	gate.position=Vector3(9,2.66,0)
	collision(gate,Vector3(.19,5.1,6))
	for i in 30:
		panel(Vector3(0,(i-14.5)*.17,0),Vector3(.18,.16,6),"556574",2,false,gate)
	panel(switch_at,Vector3(.34,.62,.48),GOLD,2)
	lamp=light(switch_at+Vector3.LEFT*.35,"ff5522",2,2)

func _physics_process(dt):
	clock+=dt
	gate.position.y=move_toward(gate.position.y,7.85 if opened else 2.66,dt*1.7)
	lamp.light_color=Color("48efbe" if opened else "ff5522")

func _ready():
	var env:=Environment.new()
	var we:=WorldEnvironment.new()
	we.environment=env
	add_child(we)
	env.background_mode=Environment.BG_SKY
	env.sky=Sky.new()
	var sky:=ProceduralSkyMaterial.new()
	sky.sky_top_color=Color("334f76")
	sky.sky_horizon_color=Color("efae83")
	env.sky.sky_material=sky
	env.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color=Color("b1c7e4")
	env.ambient_light_energy=.39
	env.tonemap_mode=Environment.TONE_MAPPER_FILMIC
	env.fog_enabled=true
	env.fog_density=.009
	env.fog_light_color=Color("c39785")
	var sun:=DirectionalLight3D.new()
	add_child(sun)
	sun.rotation_degrees=Vector3(-16,72,0)
	sun.light_color=Color("ffd3a0")
	sun.shadow_enabled=true
	sun.directional_shadow_max_distance=95
	panel(Vector3(0,-.25,0),Vector3(13,.5,90),"383b42",1,true)
	panel(Vector3(17,-.125,0),Vector3(16,.5,30),"898784",0,true)
	for s in [-1,1]:
		var width:=9.0 if s<0 else 2.5
		panel(Vector3(s*(6.5+width*.5),-.13,0),Vector3(width,.5,90),CEMENT,0,true)
		for z in range(-44,45,2):
			panel(Vector3(s*6.48,.06,z),Vector3(.24,.14,1.97),"b5aba1")
		panel(Vector3(s*5.8,.009,0),Vector3(.11,.012,89),"e5dfc5",4)
	for z in range(-42,45,6):
		panel(Vector3(0,.01,z),Vector3(.13,.01,2.7),GOLD,4)
	panel(Vector3(-90,-1.7,0),Vector3(149,.2,440),"16485a",3)
	for z in range(-40,44,10):
		pipe(Vector3(-14.8,0,z),Vector3(-14.8,.95,z),.19,STEEL,true)
		pipe(Vector3(-14.8,.78,z-.52),Vector3(-14.8,.78,z+.52),.12,RUST)
		for j in 2:
			pipe(Vector3(-15.45,.52+j*.45,z),Vector3(-15.45,.52+j*.45,z+10),.035,STEEL,true)
	for z in [-36,-18,0,18,36]:
		pipe(Vector3(-7.3,0,z),Vector3(-7.3,7,z),.11,STEEL,true)
		pipe(Vector3(-7.3,6.2,z),Vector3(-5.3,7.4,z),.075,STEEL)
		panel(Vector3(-5.1,7.39,z),Vector3(1,.12,.42),"ffce89",5)
		light(Vector3(-5.1,7.1,z),"ffbe85",3,10)
	for z in [-30,30]:
		panel(Vector3(16,5,z),Vector3(13,10,23),"605955",0,true)
		for floor_index in 3:
			for i in 9:
				var p:=Vector3(9.43,2+3*floor_index,z+i*2.45-10)
				panel(p,Vector3(.18,1.78,2.24),"263e51",6)
				panel(p+Vector3(-.2,-1,0),Vector3(.6,.15,2.45),STEEL,2)
				panel(p+Vector3(-.12,0,0),Vector3(.12,1.8,.06),STEEL,2)
	for z in [-32,14]:
		var base:=Vector3(-37,0,z)
		for s in [-1,1]:
			for t in [-1,1]:
				pipe(base+Vector3(5*s,-2,4*t),base+Vector3(2*s,16,2*t),.55,RUST)
			pipe(base+Vector3(0,16,s),base+Vector3(14,24,s),.28,RUST)
			pipe(base+Vector3(0,16,s),base+Vector3(-10,26,s),.28,RUST)
			pipe(base+Vector3(-10,26,s),base+Vector3(14,24,s),.06,STEEL)
			pipe(base+Vector3(13,23,s),base+Vector3(13,4,s),.043,STEEL)
		panel(base+Vector3(0,16,0),Vector3(6,1,6),RUST,2)
		panel(base+Vector3(13,4,0),Vector3(.5,.4,3),GOLD,2)
	warehouse()
