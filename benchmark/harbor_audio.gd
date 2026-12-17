extends Node3D
# Original temporary mono cues. Replace the streams after listening tests.
const RATE=22050
var rng:=RandomNumberGenerator.new()
var wind:AudioStreamPlayer3D
var motor:AudioStreamPlayer3D
var boots:AudioStreamPlayer3D
var engine:AudioStreamPlayer3D
var surfaces:Dictionary={}
var distance:=0.0
var interior:=false
var steps:=0
var room:StringName

func cue(hz:float, hiss:float, seconds:float, loop:=true)->AudioStreamWAV:
	var pcm:=PackedByteArray()
	var n:=int(seconds*RATE)
	pcm.resize(2*n)
	var low:=0.0
	for i in n:
		var t:=float(i)/RATE
		low=lerpf(low,rng.randf_range(-1,1),hiss)
		var env:=sin(PI*t/seconds) if not loop else .75-.2*cos(TAU*t/seconds)
		if not loop:env*=exp(-14*t)*4
		var tone:=sin(TAU*hz*t)+.32*sin(TAU*hz*2*t)
		var mixdown:float=(low*1.6+tone*.18)*env
		pcm.encode_s16(i*2,int(clampf(mixdown,-1,1)*30000))
	var wav:=AudioStreamWAV.new()
	wav.format=AudioStreamWAV.FORMAT_16_BITS
	wav.mix_rate=RATE
	wav.data=pcm
	if loop:
		wav.loop_mode=AudioStreamWAV.LOOP_FORWARD
		wav.loop_end=n
	return wav

func source(at:Vector3,wav:AudioStreamWAV,db:float,start:=true)->AudioStreamPlayer3D:
	var p:=AudioStreamPlayer3D.new()
	add_child(p)
	p.position=at
	p.stream=wav
	p.unit_size=5
	p.max_distance=68
	p.volume_db=db
	if start:p.play()
	return p

func _ready():
	rng.seed=707
	room=StringName("CableStore"+str(get_instance_id()))
	AudioServer.add_bus()
	var bus:=AudioServer.bus_count-1
	AudioServer.set_bus_name(bus,room)
	var verb:=AudioEffectReverb.new()
	verb.room_size=.72
	verb.wet=.26
	AudioServer.add_bus_effect(bus,verb)
	wind=source(Vector3.UP*3,cue(0,.026,3),-13)
	var water:=cue(0,.19,4)
	for z in [-28,0,28]:source(Vector3(-16,0,z),water,-11)
	source(Vector3(-12,6,-23),cue(63,.042,2),-7)
	motor=source(Vector3(9,4,0),cue(116,.21,1),-13,false)
	engine=source(Vector3.ZERO,cue(43,.03,2),-12,false)
	surfaces={"asphalt":cue(76,.62,.22,false),"concrete":cue(107,.34,.26,false),"store":cue(95,.24,.35,false)}
	boots=source(Vector3.ZERO,surfaces.asphalt,-12,false)

func _exit_tree():
	var idx:=AudioServer.get_bus_index(room)
	if idx>0:AudioServer.remove_bus(idx)

func drive(at:Vector3,speed:float,running:bool):
	engine.position=at
	engine.pitch_scale=.9+minf(absf(speed)*.085,1.4)
	if running!=engine.playing:
		if running:engine.play()
		else:engine.stop()

func update(at:Vector3,travel:float,opening:bool):
	interior=at.x>9 and absf(at.z)<15
	wind.position=at+Vector3.UP*3
	wind.volume_db=-31 if interior else -13
	boots.position=at+Vector3.UP*.15
	boots.bus=room if interior else &"Master"
	motor.bus=boots.bus
	if motor.playing!=opening:
		if opening:motor.play()
		else:motor.stop()
	distance+=travel
	if distance>=.85:
		distance=fmod(distance,.85)
		steps+=1
		boots.stream=surfaces.store if interior else (surfaces.concrete if at.x>6.5 else surfaces.asphalt)
		boots.pitch_scale=rng.randf_range(.91,1.09)
		boots.play()
