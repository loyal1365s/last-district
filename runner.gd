extends CharacterBody3D

var model: Node3D
var stride := 0.0

func _ready():
	collision_layer = 2
	collision_mask = 1
	var collider := CollisionShape3D.new()
	var capsule := CapsuleShape3D.new()
	capsule.radius = 0.44
	capsule.height = 1.94
	collider.shape = capsule
	collider.position.y = 0.97
	add_child(collider)
	wall_min_slide_angle = 0

func drive_input(dt: float, heading: float, aim: bool):
	var axes := Input.get_vector("ld_left","ld_right","ld_forward","ld_back")
	var pace := 5.0
	if aim or Input.is_action_pressed("ld_walk"):
		pace = 2.4
	elif Input.is_action_pressed("ld_fast"):
		pace = 8.0
	step(dt,heading,axes,pace,aim)

func step(dt: float, heading: float, axes: Vector2, pace: float, aim: bool):
	var dir := Vector3(axes.x,0,axes.y).rotated(Vector3.UP, heading)
	var planar := Vector3(velocity.x,0,velocity.z).move_toward(dir*pace,dt*28)
	velocity = planar + Vector3.UP * (velocity.y-dt*22)
	move_and_slide()
	if aim:
		rotation.y = heading
	elif dir.length_squared() > 0.01:
		rotation.y = lerp_angle(rotation.y, atan2(-dir.x,-dir.z), 1-exp(-14*dt))
	if model.has_node("AnimationPlayer"):return
	var speed := get_real_velocity().length()
	stride += speed*dt*2.1
	for i in 4:
		var limb := model.get_child([0,1,3,4][i]) as Node3D
		limb.position.z = (-0.06 if i%2 else 0.0) + sin(stride)*clampf(speed*0.04,0,0.22)*(1 if i<2 else -1)
