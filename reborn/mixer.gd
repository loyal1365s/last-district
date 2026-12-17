extends Node
var loops={}
var pool=[]
var index=0
func _ready():
	for bus in ["Music","Ambience","SFX"]:
		AudioServer.add_bus()
		AudioServer.set_bus_name(AudioServer.bus_count-1,bus)
	for id in ["tide","nocturne","pursuit","motor"]:
		var p=AudioStreamPlayer.new()
		add_child(p)
		p.bus="Ambience" if id=="tide" else ("SFX" if id=="motor" else "Music")
		p.stream=load("res://reborn/"+id+".ogg")
		p.stream.loop=true
		p.volume_db=-60
		p.play()
		loops[id]=p
	for i in 12:
		var p=AudioStreamPlayer.new()
		p.bus="SFX"
		add_child(p)
		pool.append(p)
func fx(id,db=-10):
	var p=pool[index]
	index=(index+1)%pool.size()
	p.stream=load("res://reborn/"+id+".ogg")
	p.volume_db=db
	p.pitch_scale=randf_range(.94,1.06)
	p.play()
func mix(dt,menu,driving,speed):
	loops.motor.pitch_scale=.7+abs(speed)*.07
	for id in loops:
		if id=="motor" and not driving:
			loops[id].volume_db=-80
			continue
		var on=id=="tide" or (id=="motor" and driving) or (id=="nocturne" and menu) or (id=="pursuit" and not menu)
		loops[id].volume_db=move_toward(loops[id].volume_db,(-16 if id=="motor" else -9) if on else -60,dt*40)
