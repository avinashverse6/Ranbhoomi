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

func run():
	change_scene_to_file(ProjectSettings.get_setting("application/run/main_scene"))
	await scene_changed
	for i in 4:
		await physics_frame
	var a = current_scene
	check(a.hero.position.length() < 0.1,"spawn at center")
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
	a.hero.position = Vector3(0,0,-19)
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
	await combat(a)
	if failed:
		quit(4)
		return
	print("PASS movement, dual touch, wall, guard, strikes, roll, defeat, restart, victory")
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
	a.hp = 1
	a.bots[0].body.position = a.hero.position+Vector3.FORWARD*1.7
	a.bots[0].wind = 0.05
	for i in 8:
		await physics_frame
	check(a.result == "DEFEAT","defeat")
	touch(5,Vector2(300,200),true)
	await scene_changed
	var fresh = current_scene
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
