extends Control
var g
const M=Color("61ffce")
const A=Color("ffbf62")
const D=Color("0a1727ec")
func label(x,y,s,size=18,c=Color.WHITE):
	draw_string(ThemeDB.fallback_font,Vector2(x,y),str(s),HORIZONTAL_ALIGNMENT_LEFT,-1,size,c)
func dot(p,c,r):
	draw_circle(Vector2(1160+p.x*1.5,122+p.z*1.5),r,c)
func _draw():
	if not g:return
	if g.mode!="play":
		draw_rect(Rect2(0,0,1280,720),Color("07152599"))
		draw_rect(Rect2(0,0,615,720),D)
		label(65,112,"P O R T    M E R C Y      /      0 1",18,M)
		label(60,202,"LAST DISTRICT",64)
		label(65,251,"L O W    W A T E R",24,A)
		label(65,321,"June   /   The pier was occupied, Mara.")
		label(65,352,"Mara   /   I signed it vacant. Get me on air.")
		label(65,442,{"title":"ENTER    Start new shift","pause":"ENTER    Resume shift","dead":"ENTER    Retry from the pier"}[g.mode],25,M)
		label(65,487,"F9    Load checkpoint" if FileAccess.file_exists(g.path) else "No checkpoint yet")
		label(65,528,"Q    Quit to desktop")
		label(65,642,"WASD   Move     /     Mouse   Aim     /     Click   Fire",16)
		label(65,673,"E   Car     F   Use     1–3   Weapon     R   Reload     Esc   Pause",16)
		return
	draw_rect(Rect2(26,24,548,98),D)
	label(45,54,"01   /   LOW WATER                                    $"+str(g.kit.cash),19,A)
	label(45,84,g.objective(),18)
	label(45,108,"SALVAGE   %d / 3     •     Mint cases pay $40 each"%g.taken.size(),15,M)
	draw_rect(Rect2(1065,16,190,223),D)
	for w in g.port.blocks:
		draw_rect(Rect2(Vector2(1160,122)+w.position*1.5,w.size*1.5),Color("536279"))
	for i in range(3):
		if i not in g.taken:dot(g.loot[i],M,4)
	for a in g.actors:
		if a.hp>0:dot(a.body.position,Color.SKY_BLUE if a.police else Color.TOMATO,5)
	dot(g.home,M,5)
	dot(g.car.position,Color.CYAN,4)
	if g.stage<2:dot(g.target(),A,7)
	dot(g.hero.position,Color.WHITE,4)
	label(1088,227,"N ↑    SOUTH QUAY",14)
	draw_rect(Rect2(26,606,460,90),D)
	label(45,639,"HP %03d     ARM %02d     %s"%[ceil(g.hp),g.kit.armor,"SEARCH  %ds"%ceil(g.heat) if g.heat>0 else "CLEAR"],19,M)
	label(45,675,("%d km/h   •   E  Exit"%abs(g.velocity*3.6)) if g.driving else "%s    %d / %d    %s"%[g.kit.gun()[0],g.kit.rounds[g.kit.slot],g.kit.stock[g.kit.slot],"RELOADING" if g.kit.reload_time>0 else "1  2  3"],21)
	var prompt=g.message if g.timer>0 else g.hint()
	if prompt!="":
		draw_rect(Rect2(502,632,750,54),D)
		label(522,666,prompt,18,A)
	if not g.driving:
		draw_arc(get_local_mouse_position(),9,0,TAU,24,Color.WHITE,2)
