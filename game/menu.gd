extends RefCounted

const LEVELS := ["Scout","Warrior","Veteran"]
const LOOK := [0.65,1.0,1.35,1.7]
const VOLUME := [0,25,50,75,100]
const HEROES := ["Arun","Tara","Veer"]
const PRESETS := ["Ultra Low","Low","Medium","High"]
var warrior := 0
var quality := 1
var minimap := true
var compact := false
var music := 1
var pending := ""
var screen := "Start"
var difficulty := 1
var sensitivity := 1
var volume := 2
var started := false

func restore(battle):
	warrior = clampi(battle.record.get_value("options","hero",0),0,2)
	quality = clampi(battle.record.get_value("options","graphics",1),0,3)
	compact = battle.record.get_value("options","compact",false)
	minimap = battle.record.get_value("options","minimap",true)
	music = clampi(battle.record.get_value("options","music",1),0,4)
	difficulty = clampi(battle.record.get_value("options","difficulty",1),0,2)
	sensitivity = clampi(battle.record.get_value("options","sensitivity",1),0,3)
	volume = clampi(battle.record.get_value("options","volume",2),0,4)

func save(battle):
	battle.record.set_value("options","hero",warrior)
	battle.record.set_value("options","graphics",quality)
	battle.record.set_value("options","minimap",minimap)
	battle.record.set_value("options","compact",compact)
	battle.record.set_value("options","music",music)
	battle.record.set_value("options","difficulty",difficulty)
	battle.record.set_value("options","sensitivity",sensitivity)
	battle.record.set_value("options","volume",volume)
	if battle.record.save(battle.stats_path) != OK:
		push_warning("Could not save settings")

func controls(size: Vector2,battle) -> Dictionary:
	if screen == "":
		return {"Pause":Rect2(size.x-146,18,126,54),"Pack":Rect2(size.x-286,18,126,54)}
	var buttons := {}
	var keys := []
	if screen == "Pack":
		keys.append_array(battle.pack)
		keys.append("Resume")
	elif screen == "Start":
		keys = ["Hero","Difficulty","Look","Graphics","Effects","Music","Map","HUD","Play"]
	else:
		keys = ["Pack","Look","Effects","Music","Map","Graphics","HUD","Resume"]
	for i in keys.size():
		var width := 540 if i == keys.size()-1 and i%2 == 0 else 264
		buttons[keys[i]] = Rect2(size.x/2-270+276*(i%2),size.y/2-96+62*floori(i/2.0),width,54)
	return buttons

func draw(hud,battle):
	var font := ThemeDB.fallback_font
	var size: Vector2 = hud.size
	var labels := {"Play":"Enter battle","Difficulty":"Difficulty   /   "+LEVELS[difficulty],"Look":"Camera   /   %d%%" % roundi(LOOK[sensitivity]*100),"Effects":"Sound   /   %d%%" % VOLUME[volume]}
	labels["HUD"] = "Buttons  /  "+("Small" if compact else "Large")
	labels["Hero"] = "Warrior  /  "+HEROES[warrior]
	labels["Music"] = "Music  /  %d%%" % VOLUME[music]
	labels["Effects"] = "Effects  /  %d%%" % VOLUME[volume]
	labels["Map"] = "Map  /  "+("On" if minimap else "Off")
	labels["Graphics"] = PRESETS[quality]+"  /  "+str([30,30,45,60][quality])+" FPS cap"
	if screen != "":
		hud.draw_rect(Rect2(Vector2.ZERO,size),Color("12223b6a"))
		hud.draw_rect(Rect2(size/2-Vector2(300,232),Vector2(600,464)),Color("102237f2"))
		var title := "RANBHOOMI" if screen == "Start" else screen.to_upper()
		hud.draw_string(font,Vector2(0,size.y/2-165),title,HORIZONTAL_ALIGNMENT_CENTER,size.x,42,Color("ffce83"))
		var hint := "5 rivals    /    %d wins    /    %d matches" % [battle.record.get_value("local","wins",0),battle.record.get_value("local","matches",0)]
		if screen == "Pack":
			hint = "Armour %d    /    Shield %s" % [battle.armour,"ready" if battle.shield else "absent"]
		elif started:
			hint = "Match paused    /    "+LEVELS[difficulty]
		hud.draw_string(font,Vector2(0,size.y/2-123),hint,HORIZONTAL_ALIGNMENT_CENTER,size.x,19)
	var buttons := controls(size,battle)
	for key in buttons:
		var rect: Rect2 = buttons[key]
		var accent: bool = key in ["Play","Resume"]
		var label: String = labels.get(key,key)
		if screen == "Pack" and key == battle.weapon:
			label += "  * "
		hud.draw_rect(rect,Color("ffba58") if accent else Color("284762f6"))
		hud.draw_string(font,rect.position+Vector2(0,rect.size.y/2+8),label,HORIZONTAL_ALIGNMENT_CENTER,rect.size.x,22,Color("112335") if accent else Color.WHITE)

func choose(key,arena):
	var battle = arena.battle
	match key:
		"Play","Resume":
			started = true
			screen = ""
		"HUD":
			compact = not compact
		"Map":
			minimap = not minimap
		"Music":
			music = (music+1)%VOLUME.size()
			arena.effects.set_music(VOLUME[music])
		"Hero":
			warrior = (warrior+1)%HEROES.size()
			arena.apply_options()
		"Graphics":
			quality = (quality+1)%PRESETS.size()
			arena.apply_options()
		"Look":
			sensitivity = (sensitivity+1)%LOOK.size()
		"Difficulty":
			if not started:
				difficulty = (difficulty+1)%LEVELS.size()
		"Effects":
			volume = (volume+1)%VOLUME.size()
			arena.cue("pickup")
		"Pause","Pack":
			screen = key
		_:
			if key in battle.pack:
				if arena.swing > 0:
					pending = key
				else:
					battle.equip(key,arena.sword)
				arena.cue("pickup")
				screen = ""
	if key in ["Look","Difficulty","Effects","Hero","Graphics","Music","Map","HUD"]:
		save(battle)
	arena.reset_controls()
	arena.hud.queue_redraw()

func consume(event,arena):
	if arena.result != "":
		return false
	if event is InputEventKey and event.pressed and not event.echo:
		if event.keycode == KEY_ENTER and screen != "":
			choose("Play" if not started else "Resume",arena)
			return true
		if started and event.keycode in [KEY_ESCAPE,KEY_I]:
			choose(("Pack" if event.keycode == KEY_I else "Pause") if screen == "" else "Resume",arena)
			return true
		if event.keycode == KEY_Q and screen == "" and arena.swing <= 0:
			var pack = arena.battle.pack
			choose(pack[(pack.find(arena.battle.weapon)+1)%pack.size()],arena)
			return true
	if (event is InputEventScreenTouch or (event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT)) and event.pressed:
		var buttons := controls(arena.hud.size,arena.battle)
		for key in buttons:
			if buttons[key].has_point(event.position):
				choose(key,arena)
				return true
	return screen != ""
