extends Node3D
const Performer=preload("res://benchmark/performer.gd")
var hero:Performer
var crew:Array[CharacterBody3D]=[]
var direction:=[1,-1,1]
var arm:SpringArm3D
var pivot:Node3D
var sweep:=PhysicsShapeQueryParameters3D.new()
var aiming:=false
var shoulder:=1.0
var armed:=false
var active:=false

func install(scene,models:Array)->bool:
	if models.size() not in [1,4]:return false
	hero=Performer.new()
	arm=SpringArm3D.new()
	pivot=Node3D.new()
	scene.body.add_child(hero)
	if not hero.bind(models[0]):return false
	scene.body.add_child(pivot)
	pivot.position.y=1.53
	pivot.add_child(arm)
	var clearance:=SphereShape3D.new()
	clearance.radius=.13
	arm.shape=clearance
	sweep.shape=clearance
	sweep.exclude=[scene.body.get_rid()]
	sweep.margin=.015
	arm.spring_length=3.15
	arm.add_excluded_object(scene.body.get_rid())
	scene.eye.reparent(arm,false)
	scene.eye.position=Vector3.ZERO
	for i in range(models.size()-1):
		var npc:=CharacterBody3D.new()
		var shape:=CollisionShape3D.new()
		shape.shape=scene.body.get_child(0).shape
		shape.position.y=.92
		npc.add_child(shape)
		var performer:=Performer.new()
		npc.add_child(performer)
		add_child(npc)
		npc.position=[Vector3(-8,.2,16),Vector3(-10,.2,-12),Vector3(7.4,.2,-10)][i]
		if not performer.bind(models[i+1]):return false
		crew.append(npc)
	active=true
	return true

func update(scene,dt:float):
	if not active:return
	var weight:=1-exp(-11*dt)
	var zoom:bool=aiming and not scene.driving
	hero.visible=not scene.driving
	hero.animate(dt,scene.body.velocity,pivot.rotation.y,zoom,armed)
	# Sweep sideways before the spring arm checks backward from its offset origin.
	var offset:=shoulder*(.52 if zoom else .28)
	sweep.transform=Transform3D(Basis.IDENTITY,pivot.global_position)
	sweep.motion=pivot.global_basis.x*offset
	var safe:=get_world_3d().direct_space_state.cast_motion(sweep)[0]
	var next:=lerpf(arm.position.x,offset,weight)
	if next*offset<0:
		# During a swap the previous shoulder can still be beside a wall.
		sweep.motion=pivot.global_basis.x*next
		next*=get_world_3d().direct_space_state.cast_motion(sweep)[0]
	else:
		next=signf(offset)*minf(absf(next),absf(offset)*safe)
	arm.position.x=next
	arm.spring_length=lerpf(arm.spring_length,1.58 if zoom else 3.15,weight)
	scene.eye.fov=lerpf(scene.eye.fov,48 if zoom else 65,weight)
	for i in crew.size():
		var npc:=crew[i]
		var d:Vector3=scene.body.position-npc.position
		var waiting:=d.length()<2.45
		if npc.position.z>27:direction[i]=-1
		if npc.position.z< -26:direction[i]=1
		var step:=Vector3.BACK*float(direction[i])
		for other in crew:
			if other!=npc and npc.position.distance_to(other.position)<1.4 and step.dot(other.position-npc.position)>0:
				waiting=true
		npc.velocity=Vector3.DOWN*2 if waiting else step*(1.12+.14*i)+Vector3.DOWN*2
		npc.move_and_slide()
		if npc.is_on_wall():direction[i]*=-1
		var actor:=npc.get_child(1) as Performer
		actor.animate(dt,npc.velocity,0,false,false)
		if waiting:actor.rotation.y=lerp_angle(actor.rotation.y,atan2(-d.x,-d.z),weight)
