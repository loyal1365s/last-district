extends CanvasLayer
var g
var page="title"
var previous="title"
var origin="title"
var box=VBoxContainer.new()
var hud=Label.new()
var prompt=Label.new()
var cross=Label.new()
var map=Control.new()
var zoom=1.0
var fa=false
var cfg=ConfigFile.new()
var font=preload("res://reborn/fa.ttf")
var words=JSON.parse_string(FileAccess.get_file_as_string("res://reborn/words.json"))
var opts={"res":1,"full":false,"sync":true,"quality":true,"shadow":true,"scale":1.0,"Master":.8,"Music":.7,"SFX":.9,"Ambience":.8}
func t(k):
	return tr(k)
func num(n):
	var s=str(n)
	if fa:
		for i in 10:s=s.replace(str(i),String.chr(1776+i))
	return s
func _ready():
	g=get_parent()
	for i in 2:
		var lib=Translation.new()
		lib.locale=["en","fa"][i]
		for k in words:lib.add_message(k,words[k][i])
		TranslationServer.add_translation(lib)
	cfg.load("user://display.cfg")
	fa=cfg.get_value("prefs","fa",false)
	for k in opts:opts[k]=cfg.get_value("prefs",k,opts[k])
	apply()
	add_child(map)
	map.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	map.draw.connect(chart)
	add_child(box)
	box.position=Vector2(45,28)
	box.custom_minimum_size.x=420
	for l in [hud,prompt,cross]:
		add_child(l)
		style(l,20)
		l.add_theme_constant_override("outline_size",6)
	hud.position=Vector2(30,26)
	prompt.position=Vector2(80,566)
	prompt.size=Vector2(1120,140)
	prompt.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	prompt.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
	cross.position=Vector2(628,340)
	cross.size=Vector2(24,40)
	cross.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	cross.text="+"
	show_page("title")
func style(n,size):
	n.add_theme_font_override("font",font)
	n.add_theme_font_size_override("font_size",size)
	n.layout_direction=Control.LAYOUT_DIRECTION_RTL if fa else Control.LAYOUT_DIRECTION_LTR
func apply():
	TranslationServer.set_locale("fa" if fa else "en")
	for k in ["Master","Music","SFX","Ambience"]:
		AudioServer.set_bus_volume_db(AudioServer.get_bus_index(k),linear_to_db(opts[k]))
	g.world.sun.shadow_enabled=opts.shadow
	get_viewport().scaling_3d_scale=opts.scale
	get_viewport().msaa_3d=Viewport.MSAA_2X if opts.quality else Viewport.MSAA_DISABLED
	if DisplayServer.get_name()!="headless":
		DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_FULLSCREEN if opts.full else DisplayServer.WINDOW_MODE_WINDOWED)
		if not opts.full:DisplayServer.window_set_size([Vector2i(1280,720),Vector2i(1600,900),Vector2i(1920,1080)][opts.res])
		DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_ENABLED if opts.sync else DisplayServer.VSYNC_DISABLED)
func button(k,value=""):
	var b=Button.new()
	style(b,17 if page=="settings" else 22)
	b.text=t(k)+("    "+value if value!="" else "")
	b.alignment=HORIZONTAL_ALIGNMENT_RIGHT if fa else HORIZONTAL_ALIGNMENT_LEFT
	for state in ["normal","hover","focus","pressed","disabled"]:
		var panel=StyleBoxFlat.new()
		panel.bg_color=Color("102439eb" if state in ["normal","disabled"] else "146864")
		panel.border_color=Color("ffba69")
		panel.border_width_left=4 if state=="focus" else 0
		panel.set_content_margin_all(4 if page=="settings" else 9)
		panel.content_margin_left=18
		panel.content_margin_right=18
		b.add_theme_stylebox_override(state,panel)
	box.add_child(b)
	b.disabled=k=="continue" and g.story.read_save()==null
	b.pressed.connect(choose.bind(k))
	b.mouse_entered.connect(b.grab_focus)
	if k=="save" and g.actor.position.y>0.3:b.disabled=true
	if k==previous or (box.get_child_count()==2 and not b.disabled):b.grab_focus()
func show_page(p):
	page=p
	Input.mouse_mode=Input.MOUSE_MODE_CAPTURED if p=="play" else Input.MOUSE_MODE_VISIBLE
	for child in box.get_children():
		box.remove_child(child)
		child.queue_free()
	for l in [hud,prompt]:
		l.visible=p=="play"
		style(l,20)
	cross.hide()
	box.visible=p!="play" and p!="map"
	box.position.x=815 if fa else 45
	box.size=Vector2(420,0)
	map.visible=p!="play"
	map.queue_redraw()
	if not box.visible:return
	var title=Label.new()
	style(title,44 if p=="title" else 20)
	title.text=t(p)
	title.add_theme_color_override("font_color",Color("ffbf76"))
	box.add_child(title)
	if p=="title":
		var sub=Label.new()
		sub.text=t("sub")+"     /     02"
		style(sub,18)
		box.add_child(sub)
	if p=="settings":
		for k in opts:
			var v=opts[k]
			button(k,["1280×720","1600×900","1920×1080"][v] if k=="res" else (t("on" if v else "off") if v is bool else num(roundi(v*100))+"%"))
		button("speed",num(snapped(g.cam.sensitivity,.01)))
		button("invert",t("on" if g.cam.invert_y else "off"))
	for k in {"title":["new","continue","settings","lang","credits","exit"],"pause":["resume","save","map","equip","settings","return"],"equip":["gun0","gun1","gun2","back"],"credits":["by","back"],"settings":["lang","back"],"leave":["yes","back"],"replace":["yes","back"],"retry":["retry","return"]}.get(p,[]):
		button(k)
	box.modulate.a=.3
	create_tween().tween_property(box,"modulate:a",1,.18)
func choose(k):
	g.audio.fx("click",-20)
	previous=k
	match k:
		"new":
			if g.story.read_save()!=null:show_page("replace")
			else:g.begin(null)
		"yes":
			if page=="leave":show_page("title")
			else:g.begin(null)
		"continue","retry":g.begin(g.story.read_save())
		"resume":show_page("play")
		"save":
			g.note("saved" if g.save() else "error")
			show_page("play")
		"return":show_page("leave")
		"back":cancel()
		"map","equip","credits","settings":
			origin=page
			show_page(k)
		"exit":get_tree().quit()
		"gun0","gun1","gun2":
			g.equip(int(k.right(1)))
			show_page("play")
		"by":return
		_:
			if k=="lang":fa=not fa
			elif k=="speed":g.cam.sensitivity=0.06 if g.cam.sensitivity>=.38 else g.cam.sensitivity+.04
			elif k=="invert":g.cam.invert_y=not g.cam.invert_y
			elif k=="res":opts.res=(int(opts.res)+1)%3
			elif opts[k] is bool:opts[k]=not opts[k]
			else:opts[k]=snapped(opts[k]+.1,.1) if opts[k]<.99 else (.6 if k=="scale" else 0.0)
			g.cam.save()
			cfg.set_value("prefs","fa",fa)
			for id in opts:cfg.set_value("prefs",id,opts[id])
			cfg.save("user://display.cfg")
			apply()
			show_page(page)
func cancel():
	match page:
		"play":show_page("pause")
		"pause","map":show_page("play")
		"leave":show_page("pause" if g.story.hp>0 else "retry")
		"replace":show_page("title")
		"settings","equip","credits":show_page(origin)
func xy(p):
	return Vector2(p.x,p.z)
func chart():
	if page!="map":
		map.draw_rect(Rect2(770 if fa else 0,0,510,720),Color("071526de"))
		return
	var z=3.35*zoom
	var c=Vector2(640,360)-xy(g.actor.position)*maxf(0,zoom-1)*3.35
	map.draw_rect(Rect2(0,0,1280,720),Color("0c3343"))
	map.draw_rect(Rect2(c-Vector2(72,94)*z,Vector2(144,188)*z),Color("526273"))
	for a in g.world.plots:map.draw_rect(Rect2(c+a.position*z,a.size*z),Color("182635"))
	map.draw_rect(Rect2(c+Vector2(20,-85)*z,Vector2(32,18)*z),Color("aa524c"))
	for k in ["dock","radio","yard","car","north"]:
		var p=c+xy({"dock":g.world.sites[0],"radio":g.world.sites[4],"yard":g.world.sites[1],"car":g.car.position,"north":Vector3(-116,0,-80)}[k])*z
		map.draw_circle(p,5,Color.CYAN)
		map.draw_string(font,p+Vector2(9,-6),t(k),0,-1,19)
	if g.story.stage<5:map.draw_arc(c+xy(g.target())*z,13,0,TAU,32,Color.GOLD,4)
	var pos=c+xy(g.actor.position)*z
	map.draw_circle(pos,6,Color.WHITE)
	map.draw_line(pos,pos+xy(-g.actor.basis.z)*22,Color.WHITE,4)
