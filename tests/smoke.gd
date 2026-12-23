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
	a.hero.position.z = -19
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
	print("PASS dual touch, collision and release")
	quit()
