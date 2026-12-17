extends RefCounted
const guns=[
	["M9",12,35,32,0.28,1.1,220],
	["WASP",30,18,24,0.095,1.6,340],
	["BREAKER",6,115,13,0.78,2.0,96]]
var slot=0
var rounds=[12,30,6]
var stock=[48,90,24]
var cooldown=0.0
var reload_time=0.0
var cash=0
var armor=0
func gun():
	return guns[slot]
func reload_mag():
	if rounds[slot]<gun()[1] and stock[slot]>0 and reload_time<=0:
		reload_time=gun()[5]
func update(dt):
	cooldown=max(0,cooldown-dt)
	if reload_time>0:
		reload_time-=dt
		if reload_time<=0:
			var amount=min(stock[slot],gun()[1]-rounds[slot])
			rounds[slot]+=amount
			stock[slot]-=amount
func fire():
	if cooldown>0 or reload_time>0:return false
	if rounds[slot]<=0:
		reload_mag()
		return false
	rounds[slot]-=1
	cooldown=gun()[4]
	return true
