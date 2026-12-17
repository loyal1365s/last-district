extends AudioStreamPlayer
var clips={}
func pulse(freq):
	if clips.has(freq):
		stream=clips[freq]
		play()
		return
	var wav=AudioStreamWAV.new()
	wav.mix_rate=22050
	var data=PackedByteArray()
	for i in range(4500):
		var wave=sin(i*freq*TAU/22050.0)*0.65+randf_range(-0.35,0.35)
		data.append(int(110*wave*pow(1-i/4500.0,3))&255)
	wav.data=data
	clips[freq]=wav
	stream=wav
	volume_db=-10
	play()
