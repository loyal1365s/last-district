extends Node3D
var blocks=[]
var paints={}
func box(root,x,y,z,w,h,l,c):
	var b=MeshInstance3D.new()
	b.mesh=BoxMesh.new()
	b.mesh.size=Vector3(w,h,l)
	if not paints.has(c):
		var m=StandardMaterial3D.new()
		m.albedo_color=Color(c)
		if c in ["ffdf86","52ffcf","ff573b"]:
			m.emission_enabled=true
			m.emission=Color(c)
		paints[c]=m
	b.material_override=paints[c]
	root.add_child(b)
	b.position=Vector3(x,y,z)
	return b

func group(p):
	var n=Node3D.new()
	add_child(n)
	n.position=p
	return n

func build():
	var sun=DirectionalLight3D.new()
	add_child(sun)
	sun.rotation_degrees=Vector3(-43,-38,0)
	sun.light_color=Color("ffddbb")
	sun.shadow_enabled=true
	sun.directional_shadow_max_distance=65
	var sky=WorldEnvironment.new()
	add_child(sky)
	var e=Environment.new()
	sky.environment=e
	e.background_mode=Environment.BG_COLOR
	e.background_color=Color("ffbc94")
	e.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
	e.ambient_light_color=Color("bbcefc")
	e.ambient_light_energy=0.65
	e.fog_enabled=true
	e.fog_light_color=Color("f6b7a0")
	e.fog_density=0.006
	box(self,0,-1,0,400,1,400,"186474")
	box(self,0,-0.3,0,100,0.6,120,"404758")
	for i in range(48):
		box(self,sin(i*3.8)*85,-0.48,cos(i*3.8)*94,6,0.03,0.2,"79bfbc")
		box(self,i*4-96,0,-90-i%4*5,5,12+i*17%51,8,"4c5168")
	for x in [-48,48]:
		box(self,x,0,0,1,0.14,120,"efaf52")
		for z in range(-55,60,12):
			box(self,x,0.5,z,0.45,1,0.45,"172535")
	for x in [-31,-7,7,31]:
		for z in range(-55,60,6):
			box(self,x,0.01,z,0.14,0.02,3,"edc881")
	for x in [-19,19]:
		for z in [-36,0,36]:
			blocks.append(Rect2(x-9,z-9,18,18))
			var c=["9b4940","286373","785267"][int((z+36)/36)]
			box(self,x,1.7,z,18,3.4,18,c)
			box(self,x,3.5,z,18.3,0.25,18.3,"202e40")
			for s in [-1,1]:
				for i in range(-8,9,2):
					box(self,x+i,2.6,z+s*9,1.6,0.65,0.1,"ffdf86" if i%6 else "273441")
					box(self,x+s*9,1.6,z+i,0.16,3.2,0.28,"283648")
				box(self,x,1,z+s*9,5,2,0.16,"243142")
				for j in range(4):
					box(self,x,0.3+j*0.46,z+s*9.1,5,0.06,0.04,"768692")
			for j in range(5):
				box(self,x-6+j*3,3.7,z,1,0.18,16,"677688")
	for z in [-40,0,40]:
		box(self,-54,7,z,1,16,1,"da7941")
		box(self,-54,15,z,21,1,1,"da7941")
		box(self,-61,12,z,0.1,6,0.1,"141f32")
		box(self,-61,8,z,5,2,2,"be5041")
		box(self,56,0,z,7,2,23,"162638")
		box(self,56,2,z+6,6,3,5,"e6c49b")
		box(self,56,2.5,z+6,6.1,0.7,5.1,"213142")

func valid(p,r):
	if abs(p.x)>48-r or abs(p.z)>59-r:return false
	for wall in blocks:
		if wall.grow(r).has_point(Vector2(p.x,p.z)):return false
	return true

func clear(a,b):
	for wall in blocks:
		if AABB(Vector3(wall.position.x,-1,wall.position.y),Vector3(18,5,18)).intersects_segment(a,b)!=null:return false
	return true

func person(p,c):
	var n=group(p)
	for s in [-1,1]:
		box(n,s*0.17,0.39,0,0.26,0.78,0.32,"172237")
		box(n,s*0.17,0.1,-0.06,0.31,0.2,0.48,"111829")
		box(n,s*0.42,1.2,-0.21,0.22,0.26,0.72,c)
	box(n,0,1.05,0,0.69,0.76,0.45,c)
	box(n,0,1.25,0,0.71,0.08,0.46,"fff1bc")
	box(n,0,1.62,0,0.42,0.44,0.42,"b46e51")
	box(n,0,1.83,-0.05,0.49,0.19,0.59,"172237")
	box(n,0.4,1.28,-0.74,0.14,0.16,0.62,"182233")
	return n

func coupe(p):
	var n=group(p)
	box(n,0,0.63,0,2.2,0.73,4.5,"119e99")
	box(n,0,1.18,0.22,1.9,0.63,2.48,"183044")
	box(n,0,1.52,0.22,1.98,0.12,2.33,"e8dfbc")
	for s in [-1,1]:
		box(n,s*0.97,1.2,0.4,0.12,0.62,0.13,"119e99")
		box(n,s*0.74,0.72,-2.26,0.55,0.22,0.06,"ffdf86")
		box(n,s*0.74,0.72,2.26,0.55,0.22,0.06,"ff573b")
		for t in [-1,1]:
			var wheel=MeshInstance3D.new()
			wheel.mesh=CylinderMesh.new()
			wheel.mesh.height=0.29
			wheel.mesh.top_radius=0.43
			wheel.mesh.bottom_radius=0.43
			wheel.rotation.z=PI/2
			n.add_child(wheel)
			wheel.position=Vector3(s*1.04,0.44,t*1.4)
			wheel.material_override=paints["172237"]
			box(n,s*1.19,0.44,t*1.4,0.04,0.38,0.38,"ccdada")
	return n
