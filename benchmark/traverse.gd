extends RefCounted
const END=640
var tick:=0
var path_length:=0.0
var failure:=""

func advance(scene,dt:float):
	if tick>=END:return
	var dir:=Vector3.ZERO
	if tick<200:dir=Vector3.FORWARD
	elif tick<307:dir=Vector3.RIGHT
	elif tick==307:
		if not scene.can_open():
			failure="switch out of range"
			return
		scene.site.opened=true
	elif tick>=507 and tick<547:dir=Vector3.FORWARD
	elif tick>=547:dir=Vector3.RIGHT
	var look:Node3D=scene.cast.pivot if scene.cast.active else scene.eye
	look.rotation.y=-PI*.5*smoothstep(155,215,tick)
	var before:Vector3=scene.body.position
	scene.move_body(dir,dt,true)
	path_length+=before.distance_to(scene.body.position)
	tick+=1
	if tick==END and (scene.body.position.x<15 or not scene.body.is_on_floor() or path_length<40):
		failure="incomplete traversal"
