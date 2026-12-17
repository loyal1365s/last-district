extends Camera3D

const SETTINGS = "user://orbit.cfg"
var sensitivity := 0.16
var invert_y := false
var side := 1
var yaw := 0.0
var pitch := -0.18
var blend := 0.0
var shoulder := 0.0
var distance := 4.0
var probe := PhysicsShapeQueryParameters3D.new()

func _ready():
	var ball := SphereShape3D.new()
	ball.radius = 0.19
	probe.shape = ball
	probe.collision_mask = 1
	near = 0.05
	var cfg := ConfigFile.new()
	if cfg.load(SETTINGS) == OK:
		sensitivity = clampf(cfg.get_value("mouse","speed",0.16),0.04,0.5)
		invert_y = cfg.get_value("mouse","invert",false)
		side = -1 if cfg.get_value("mouse","side",1) < 0 else 1

func save():
	var cfg := ConfigFile.new()
	cfg.set_value("mouse","speed",sensitivity)
	cfg.set_value("mouse","invert",invert_y)
	cfg.set_value("mouse","side",side)
	if cfg.save(SETTINGS) != OK:
		push_warning("Camera settings could not be saved")

func look(pixels: Vector2):
	var scale_factor := deg_to_rad(sensitivity)
	yaw = wrapf(yaw - pixels.x * scale_factor, -PI, PI)
	pitch = clampf(pitch + pixels.y * scale_factor * (1 if invert_y else -1), -1.13, 1.25)

func follow(feet: Vector3, aim: bool, dt: float, driving := false):
	var weight := 1.0 - exp(-18.0 * dt)
	rotation.y = lerp_angle(rotation.y, yaw, weight)
	rotation.x = lerp_angle(rotation.x, pitch, weight)
	blend = lerpf(blend, float(aim), weight)
	shoulder = lerpf(shoulder, side * lerpf(0.30,0.76,blend), weight)
	fov = lerpf(68,52,blend)
	var pivot := feet + Vector3.UP * (2.1 if driving else 1.57)
	# Sweep the complete diagonal so the shoulder cannot bypass a wall.
	var arm := basis.z * (6.7 if driving else lerpf(3.9,1.85,blend)) + basis.x * shoulder
	probe.transform = Transform3D(Basis.IDENTITY,pivot)
	probe.motion = arm
	var safe := get_world_3d().direct_space_state.cast_motion(probe)[0] * arm.length()
	distance = minf(safe, lerpf(distance,safe,1.0-exp(-9.0*dt)))
	global_position = pivot + arm.normalized() * distance
