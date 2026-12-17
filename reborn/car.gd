extends CharacterBody3D
var speed=0.0
var lamps=[]
var wheels=[]
var brakes=[]
func _ready():
	collision_layer=4
	collision_mask=1
	var c=CollisionShape3D.new()
	c.shape=BoxShape3D.new()
	c.shape.size=Vector3(2,1.5,4.6)
	c.position.y=.79
	add_child(c)
	var mesh=load("res://reborn/sedan-sports.glb").instantiate()
	add_child(mesh)
	mesh.scale*=2.0
	mesh.rotation.y=PI
	wheels=mesh.find_children("wheel*","Node3D",true,false)
	for s in [-1,1]:
		var l=SpotLight3D.new()
		l.position=Vector3(.76*s,.79,-2)
		l.rotation.x=-.19
		l.spot_range=23
		l.light_energy=5
		l.spot_angle=28
		add_child(l)
		lamps.append(l)
		var rear=OmniLight3D.new()
		rear.light_color=Color.RED
		rear.omni_range=2
		rear.position=Vector3(.74*s,.75,2.1)
		add_child(rear)
		brakes.append(rear)
func drive(dt,power,turn,stop):
	speed=move_toward(speed,0 if stop else power*(22 if power>0 else 8),dt*(26 if stop else 9))
	var old=rotation.y
	rotation.y+=turn*dt*1.65*clamp(speed/4,-1,1)
	if test_move(global_transform,Vector3.ZERO,null,.001,true):rotation.y=old
	velocity=-basis.z*speed
	move_and_slide()
	if get_slide_collision_count()>0:speed*=.32
	for w in wheels:w.rotate_x(-speed*dt/.36)
	for r in brakes:r.visible=stop or power<0
func exit_point():
	if abs(speed)>6:return null
	for d in [basis.x,-basis.x,basis.z,-basis.z]:
		var q=PhysicsShapeQueryParameters3D.new()
		q.shape=CapsuleShape3D.new()
		q.shape.radius=.55
		q.shape.height=2
		var p=position+d*3.1
		q.transform=Transform3D(Basis.IDENTITY,p+Vector3.UP*1.2)
		if abs(p.x)<71 and abs(p.z)<93 and get_world_3d().direct_space_state.intersect_shape(q).is_empty():return p
	return null
