extends SceneTree

func _initialize():
	run.call_deferred()

func run():
	Engine.set_meta("smoke_test",true)
	change_scene_to_file(ProjectSettings.get_setting("application/run/main_scene"))
	await scene_changed
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png("res://build/intro.png")
	while current_scene.menu.screen=="Splash":
		await RenderingServer.frame_post_draw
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
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png("res://build/entry.png")
	while current_scene.menu.screen=="Loading":
		await RenderingServer.frame_post_draw
	if current_scene.menu.screen != "":
		quit(4)
		return
	current_scene.hero.position = Vector3(0,0,-40)
	current_scene.model.rotation.y = PI
	current_scene.battle.pack = ["Talwar","Khanda","Bow","Gada","Katar","Axe","Spear","Dagger"]
	current_scene.battle.equip("Bow",current_scene.sword)
	current_scene.pivot.rotation.x = -0.12
	current_scene.pivot.rotation.y = PI
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png("res://build/intro.png")
	while current_scene.menu.screen=="Splash":
		await RenderingServer.frame_post_draw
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
	# The staged camera is deterministic. OS window size is distinct from HUD units.
	current_scene.set_physics_process(false)
	current_scene.menu.choose("Resume",current_scene)
	current_scene.hero.position = Vector3(0,0,-39)
	current_scene.pivot.rotation = Vector3(-0.14,PI,0)
	current_scene.model.rotation.y = PI
	for i in current_scene.bots.size():
		current_scene.bots[i].body.position = Vector3(6+i,0,-25)
	var actor = current_scene.bots[2]
	actor.body.position = Vector3(1.8,0,-36.4)
	actor.body.rotation.y = 0
	current_scene.hud.queue_redraw()
	var sizes := [Vector2i(854,480),Vector2i(960,540),Vector2i(1280,720),Vector2i(1600,720)]
	for preset in 4:
		root.size = sizes[preset]
		current_scene.menu.quality = preset
		current_scene.apply_options()
		for i in 5:
			await RenderingServer.frame_post_draw
		var elapsed := Time.get_ticks_usec()
		for i in 12:
			await RenderingServer.frame_post_draw
		var interval := (Time.get_ticks_usec()-elapsed)/12000.0
		var shot := root.get_texture().get_image()
		if shot.save_png("res://build/preset%d.png" % preset) != OK or shot.get_size()!=sizes[preset]:
			quit(8)
			return
		var v := Viewport.RENDER_INFO_TYPE_VISIBLE
		var draws := root.get_render_info(v,Viewport.RENDER_INFO_DRAW_CALLS_IN_FRAME)
		var primitives := root.get_render_info(v,Viewport.RENDER_INFO_PRIMITIVES_IN_FRAME)
		print("BUDGET preset=",preset," size=",shot.get_size()," scale=",root.scaling_3d_scale," draws=",draws," primitives=",primitives," capped_ms=",snapped(interval,0.1))
		for screen in ["Start","Pause","Pack",""]:
			current_scene.menu.screen = screen
			var buttons = current_scene.menu.controls(current_scene.hud.size,current_scene.battle)
			for rect in buttons.values():
				if not Rect2(Vector2.ZERO,current_scene.hud.size).encloses(rect):
					quit(9)
					return
		for point in current_scene.BUTTONS.values():
			if not Rect2(Vector2.ZERO,current_scene.hud.size).grow(-57).has_point(current_scene.hud.size-point):
				quit(10)
				return
		# Use window pixels so the viewport must convert each touch back to HUD coordinates.
		var a = current_scene
		a.menu.diagnostics = true
		tap_button("Pause")
		if a.menu.screen != "Pause":
			quit(12)
			return
		tap_button("Layout")
		var old: Vector2 = a.hud.size-a.BUTTONS.Guard
		var dest := old-Vector2(90,138)
		touch(old,true)
		var drag := InputEventScreenDrag.new()
		drag.position = root.get_final_transform()*dest
		root.push_input(drag,false)
		touch(dest,false)
		await RenderingServer.frame_post_draw
		if a.menu.screen!="Layout" or a.menu.center(a.hud.size,"Guard",a.BUTTONS).distance_to(dest)>1:
			quit(13)
			return
		if preset == 0:
			root.get_texture().get_image().save_png("res://build/layout.png")
		tap_button("Done")
		tap_button("Resume")
		touch(dest,true)
		if a.guard_id != 0:
			quit(14)
			return
		touch(dest,false)
		tap_button("Pause")
		tap_button("Layout")
		tap_button("Reset")
		tap_button("Done")
		tap_button("Resume")
		if a.guard_id != -1 or not a.menu.offsets.is_empty() or a.menu.screen != "":
			quit(15)
			return
		print("Layout touch passed ",sizes[preset])
	current_scene.pivot.rotation = Vector3(-0.075,0,0)
	current_scene.hero.position = Vector3(0,0,-39)
	current_scene.model.rotation.y = 0
	# Inspect the face and cloth in a close three-quarter view.
	var cam := Camera3D.new()
	current_scene.add_child(cam)
	cam.position = current_scene.hero.position+Vector3(-0.65,1.53,-1.69)
	cam.look_at(current_scene.hero.position+Vector3.UP*1.29)
	cam.fov = 57
	cam.current = true
	current_scene.hud.hide()
	for i in 5:
		await RenderingServer.frame_post_draw
	if root.get_texture().get_image().save_png("res://build/portrait.png") != OK:
		quit(11)
		return
	print("BUDGET hero_triangles=",triangles(current_scene.model)," rival_triangles=",triangles(actor.body)," scene_triangles=",triangles(current_scene)," generated_tiles=",current_scene.land.tiles.size())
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

func triangles(node: Node) -> int:
	var total := 0
	if node is MeshInstance3D:
		for surface in node.mesh.get_surface_count():
			var data = node.mesh.surface_get_arrays(surface)
			var indices = data[Mesh.ARRAY_INDEX]
			total += (indices.size() if indices != null else data[Mesh.ARRAY_VERTEX].size())/3
	for child in node.get_children():
		total += triangles(child)
	return total

func touch(pos,down):
	var event := InputEventScreenTouch.new()
	event.position = root.get_final_transform()*pos
	event.pressed = down
	root.push_input(event,false)

func tap_button(key):
	var a = current_scene
	var buttons = a.menu.controls(a.hud.size,a.battle)
	if buttons.has(key):
		var pos = buttons[key].get_center()
		touch(pos,true)
		touch(pos,false)
