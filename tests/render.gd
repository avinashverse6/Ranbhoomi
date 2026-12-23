extends SceneTree

func _initialize():
	run.call_deferred()

func run():
	change_scene_to_file(ProjectSettings.get_setting("application/run/main_scene"))
	await scene_changed
	for frame in 10:
		await RenderingServer.frame_post_draw
	var menu_image := root.get_texture().get_image()
	if menu_image.save_png("res://build/menu.png") != OK:
		quit(3)
		return
	var key := InputEventKey.new()
	key.keycode = KEY_ENTER
	key.pressed = true
	root.push_input(key,true)
	if current_scene.menu.screen != "":
		quit(4)
		return
	current_scene.hero.position = Vector3(0,0,-40)
	current_scene.model.rotation.y = PI
	current_scene.battle.pack = ["Talwar","Khanda","Bow","Gada","Katar","Axe","Spear","Dagger"]
	current_scene.battle.equip("Bow",current_scene.sword)
	current_scene.pivot.rotation.x = -0.12
	current_scene.pivot.rotation.y = PI
	for frame in 10:
		await RenderingServer.frame_post_draw
	var image := root.get_texture().get_image()
	if image == null or image.is_empty() or image.save_png("res://build/court.png") != OK:
		quit(1)
		return
	current_scene.menu.choose("Pack",current_scene)
	for frame in 3:
		await RenderingServer.frame_post_draw
	if root.get_texture().get_image().save_png("res://build/pack.png") != OK:
		quit(5)
		return
	var colors := {}
	var black := 0
	var samples := 0
	for y in range(0,image.get_height(),12):
		for x in range(0,image.get_width(),12):
			samples += 1
			if image.get_pixel(x,y).get_luminance() < 0.012:
				black += 1
			colors[image.get_pixel(x,y).to_html()] = true
	print("Rendered ",image.get_size()," with ",colors.size()," sampled colors")
	print("Near-black pixels ",black," of ",samples)
	quit(0 if colors.size() >= 15 and black < samples*0.03 else 2)
