extends SceneTree

func touch(id, pos, down):
	var event := InputEventScreenTouch.new()
	event.index = id
	event.position = pos
	event.pressed = down
	root.push_input(event, true)

func drag(id, start, offset):
	var event := InputEventScreenDrag.new()
	event.index = id
	event.position = start+offset
	event.relative = offset
	root.push_input(event, true)

func _initialize():
	run.call_deferred()

func press_button(key):
	var arena = current_scene
	var pos = arena.menu.controls(arena.hud.size,arena.battle)[key].get_center()
	touch(7,pos,true)
	touch(7,pos,false)

func run():
	Engine.set_meta("smoke_test",true)
	change_scene_to_file(ProjectSettings.get_setting("application/run/main_scene"))
	await scene_changed
	check(current_scene.menu.screen=="Splash","intro")
	touch(0,Vector2(500,300),true)
	touch(0,Vector2(500,300),false)
	for i in 4:
		await physics_frame
	var a = current_scene
	check(a.menu.screen == "Start" and a.battle.elapsed == 0,"setup holds match")
	press_button("Diagnostics")
	press_button("Layout")
	var start = a.hud.size-a.BUTTONS.Jump
	touch(4,start,true)
	drag(4,start,Vector2(-95,0))
	touch(4,start-Vector2(95,0),false)
	press_button("Done")
	var reloaded = preload("res://game/menu.gd").new()
	reloaded.restore(a.battle)
	check(reloaded.diagnostics and reloaded.center(a.hud.size,"Jump",a.BUTTONS)==start-Vector2(95,0),"layout restored")
	press_button("Layout")
	press_button("Reset")
	press_button("Done")
	press_button("Diagnostics")
	check(a.menu.offsets.is_empty(),"reset")
	for option in ["Difficulty","Look","Effects","Music","Hero","Map","HUD","Graphics"]:
		press_button(option)
	check(a.menu.difficulty == 2 and a.menu.sensitivity == 2 and a.menu.volume == 3,"options")
	var saved := ConfigFile.new()
	check(saved.load(a.battle.stats_path)==OK,"read saved options")
	check(saved.get_value("options","music")==2 and saved.get_value("options","volume")==3 and saved.get_value("options","hero")==1 and saved.get_value("options","graphics")==2 and not saved.get_value("options","minimap"),"saved HUD, audio and character")
	var restored = preload("res://game/menu.gd").new()
	restored.restore(a.battle)
	check(restored.compact and restored.warrior==1 and restored.music==2 and not restored.minimap,"restore changed settings")
	check(a.effects.music.stream.data.size()==192000,"eight second music loop")
	for i in 2:
		press_button("Hero")
		press_button("Difficulty")
	press_button("Map")
	press_button("HUD")
	for i in 3:
		press_button("Graphics")
	for i in 4:
		press_button("Music")
	for i in 3:
		press_button("Look")
	for i in 4:
		press_button("Effects")
	press_button("Play")
	check(current_scene.menu.screen=="Loading" and current_scene.battle.elapsed==0,"entry holds match")
	while current_scene.menu.screen == "Loading":
		await process_frame
	var at_pause = a.battle.elapsed
	press_button("Pause")
	for i in 4:
		await physics_frame
	check(a.menu.screen == "Pause" and a.battle.elapsed == at_pause,"pause")
	press_button("Resume")
	check(a.effects.bank.size()==5 and a.effects.bank.hit.data.size()>100,"effect synthesis")
	check(a.hero.position.length() > 10 and not a.battle.outside(a.hero.position),"safe random spawn")
	for bot in a.bots:
		check(bot.body.position.distance_to(a.hero.position)>3,"distinct spawns")
	a.pivot.rotation.y = 0
	a.hero.position = Vector3.ZERO
	var left := Vector2(140,480)
	var right := Vector2(890,330)
	touch(0,left,true)
	touch(1,right,true)
	drag(0,left,Vector2(0,-110))
	drag(1,right,Vector2(40,40))
	await physics_frame
	if a.pivot.rotation.y >= -0.15 or a.stick.y != -1:
		quit(1)
		return
	touch(1,right,false)
	a.pivot.rotation.y = 0
	a.hero.position = Vector3(10,0,-19)
	for i in 20:
		await physics_frame
	if not (a.hero.position.z < -19.05 and a.hero.position.z > -19.3):
		quit(2)
		return
	touch(0,left,false)
	await physics_frame
	if a.stick != Vector2.ZERO or a.look_id != -1 or not a.hero.is_on_floor():
		quit(3)
		return
	a.hero.position = Vector3.ZERO
	touch(3,left,true)
	drag(3,left,Vector2(0,-140))
	for tick in 5:
		await physics_frame
	check(a.sprinting and a.stamina < 100 and a.hero.velocity.length() > 7,"sprint")
	touch(3,left,false)
	for tick in 8:
		await physics_frame
	check(not a.sprinting and a.stamina == 100,"sprint release")
	await combat(a)
	if failed:
		quit(4)
		return
	current_scene.set_physics_process(false)
	current_scene.effects.stop()
	var until := Time.get_ticks_msec()+250
	while Time.get_ticks_msec() < until:
		await process_frame
	print("PASS movement, dual touch, wall, guard, strikes, roll, defeat, restart, victory, loot, armour, ring, stats, pathfinding, menus, pack, effects")
	quit()

var failed := false

func check(value, description):
	if not value:
		push_error(description)
		failed = true

func combat(a):
	check(a.bots.size() == 5,"five rivals")
	a.hero.position = Vector3.ZERO
	var target = a.bots[0]
	target.body.position = Vector3(0,0,-1.65)
	target.target = a.hero
	target.wind = 0.05
	var guard = a.hud.size-a.BUTTONS.Guard
	touch(2,guard,true)
	for i in 6:
		await physics_frame
	check(a.hp == 100 and a.stamina == 90,"guard")
	touch(2,guard,false)
	for key in ["Heavy","Cut"]:
		var button = a.hud.size-a.BUTTONS[key]
		touch(3,button,true)
		touch(3,button,false)
		for i in 46:
			await physics_frame
		if key == "Heavy":
			check(target.life == 16,"heavy damage")
	check(a.bots.size() == 4,"light elimination")
	var roll = a.hud.size-a.BUTTONS.Roll
	touch(4,roll,true)
	touch(4,roll,false)
	for i in 8:
		await physics_frame
	check(a.evasion > 0 and a.hero.position.z > 0.5,"dodge")
	for i in 30:
		await physics_frame
	a.hero.position = Vector3(2,0,0)
	a.battle.armour = 0
	a.hp = 1
	a.bots[0].body.position = a.hero.position+Vector3.FORWARD*1.7
	a.bots[0].target = a.hero
	a.bots[0].wind = 0.05
	for i in 8:
		await physics_frame
	check(a.result == "DEFEAT","defeat")
	if a.result != "DEFEAT":
		return
	touch(5,Vector2(300,200),true)
	await scene_changed
	press_button("Play")
	check(current_scene.menu.screen=="Loading" and current_scene.battle.elapsed==0,"entry holds match")
	while current_scene.menu.screen == "Loading":
		await process_frame
	var fresh = current_scene
	fresh.hero.position = Vector3.ZERO
	fresh.pivot.rotation.y = 0
	check(fresh.hp == 100 and fresh.bots.size() == 5,"restart")
	for i in 5:
		var b = fresh.bots[0]
		b.life = 10
		b.body.position = Vector3(0,0,-1.7)
		fresh.stamina = 100
		fresh.act("Cut")
		for tick in 26:
			await physics_frame
	check(fresh.result == "VICTORY","victory")
	check(fresh.battle.eliminations == 5 and fresh.battle.items.size() >= 12,"credit and drops")
	check(fresh.battle.totals != "" and fresh.battle.stats_path == "user://test-matches.cfg","offline record")
	touch(6,Vector2(300,200),true)
	await scene_changed
	press_button("Play")
	check(current_scene.menu.screen=="Loading" and current_scene.battle.elapsed==0,"entry holds match")
	while current_scene.menu.screen == "Loading":
		await process_frame
	await survival(current_scene)

func survival(a):
	var b = a.battle
	check(b.record.get_value("local","wins",0) > 0,"saved win survives restart")
	for bot in a.bots:
		bot.wait = 120
	for kind in ["Khanda","Spear","Armour","Salve"]:
		a.hp = 60
		b.drop(Vector3.ZERO,kind)
		a.hero.position = Vector3.ZERO
		await physics_frame
		await physics_frame
		if kind in ["Khanda","Spear"]:
			check(b.weapon == kind,"equip "+kind)
	press_button("Pack")
	press_button("Talwar")
	check(b.weapon == "Talwar" and b.pack.size()==3 and a.sword.scale == Vector3.ONE,"switch")
	press_button("Pack")
	press_button("Spear")
	check(b.weapon == "Spear" and a.sword.scale.z>1.5,"re-equip")
	check(a.hp == 90 and b.armour == 40,"healing and armour")
	check(b.damage(90,12) == 90 and b.armour == 28,"armour absorbs hits")
	a.hero.position = Vector3(0,0,17)
	b.elapsed = 89.99
	var victim = a.bots[0]
	victim.body.position = Vector3(0,0,-17)
	victim.life = 5
	var count = b.items.size()
	for i in 4:
		await physics_frame
	check(b.radius == 2 and a.hp == 82 and b.armour == 28,"ring bypasses armour")
	check(a.bots.size()==4 and b.eliminations==0 and b.items.size()==count+1,"zone elimination")
	b.armour = 0
	b.weapon = "Talwar"
	b.pack = ["Talwar"]
	a.hero.position = Vector3(0,0,-17)
	for i in 3:
		await physics_frame
	check(b.picked == 5,"loot fallen rival")
	b.elapsed = 0
	a.hero.position = Vector3(-6,0,-3)
	var runner = a.bots[0]
	runner.body.position = Vector3(-6,0,-11)
	runner.wait = 0
	for i in range(1,a.bots.size()):
		a.bots[i].body.position = Vector3(14,0,2*i)
	runner.think = 0
	for i in 410:
		await physics_frame
	check(runner.body.position.distance_to(a.hero.position)<2.5,"route around barricade")

	for pos in b.slots:
		check(b.grid.get_id_path(b.cell(pos),Vector2i.ZERO).size()>1,"spawn connected")
	a.hero.position = Vector3(0,0,-16)
	runner.body.position = Vector3(0,0,-26)
	runner.route_time = 0
	runner.wait = 0
	runner.wind = 0
	runner.think = 0
	for i in 370:
		await physics_frame
	check(runner.body.position.distance_to(a.hero.position)<2.5,"gate traversal")

	var duel = a.bots.slice(1,3)
	for i in 2:
		var r = duel[i]
		r.body.position = Vector3(10+i*1.5,0,0)
		r.life = 12
		r.wind = 0
		r.think = 0
		r.wait = 0
	a.bots[3].body.position = Vector3(0,0,12)
	for i in 65:
		await physics_frame
	check(a.bots.size()==2 and b.eliminations==0,"simultaneous rival trade")
	var healer = a.bots[1]
	healer.life = 20
	healer.think = 0
	b.drop(healer.body.position,"Salve")
	for i in 5:
		await physics_frame
	check(healer.life==44,"bot salve")
	healer.wait = 0
	b.elapsed = 84
	for i in 40:
		await physics_frame
	check(healer.escape and healer.body.position.z<11,"zone escape")
