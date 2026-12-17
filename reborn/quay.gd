extends Node3D
var plots=[]
var people=[]
var sun=DirectionalLight3D.new()
var buoys=[]
var lights=[]
var traffic=[]
const sites=[Vector3(-19,0,66),Vector3(32,0,-72),Vector3(41,0,-77),Vector3(41,0,-77),Vector3(-60,0,38)]
func prop(id,p,size=1.0):
	var n=load("res://reborn/"+id+".glb").instantiate()
	add_child(n)
	n.position=p
	n.scale*=size
	return n
func person(id,p):
	var n=prop(id,p,1.12)
	for a in n.find_children("*","BoneAttachment3D",true,false):a.hide()
	for key in ["Idle","Running_A","Walking_A"]:
		if n.get_node("AnimationPlayer").has_animation(key):n.get_node("AnimationPlayer").get_animation(key).loop_mode=Animation.LOOP_LINEAR
	n.get_node("AnimationPlayer").play("Idle")
	return n
func block(p,size):
	var b=StaticBody3D.new()
	add_child(b)
	b.position=p
	var c=CollisionShape3D.new()
	c.shape=BoxShape3D.new()
	c.shape.size=size
	b.add_child(c)
func strip(p,size,color):
	return $Details.box(self,p.x,p.y,p.z,size.x,size.y,size.z,color)
# Extrude an arbitrary cross-section, shared by gabled sheds and equipment.
static func extrude(parent,points,depth,col):
	var st=SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var poly=PackedVector2Array(points)
	var tri=Geometry2D.triangulate_polygon(poly)
	for z in [-depth/2.0,depth/2.0]:
		for i in tri:
			st.add_vertex(Vector3(poly[i].x,poly[i].y,z))
	for i in poly.size():
		var a=poly[i-1]
		var b=poly[i]
		for k in [0,1,3,0,3,2]:
			var v=a if k%2==0 else b
			st.add_vertex(Vector3(v.x,v.y,depth*(0.5 if k>1 else -0.5)))
	st.generate_normals()
	var n=MeshInstance3D.new()
	n.mesh=st.commit()
	var m=StandardMaterial3D.new()
	m.cull_mode=BaseMaterial3D.CULL_DISABLED
	m.albedo_color=Color(col)
	m.metallic=0.25
	n.material_override=m
	parent.add_child(n)
	return n
func shed(p,index):
	var wall=extrude(self,[Vector2(-12,0),Vector2(12,0),Vector2(12,7),Vector2(0,10),Vector2(-12,7)],20,["a55039","296068","52475c"][index%3])
	wall.position=p
	for side in [-1,1]:
		var roof=strip(p+Vector3(side*6,8.6,0),Vector3(13,.25,21),"223242")
		roof.rotation.z=-side*.245
		for i in range(-11,12,2):
			strip(p+Vector3(i,3.5,side*10),Vector3(.15,7,.25),"243743")
			strip(p+Vector3(i,6,side*10.15),Vector3(1.7,1,.1),"ffdf86" if (index+i)%3 else "16374a")
		strip(p+Vector3(0,2.4,side*10.2),Vector3(7,4.8,.15),"1b3042")
		for i in 12:strip(p+Vector3(0,i*.38,side*10.3),Vector3(7,.05,.1),"526477")
		var signpost=Label3D.new()
		add_child(signpost)
		signpost.position=p+Vector3(0,8,side*10.2)
		signpost.rotation.y=PI if side<0 else 0
		signpost.text="PM   /   0"+str(index+1)
		signpost.pixel_size=.044
func _ready():
	var art=preload("res://port.gd").new()
	art.name="Details"
	add_child(art)
	add_child(sun)
	sun.rotation_degrees=Vector3(-26,-42,0)
	sun.light_color=Color("ffcea0")
	sun.shadow_enabled=true
	sun.directional_shadow_max_distance=78
	var sky=WorldEnvironment.new()
	var env=Environment.new()
	sky.environment=env
	add_child(sky)
	env.background_mode=Environment.BG_SKY
	env.sky=Sky.new()
	var mat=ProceduralSkyMaterial.new()
	mat.sky_top_color=Color("27537c")
	mat.sky_horizon_color=Color("ffa374")
	env.sky.sky_material=mat
	env.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color=Color("b1cbea")
	env.ambient_light_energy=.54
	env.fog_enabled=true
	env.fog_density=.004
	env.fog_light_color=Color("f4b39d")
	strip(Vector3(0,-.55,0),Vector3(144,1,188),"344456")
	block(Vector3(0,-.55,0),Vector3(144,1,188))
	var water=MeshInstance3D.new()
	water.mesh=PlaneMesh.new()
	water.mesh.size=Vector2(900,900)
	water.position.y=-1.3
	var shader=Shader.new()
	shader.code="""shader_type spatial;
	void fragment(){float w=sin(UV.y*9600.+TIME*2.+3.*sin(UV.x*320.))+sin(UV.x*880.+TIME+sin(UV.y*1700.)); ALBEDO=mix(vec3(.015,.13,.17),vec3(.39,.55,.57),smoothstep(1.65,2.,w)); ROUGHNESS=.23; METALLIC=.37;}"""
	water.material_override=ShaderMaterial.new()
	water.material_override.shader=shader
	add_child(water)
	for s in [-1,1]:
		block(Vector3(72*s,2,0),Vector3(1,6,190))
		block(Vector3(0,2,94*s),Vector3(146,6,1))
		for z in range(-90,94,5):
			for x in [5,51]:
				strip(Vector3(s*x,-.04,z),Vector3(.14,.02,2.6),"eabc73")
			if z%15==0:
				prop("fence-1x4",Vector3(70*s,0,z),3)
				prop("tree-large",Vector3(46*s,0,z),4)
			if z%30==0:
				strip(Vector3(s*9,3,z),Vector3(.14,6,.14),"152a35")
				strip(Vector3(s*8,6,z),Vector3(2.2,.13,.34),"ffdf86")
				var light=OmniLight3D.new()
				add_child(light)
				light.position=Vector3(s*8,5.7,z)
				light.light_color=Color("ffb16b")
				light.omni_range=10
				light.distance_fade_enabled=true
				light.distance_fade_begin=30
		for i in 5:
			var p=Vector3(s*26,0,i*34-56)
			plots.append(Rect2(p.x-12,p.z-10,24,20))
			block(p+Vector3.UP*4,Vector3(24,8,20.8))
			strip(p+Vector3.DOWN*.06,Vector3(28,.18,24),"82858a")
			if i%2==0:shed(p,i+(1 if s==1 else 0))
			else:
				for dx in [-6,6]:
					for dz in [-5,5]:prop("building-type-"+["a","b","c","h","m","p"][posmod(i+dx+dz+s,6)],p+Vector3(dx,0,dz),8)
		for i in 12:
			prop("building-type-"+["a","b","c","m"][i%4],Vector3(i*19-110,-2,118*s),14+i%3*3)
		for i in 5:
			var z= -80+i*35
			prop("van" if i%2 else "truck",Vector3(63*s,0,z),1.25)
			block(Vector3(63*s,1,z),Vector3(2.5,2,5))
			for j in 5:strip(Vector3(63*s,-.035,z-6+j*3),Vector3(7,.02,.1),"eeeece")
	for i in 5:
		var p=Vector3(-82,-.5,i*36-70)
		strip(p,Vector3(21,.65,6),"945c40")
		for j in 14:strip(p+Vector3(j*1.45-10,.35,0),Vector3(1.4,.09,6),"b77c55")
		for j in 2:
			var q=Vector3(-65,0,p.z+5*j)
			var cargo=extrude(self,[Vector2(-1,0),Vector2(1,0),Vector2(1.2,.2),Vector2(1.2,2.6),Vector2(-1.2,2.6),Vector2(-1.2,.2)],4,"ae5137" if j else "176571")
			cargo.position=q
			block(q+Vector3.UP*1.3,Vector3(2.4,2.6,4))
			for k in 10:strip(q+Vector3(1.2,1.3,k*.4-1.9),Vector3(.1,2.5,.1),"263e48")
	for i in 2:
		var npc=person("Rogue" if i else "Barbarian",sites[4*i])
		people.append(npc)
	for i in 6:
		var n=person("Rogue" if i%2 else "Barbarian",Vector3(57 if i%2 else -55,0,i*23-70))
		n.get_node("AnimationPlayer").play("Walking_A")
		traffic.append(n)
func animate(t):
	for i in traffic.size():
		var n=traffic[i]
		n.position.z=i*23-70+sin(t*.19+i)*8
		n.rotation.y=0 if cos(t*.19+i)>0 else PI
