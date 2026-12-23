extends SceneTree

var a
var errors := 0

func _initialize():
	run.call_deferred()

func expect(ok,what):
	if not ok:
		push_error(what)
		errors += 1

func tap(point):
	for down in [true,false]:
		var e := InputEventScreenTouch.new()
		e.index = 3
		e.position = point
		e.pressed = down
		root.push_input(e,true)

func button(key):
	tap(a.menu.controls(a.hud.size,a.battle)[key].get_center())

func run():
	Engine.set_meta("smoke_test",true)
	change_scene_to_file(ProjectSettings.get_setting("application/run/main_scene"))
	await scene_changed
	a = current_scene
	a.menu.volume = 0
	tap(Vector2(400,150))
	button("Play")
	while a.menu.screen=="Loading":
		await process_frame
	a.hero.position = Vector3.ZERO
	for i in 5:
		a.bots[i].body.position = Vector3(12,0,2*i)
		a.bots[i].wait = 120
	for kind in ["Dagger","Gada","Axe","Katar","Spear","Khanda","Shield","Bow"]:
		a.battle.drop(Vector3.ZERO,kind)
		await physics_frame
		await physics_frame
	expect(a.battle.pack.size()==8 and a.battle.shield,"kit")
	button("Pack")
	for rect in a.menu.controls(a.hud.size,a.battle).values():
		expect(Rect2(Vector2.ZERO,a.hud.size).encloses(rect),"pack fits")
	button("Bow")
	tap(a.hud.size-a.BUTTONS.Low)
	expect(a.crouched and a.hero_collider.shape.height<1.5,"low stance")
	tap(a.hud.size-a.BUTTONS.Low)
	tap(a.hud.size-a.BUTTONS.Jump)
	for i in 10:
		await physics_frame
	expect(a.hero.position.y>0.4,"jump")
	for i in 45:
		await physics_frame
	tap(a.hud.size-a.BUTTONS.Aim)
	expect(a.aiming,"aim")
	a.pivot.rotation = Vector3.ZERO
	var target = a.bots[0]
	target.body.position = Vector3(0.9,0,-9)
	for i in 4:
		await physics_frame
	expect(a.pivot.position.x>0.85,"shoulder clearance")
	tap(a.hud.size-a.BUTTONS.Cut)
	for i in 36:
		await physics_frame
	expect(target.life==35,"arrow hits")
	target.wait = 120
	a.hero.position = Vector3(-6,0,-3)
	target.body.position = Vector3(-5.1,0,-10)
	for i in 6:
		await physics_frame
	expect(a.pivot.position.x>0.85,"shoulder clearance")
	tap(a.hud.size-a.BUTTONS.Cut)
	for i in 40:
		await physics_frame
	expect(target.life==35,"stone blocks arrow")
	var archer = a.bots[2]
	a.hero.position = Vector3.ZERO
	archer.body.position = Vector3(0,0,8)
	archer.think = 0
	archer.wait = 0
	var launched = a.armory.released
	for i in 120:
		await physics_frame
	expect(a.armory.released>launched and a.hp<100,"rival projectile")
	print("Armory errors ",errors)
	quit(errors)
