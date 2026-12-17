extends RefCounted
var stage=0
var hp=100
var gun=0
var mag=[0,12,30]
var reserve=[0,60,150]
var drones=[90,90,90]
var path="user://tide2.json"
func write(pos,car,angle,driving):
	var file=FileAccess.open(path+".tmp",FileAccess.WRITE)
	if not file:return false
	file.store_string(JSON.stringify({"version":2,"stage":stage,"hp":hp,"weapon":gun,"mag":mag,"reserve":reserve,"drones":drones,"pose":[pos.x,pos.z,car.x,car.z,angle],"driving":driving}))
	file.close()
	return DirAccess.rename_absolute(path+".tmp",path)==OK
func read_save():
	if not FileAccess.file_exists(path):return null
	var s=JSON.parse_string(FileAccess.get_file_as_string(path))
	if not s is Dictionary or s.get("version")!=2 or not s.get("driving") is bool:return null
	for k in ["stage","hp","weapon"]:
		var v=s.get(k)
		if not v is float or v!=floor(v) or v<0 or v>{"stage":5,"hp":100,"weapon":2}[k]:return null
	for k in ["mag","reserve","drones","pose"]:
		var a=s.get(k)
		if not a is Array or a.size()!=(5 if k=="pose" else 3):return null
		for i in a.size():
			var v=a[i]
			if not v is float or not is_finite(v):return null
			if k=="pose":
				if i<4 and abs(v)>(72 if i%2==0 else 94):return null
			elif v<0 or v!=floor(v) or v>{"mag":[0,12,30],"reserve":[0,60,150],"drones":[90,90,90]}[k][i]:return null
	if s.hp<1:return null
	return s
func restore(s):
	stage=int(s.stage)
	hp=int(s.hp)
	gun=int(s.weapon)
	mag=s.mag.duplicate()
	reserve=s.reserve.duplicate()
	drones=s.drones.duplicate()
