extends CharacterBody3D
# Quay patrol estate. Local forward is -Z. Metres, seconds and radians.
var speed:=0.0
var steer:=0.0
var wheels:Array[Node3D]=[]
var arm:=SpringArm3D.new()
var camera:=Camera3D.new()
var brake:=StandardMaterial3D.new()

func paint(hex:String,metal:=0.0,rough:=.45)->StandardMaterial3D:
	var m:=StandardMaterial3D.new()
	m.albedo_color=Color(hex)
	m.metallic=metal
	m.roughness=rough
	m.cull_mode=BaseMaterial3D.CULL_DISABLED
	return m

func part(parent:Node3D,mesh:Mesh,at:Vector3,m:Material)->MeshInstance3D:
	var n:=MeshInstance3D.new()
	n.mesh=mesh
	n.material_override=m
	parent.add_child(n)
	n.position=at
	return n

func trim(at:Vector3,size:Vector3,m:Material):
	var mesh:=BoxMesh.new()
	mesh.size=size
	return part(self,mesh,at,m)

func loft(rows:Array,m:Material):
	var st:=SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var prev:=[]
	for row in rows:
		var z:float=row[0]
		var w:float=row[1]
		var h:float=row[2]
		var base:float=row[3]
		var roof:float=row[4]
		var ring:=[Vector3(-w*.93,base,z),Vector3(-w,base+.09,z),Vector3(-w,base+.17,z),Vector3(-roof,h-.045,z),Vector3(-roof*.82,h,z),Vector3(0,h+.016,z),Vector3(roof*.82,h,z),Vector3(roof,h-.045,z),Vector3(w,base+.17,z),Vector3(w,base+.09,z),Vector3(w*.93,base,z)]
		if prev:
			for i in ring.size():
				var j:=(i+1)%ring.size()
				for v in [prev[i],ring[i],ring[j],prev[i],ring[j],prev[j]]:st.add_vertex(v)
		prev=ring
	st.generate_normals()
	part(self,st.commit(),Vector3.ZERO,m)

func _ready():
	var hull:=CollisionShape3D.new()
	var shape:=BoxShape3D.new()
	shape.size=Vector3(1.91,1.48,4.62)
	hull.shape=shape
	hull.position.y=.74
	add_child(hull)
	var enamel:=paint("25404b",.66,.25)
	enamel.clearcoat_enabled=true
	var rubber:=paint("16191b",0,.88)
	var chrome:=paint("9ca6ae",.85,.22)
	var glass:=paint("172934",.47,.1)
	loft([[-2.31,.79,.69,.22,.74],[-2.16,.93,.81,.19,.82],[-1.42,.94,.88,.18,.85],[-.91,.92,.92,.18,.86],[.6,.93,.96,.18,.87],[1.55,.95,1.02,.18,.86],[2.18,.92,.98,.2,.83],[2.31,.82,.86,.24,.8]],enamel)
	loft([[-1.1,.84,1.04,.84,.79],[-.36,.855,1.46,.86,.68],[.35,.86,1.49,.89,.69],[1.52,.83,1.46,.92,.66],[2.12,.8,1.09,.92,.72]],glass)
	loft([[-.39,.69,1.49,1.30,.65],[.42,.71,1.53,1.34,.66],[1.58,.69,1.49,1.31,.65]],enamel)
	trim(Vector3(0,.52,-2.31),Vector3(1.59,.48,.06),rubber)
	trim(Vector3(0,.55,2.29),Vector3(1.65,.63,.08),enamel)
	for i in 5:trim(Vector3(0,.41+i*.05,-2.35),Vector3(.88,.012,.02),chrome)
	brake.albedo_color=Color("ad1622")
	brake.emission_enabled=true
	brake.emission=Color("ed2020")
	var head:=paint("ccdeec")
	head.emission_enabled=true
	head.emission=Color("cbe9ff")
	for s in [-1,1]:
		trim(Vector3(.63*s,.68,-2.35),Vector3(.39,.075,.025),head)
		trim(Vector3(.62*s,.8,2.34),Vector3(.44,.082,.026),brake)
		trim(Vector3(.91*s,.26,0),Vector3(.09,.11,2.18),rubber)
		trim(Vector3(.98*s,1.03,-.57),Vector3(.24,.105,.18),enamel)
		for z in [.38,1.47]:
			trim(Vector3(.78*s,1.2,z),Vector3(.06,.53,.105),enamel).rotation.z=s*.34
			trim(Vector3(.92*s,.79,z-.2),Vector3(.045,.037,.19),chrome)
		for z in [-1.46,1.47]:
			var pivot:=Node3D.new()
			add_child(pivot)
			pivot.position=Vector3(.92*s,.34,z)
			wheels.append(pivot)
			for k in 3:
				var disk:=CylinderMesh.new()
				disk.top_radius=[.34,.224,.117][k]
				disk.bottom_radius=disk.top_radius
				disk.height=[.21,.22,.23][k]
				part(pivot,disk,Vector3.ZERO,[rubber,chrome,rubber][k]).rotation.z=PI/2
			for i in 5:
				var spoke:=BoxMesh.new()
				spoke.size=Vector3(.024,.38,.025)
				part(pivot,spoke,Vector3(.12*s,0,0),chrome).rotation.x=i*PI/5
	add_child(arm)
	arm.position.y=1.67
	arm.rotation.x=-.19
	arm.spring_length=5.1
	arm.add_excluded_object(get_rid())
	arm.add_child(camera)
	camera.current=false

func drive(dt:float,gas:float,turn:float,stop:bool):
	var target:=gas*(14 if gas>0 else 5)
	speed=move_toward(speed,0 if stop else target,dt*(12 if stop else (5 if gas else 2)))
	steer=move_toward(steer,turn*.49,dt*1.9)
	rotate_y(speed*tan(steer)*dt/2.93)
	velocity=-basis.z*speed
	velocity.y=-1
	var before:=position
	move_and_slide()
	if is_on_wall():speed=0
	position.z=clampf(position.z,-41,41)
	position.x=clampf(position.x,-12,6)
	if absf(position.z)>=41 or position.x<=-12 or position.x>=6:speed=0
	var roll:=(position-before).dot(basis.z)/.34
	for w in wheels:
		w.rotation.y=steer if w.position.z<0 else 0
		w.rotation.x+=roll
	brake.emission_energy_multiplier=4 if stop else .4
