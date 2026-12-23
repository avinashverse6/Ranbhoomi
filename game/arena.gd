extends Node3D

const FortArt := preload("res://game/fort_art.gd")
var menu := preload("res://game/menu.gd").new()
var effects := preload("res://game/effects.gd").new()
var costume: MeshInstance3D
var armory := preload("res://game/armory.gd").new()
var crouched := false
var aiming := false
var jump := false
var tactics := preload("res://game/rivals.gd").new()
var battle := preload("res://game/survival.gd").new()
var hero := CharacterBody3D.new()
var hero_collider := CollisionShape3D.new()
var pivot := Node3D.new()
var model := Node3D.new()
var stick := Vector2.ZERO
var origin := Vector2.ZERO
var move_id := -1
var look_id := -1
var hud := Control.new()
const Rig := preload("res://game/pose.gd")
var rig
var phase := 0.0
var paints := {}
var static_boxes := {}
var collecting := true
var land := preload("res://game/landscape.gd").new()

func box(parent, pos: Vector3, size: Vector3, tint: String, solid := false):
	var item := MeshInstance3D.new()
	var mesh := BoxMesh.new()
	mesh.size = size
	item.mesh = mesh
	if not paints.has(tint):
		var paint := StandardMaterial3D.new()
		paint.albedo_color = Color(tint)
		land.surface(paint,tint)
		paints[tint] = paint
	item.material_override = paints[tint]
	parent.add_child(item)
	item.position = pos
	if collecting:
		if not static_boxes.has(tint):
			static_boxes[tint] = []
		static_boxes[tint].append(item)
	if solid:
		var wall := StaticBody3D.new()
		var collider := CollisionShape3D.new()
		var shape := BoxShape3D.new()
		shape.size = size
		collider.shape = shape
		item.add_child(wall)
		wall.add_child(collider)
	return item

func _ready():
	var world := WorldEnvironment.new()
	var sky := Environment.new()
	sky.background_mode = Environment.BG_COLOR
	sky.background_color = Color("96d3e5")
	sky.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	sky.ambient_light_color = Color("fff1df")
	sky.ambient_light_energy = 0.58
	sky.fog_enabled = true
	sky.fog_light_color = Color("f5d9b6")
	sky.fog_density = 0.0065
	sky.fog_sky_affect = 0.24
	world.environment = sky
	add_child(world)
	var sun := DirectionalLight3D.new()
	sun.light_energy = 0.78
	add_child(sun)
	sun.rotation_degrees = Vector3(-48,-32,0)
	box(self, Vector3(0,-0.25,0), Vector3(42,0.5,42), "deb678", true)
	for i in 4:
		var side := Node3D.new()
		add_child(side)
		side.rotation.y = i * PI/2
		if i == 0:
			for sign_x in [-1,1]:
				box(side,Vector3(sign_x*11.5,2,-20),Vector3(17,4,1),"ae543b",true)
			box(side,Vector3(0,3.65,-20),Vector3(6,0.7,1),"bd6947",true)
		else:
			box(side, Vector3(0,2,-20), Vector3(41,4,1), "ae543b", true)
		box(side, Vector3(0,3.8,-20), Vector3(41,0.3,1.2), "ffcf85")
		for x in range(-18,19,3):
			box(side, Vector3(x,4.4,-20), Vector3(1.4,1,1), "bd6947")
		box(side, Vector3(17,3,-17), Vector3(5,6,5), "914430", true)
		box(side, Vector3(17,6,-17), Vector3(6,0.5,6), "ffcf85")
		box(side, Vector3(17,11,-17), Vector3(0.12,3,0.12), "523830")
		box(side, Vector3(18,12,-17), Vector3(2,1,0.08), "ff620e")
		box(side, Vector3(-6,0.8,-7), Vector3(4,1.6,2), "975338", true)
		box(side, Vector3(0,0.01,-6), Vector3(12,0.02,0.24), "fff2bc")
	FortArt.new().fort(self)
	add_child(battle)
	battle.prepare()
	FortArt.new().village(self,battle)
	land.dressing(self)
	collecting = false
	land.batch(self,static_boxes)
	hero.position = battle.slots.pop_back()
	add_child(hero)
	ground_shadow(hero)
	hero.collision_mask = 3
	var col := hero_collider
	var capsule := CapsuleShape3D.new()
	capsule.height = 1.9
	capsule.radius = 0.38
	col.shape = capsule
	hero.add_child(col)
	col.position.y = 0.95
	hero.add_child(model)
	rig = Rig.new(model)
	hero.add_child(pivot)
	pivot.position.y = 1.55
	pivot.rotation.x = -0.27
	pivot.rotation.y = atan2(hero.position.x,hero.position.z)
	model.rotation.y = pivot.rotation.y
	var boom := SpringArm3D.new()
	boom.collision_mask = 1
	boom.spring_length = 4.7
	boom.margin = 0.18
	boom.add_excluded_object(hero.get_rid())
	pivot.add_child(boom)
	boom.add_child(Camera3D.new())
	add_child(hud)
	hud.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hud.draw.connect(draw_controls)
	hud.resized.connect(hud.queue_redraw)
	hud.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	setup_match()
	armory.prepare(self)
	add_child(effects)
	menu.restore(battle)
	if not Engine.has_meta("shown_intro"):
		Engine.set_meta("shown_intro",true)
		menu.screen = "Splash"
		menu.transition = 0.65
	effects.soundtrack()
	apply_options()

func _process(dt):
	menu.tick(hud,dt)

func draw_controls():
	if menu.screen != "":
		menu.draw(hud,battle)
		if menu.screen == "Layout":
			draw_actions(true)
		return
	var center := origin if move_id >= 0 else Vector2(111,hud.size.y-104)
	hud.draw_circle(center,68,Color("16233754"))
	hud.draw_arc(center,68,0,TAU,36,Color("ffffff99"),2,true)
	hud.draw_circle(center+stick*48,25,Color("ffbb42") if sprinting else Color("fff3d9ac"))
	hud.draw_rect(Rect2(20,17,252,91),Color("101c31c0"))
	if menu.minimap:
		draw_map()
	draw_match()
	if result == "":
		menu.draw(hud,battle)

func look(delta: Vector2):
	delta *= menu.LOOK[menu.sensitivity]
	pivot.rotation.y -= delta.x*0.005
	pivot.rotation.x = clampf(pivot.rotation.x-delta.y*0.005,-1.05,0.16)

func _input(event):
	if menu.consume(event,self) or handle_action(event):
		return
	if event is InputEventScreenTouch:
		if not event.pressed or event.canceled:
			if event.index == move_id:
				move_id = -1
				pushed_far = false
				stick = Vector2.ZERO
			if event.index == look_id:
				look_id = -1
		elif event.position.x < hud.size.x/2:
			if move_id == -1:
				move_id = event.index
				origin = event.position
		elif look_id == -1:
			look_id = event.index
		hud.queue_redraw()
	elif event is InputEventScreenDrag:
		if event.index == move_id:
			stick = ((event.position-origin)/80).limit_length()
			pushed_far = event.position.distance_to(origin) > 118
			hud.queue_redraw()
		elif event.index == look_id:
			look(event.relative)
	elif event is InputEventMouseMotion and event.button_mask & MOUSE_BUTTON_MASK_LEFT:
		look(event.relative)

func _notification(what):
	if what == NOTIFICATION_APPLICATION_FOCUS_IN and is_node_ready():
		effects.music.stream_paused = false
	if what == NOTIFICATION_APPLICATION_FOCUS_OUT:
		reset_controls()
		effects.music.stream_paused = true
		menu.grabbed = ""
		menu.finger = -1
		if menu.started and result == "" and menu.screen != "Layout":
			menu.transition = 0
			menu.screen = "Pause"
		hud.queue_redraw()

func reset_controls():
	pushed_far = false
	sprinting = false
	guard_id = -1
	move_id = -1
	look_id = -1
	stick = Vector2.ZERO

func cue(key):
	effects.cue(key,menu.VOLUME[menu.volume])

func _physics_process(dt):
	if result != "" or menu.screen != "":
		return
	update_match(dt)
	var keys := Vector2(int(Input.is_key_pressed(KEY_D))-int(Input.is_key_pressed(KEY_A)),
		int(Input.is_key_pressed(KEY_S))-int(Input.is_key_pressed(KEY_W)))
	var axis := (keys+stick).limit_length()
	var motion := Vector3(axis.x,0,axis.y).rotated(Vector3.UP,pivot.rotation.y)
	if battle.weapon != "Bow":
		aiming = false
	# Shift the spring-arm origin sideways while keeping the reticle clear of the hero.
	var shoulder := Vector3.ZERO
	if battle.weapon == "Bow":
		shoulder = pivot.basis.x*0.90
		var start := hero.position+Vector3.UP*pivot.position.y
		var wall := get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(start,start+shoulder,1,[hero.get_rid()]))
		if not wall.is_empty():
			shoulder = shoulder.limit_length(maxf(0,start.distance_to(wall.position)-0.15))
	pivot.position.x = shoulder.x
	pivot.position.z = shoulder.z
	var cam := get_viewport().get_camera_3d()
	if cam:
		cam.fov = lerpf(cam.fov,48 if aiming else 75,dt*12)
	if crouched or aiming:
		motion *= 0.55
	if evasion > 0:
		motion = dash * 2.5
	elif guarding():
		motion *= 0.42
	if stamina >= 25:
		exhausted = false
	sprinting = not crouched and not aiming and (pushed_far or Input.is_key_pressed(KEY_SHIFT)) and motion.length_squared()>0.1 and not exhausted and not guarding() and recovery == 0
	if sprinting:
		stamina = maxf(0,stamina-14*dt)
		exhausted = stamina <= 0
		motion *= 1.5
	var vertical: float = hero.velocity.y-20*dt
	if jump and hero.is_on_floor() and stamina>=15 and evasion<=0:
		vertical = 5.8
		stamina -= 15
	jump = false
	hero.velocity = motion*5 + Vector3.UP*vertical
	hero.move_and_slide()
	if aiming:
		model.rotation.y = pivot.rotation.y
	elif swing == 0 and motion.length_squared() > 0.001:
		model.rotation.y = lerp_angle(model.rotation.y,atan2(-motion.x,-motion.z),minf(1,dt*15))
	phase += dt*hero.get_real_velocity().slide(Vector3.UP).length()*2.6
	rig.animate(phase,axis.length(),clampf(swing*4,0,1),guarding(),battle.weapon=="Bow",sword)
	model.rotation.z = sin(phase)*axis.length()*0.035 if swing<=0 else (swing-0.13)*0.9

var bots: Array[Dictionary] = []
var hp := 100
var sprinting := false
var exhausted := false
var pushed_far := false
var stamina := 100.0
var recovery := 0.0
var evasion := 0.0
var dash := Vector3.ZERO
var guard_id := -1
var result := ""
var sword := Node3D.new()
var swing := 0.0
var heavy := false
var hurt := 0.0
const BUTTONS = preload("res://game/menu.gd").BUTTONS

func blade(parent):
	box(parent,Vector3(0,0,-0.62),Vector3(0.09,0.15,1.24),"dceef0")
	box(parent,Vector3(0,0,-0.08),Vector3(0.12,0.46,0.1),"ffb433")

func setup_match():
	model.add_child(sword)
	sword.position = Vector3(0.47,1.02,-0.2)
	blade(sword)
	var count := 5
	if OS.has_feature("editor") and Engine.has_meta("profile_count"):
		count = clampi(Engine.get_meta("profile_count"),5,10)
	for i in count:
		var enemy := CharacterBody3D.new()
		enemy.position = battle.slots.pop_back()
		enemy.collision_layer = 2
		enemy.collision_mask = 3
		add_child(enemy)
		ground_shadow(enemy)
		var copy := hero_collider.duplicate() as CollisionShape3D
		copy.shape = hero_collider.shape.duplicate()
		enemy.add_child(copy)
		var coat = FortArt.new().outfit(enemy,false,i%3)
		var weapon := Node3D.new()
		enemy.add_child(weapon)
		weapon.position = Vector3(0.46,1,-0.2)
		var archer := i%3==2 or i==4
		if archer:
			armory.make_bow(self,weapon)
		else:
			blade(weapon)
		bots.append({"archer":archer,"firing":false,"pace":1.12 if i%3==0 else 0.98,"target":hero,"think":0.0,"escape":false,"salvage":null,"rig":Rig.new(enemy),"phase":0.0,"route_time":0.0,"waypoint":enemy.position,"body":enemy,"coat":coat,"blade":weapon,"life":60,"wait":float(i)*1.8,"wind":0.0,"flash":0.0})

func guarding():
	return (guard_id >= 0 or Input.is_key_pressed(KEY_L)) and stamina > 0 and evasion <= 0 and swing <= 0

func handle_action(event):
	if event is InputEventKey and event.pressed and not event.echo:
		if result != "" and event.keycode == KEY_R:
			get_tree().reload_current_scene()
			return true
		var action = {KEY_C:"Low",KEY_F:"Jump",KEY_E:"Aim",KEY_J:"Cut",KEY_K:"Heavy",KEY_SPACE:"Roll"}.get(event.keycode)
		if action:
			act(action)
			return true
	if event is InputEventScreenTouch:
		if not event.pressed or event.canceled:
			if event.index == guard_id:
				guard_id = -1
				return true
		elif result != "":
			get_tree().reload_current_scene()
			return true
		else:
			for key in BUTTONS:
				if key=="Aim" and battle.weapon!="Bow":
					continue
				if event.position.distance_to(menu.center(hud.size,key,BUTTONS)) <= (45 if menu.compact else 57):
					if key == "Guard":
						guard_id = event.index
					else:
						act(key)
					return true
	return false

func clear_path(body):
	var offset := Vector3.UP
	var ray := PhysicsRayQueryParameters3D.create(hero.position+offset,body.position+offset,3,[hero.get_rid()])
	return get_world_3d().direct_space_state.intersect_ray(ray).get("collider") == body

func act(action):
	if result != "":
		return
	if action == "Low":
		crouched = not crouched
		model.scale.y = 0.65 if crouched else 1.0
		hero_collider.shape.height = 1.25 if crouched else 1.9
		hero_collider.position.y = hero_collider.shape.height/2
		pivot.position.y = 1.0 if crouched else 1.55
		return
	if action == "Jump":
		jump = true
		return
	if action == "Aim":
		if battle.weapon == "Bow":
			aiming = not aiming
			if aiming and pivot.rotation.x < -0.18:
				pivot.rotation.x = -0.035
		return
	if recovery > 0 or result != "":
		return
	var cost := 34 if action == "Heavy" else 22
	if stamina < cost:
		return
	stamina -= cost
	cue("roll" if action == "Roll" else "swing")
	if action == "Roll":
		evasion = 0.29
		recovery = 0.48
		dash = Vector3(hero.velocity.x,0,hero.velocity.z).normalized()
		if dash.is_zero_approx():
			dash = pivot.basis.z.slide(Vector3.UP).normalized()
		return
	heavy = action == "Heavy"
	recovery = (0.73 if heavy else 0.36)*battle.GEAR[battle.weapon][3]
	swing = 0.32 if heavy else 0.21
	# Resolve hits on the physics tick where the blade reaches the target.
	model.rotation.y = pivot.rotation.y

func deal_hit(bot,damage):
	bot.life -= damage
	cue("hit")
	bot.flash = 0.16
	bot.wind = 0.0
	bot.wait = 0.6
	if bot.life <= 0:
		remove_rival(bot,true)

func strike():
	if battle.weapon == "Bow":
		armory.loose(self)
		if bots.is_empty():
			finish("VICTORY")
		return
	for bot in bots.duplicate():
		var enemy = bot.body
		var offset: Vector3 = enemy.position-hero.position
		if offset.length() > battle.GEAR[battle.weapon][0] or offset.normalized().dot(-model.basis.z) < 0.18 or not clear_path(enemy):
			continue
		deal_hit(bot,battle.GEAR[battle.weapon][2 if heavy else 1])
	if bots.is_empty():
		finish("VICTORY")

func remove_rival(bot, credited):
	if credited:
		battle.eliminations += 1
	battle.drop(bot.body.position,["Salve","Armour","Khanda","Spear"].pick_random())
	bots.erase(bot)
	bot.body.queue_free()

func finish(outcome):
	if result == "":
		result = outcome
		battle.save_result(result == "VICTORY",menu.LEVELS[menu.difficulty])
		effects.set_music(0)
		hud.queue_redraw()

func update_match(dt):
	if swing <= 0 and not menu.pending.is_empty():
		battle.equip(menu.pending,sword)
		menu.pending = ""
	var before_pickup := battle.picked
	if swing <= 0:
		hp = battle.collect(hero.position,sword,hp)
	if before_pickup != battle.picked:
		cue("pickup")
	armory.refresh(self,dt)
	if battle.advance(dt):
		if battle.outside(hero.position):
			hp = maxi(0,hp-8)
			hurt = 0.35
			if hp == 0:
				finish("DEFEAT")
				return
		for rival in bots.duplicate():
			if battle.outside(rival.body.position):
				rival.life -= 8
				if rival.life <= 0:
					remove_rival(rival,false)
		if bots.is_empty():
			finish("VICTORY")
			return
	recovery = maxf(recovery-dt,0)
	evasion = maxf(evasion-dt,0)
	hurt = maxf(hurt-dt,0)
	if swing > 0:
		var before := swing
		swing = maxf(swing-dt,0)
		if before > 0.13 and swing <= 0.13:
			strike()
	sword.rotation.y = (0.13-swing)*9 if swing > 0 else (1.25 if guarding() else -0.18)
	model.rotation.x = -TAU*evasion/0.29
	model.position.y = 0.95*(1-cos(model.rotation.x))
	if recovery == 0 and not guarding() and not sprinting:
		stamina = minf(100,stamina+dt*25)
	var hits := {}
	armory.step(self,dt,hits)
	for bot in bots:
		var body: CharacterBody3D = bot.body
		var goal: Vector3 = tactics.decide(self,bot,dt)
		var gap := goal-body.position
		var distance := gap.length()
		var direction := gap.normalized()
		body.rotation.y = atan2(-gap.x,-gap.z)
		bot.wait = maxf(0,bot.wait-dt)
		bot.flash = maxf(0,bot.flash-dt)
		bot.coat.rotation.x = -bot.flash*0.7
		var speed := 0.0
		if bot.wind > 0:
			bot.wind = maxf(0,bot.wind-dt)
			if bot.wind == 0:
				bot.wait = 1.4
				if bot.firing and not bot.escape and tactics.sight(body,bot.target):
					armory.launch(self,body,body.position+Vector3.UP*1.34,bot.target.position+Vector3.UP*1.06,17)
					bot.wait = 2.1
				elif not bot.escape and body.position.distance_to(bot.target.position)<2.45 and tactics.sight(body,bot.target):
					hits[bot.target] = hits.get(bot.target,0)+1
		elif bot.wait <= 0 or bot.escape:
			bot.firing = bot.archer and distance>=1.95 and distance<15
			if bot.firing and not bot.escape and bot.salvage==null and tactics.sight(body,bot.target):
				bot.wind = [1.27,1.04,0.83][menu.difficulty]
			elif not bot.escape and bot.salvage == null and distance < 1.95 and tactics.sight(body,bot.target):
				bot.wind = [0.85,0.62,0.48][menu.difficulty]
			else:
				speed = 3.1 if bot.escape else [1.8,2.2,2.65][menu.difficulty]*bot.pace
				direction = tactics.separate(bot,bots,battle.steer(bot,goal,dt))
				if direction.length_squared() > 0.01:
					body.rotation.y = atan2(-direction.x,-direction.z)
		var raised := clampf(bot.wind*5,0,1)
		bot.blade.rotation.x = 0 if bot.archer else lerp_angle(bot.blade.rotation.x,raised*1.5-0.25,dt*16)
		bot.blade.rotation.y = -0.5*raised+maxf(0,bot.wait-1.18)*3 if bot.wait<=1.4 else 0.0
		body.velocity = direction*speed + Vector3.DOWN
		body.move_and_slide()
		if speed > 0 and body.get_real_velocity().slide(Vector3.UP).length_squared() < 0.04:
			bot.route_time = minf(bot.route_time,0.08)
		var stride := body.get_real_velocity().slide(Vector3.UP).length()
		bot.phase += stride*dt*3.8
		bot.rig.animate(bot.phase,minf(stride*0.4,1),raised,false,bot.archer,bot.blade)
		bot.coat.position.y = absf(sin(bot.phase))*minf(stride*0.025,0.055)
	# Resolve the entire tick before removing anyone. A simultaneous trade is legal.
	for rival in bots.duplicate():
		if hits.has(rival.body):
			rival.life -= hits[rival.body]*17
			rival.flash = 0.16
			if rival.life <= 0:
				remove_rival(rival,false)
	if hits.has(hero) and evasion == 0 and hurt == 0:
		var cost := 4 if battle.shield else 10
		if guarding() and stamina >= cost:
			cue("guard")
			stamina -= cost
		else:
			cue("hit")
			hp = battle.damage(hp,[8,12,16][menu.difficulty])
			hurt = 0.5
	if hp == 0:
		finish("DEFEAT")
	elif bots.is_empty():
		finish("VICTORY")
	hud.queue_redraw()

func draw_match():
	var font := ThemeDB.fallback_font
	if hurt > 0:
		hud.draw_rect(Rect2(Vector2.ZERO,hud.size),Color(1,0,0,hurt*0.36))
	for i in 2:
		var y := 30+i*25
		var value := hp if i==0 else int(stamina)
		var tint := Color("65efb0" if i==0 else "ffd071")
		hud.draw_string(font,Vector2(30,y+11),"HP" if i==0 else "STA",HORIZONTAL_ALIGNMENT_LEFT,-1,15,tint)
		hud.draw_rect(Rect2(71,y,145,10),Color("112233"))
		hud.draw_rect(Rect2(71,y,1.45*value,10),tint)
		hud.draw_string(font,Vector2(219,y+11),str(value),HORIZONTAL_ALIGNMENT_RIGHT,40,16)
	var left := maxi(0,ceili(battle.DURATION-battle.elapsed))
	var info := "%d alive    ·    %d KOs    ·    %02d:%02d" % [bots.size()+int(hp>0),battle.eliminations,left/60,left%60]
	hud.draw_rect(Rect2(hud.size.x/2-154,18,308,40),Color("101c31c0"))
	hud.draw_string(font,Vector2(0,45),info,HORIZONTAL_ALIGNMENT_CENTER,hud.size.x,20)
	hud.draw_string(font,Vector2(30,95),"%s    /    Armour %d" % [battle.weapon,battle.armour],HORIZONTAL_ALIGNMENT_LEFT,-1,18,Color("ffdfa8"))
	var offset := Vector3(0,0,battle.ring.position.z)-hero.position.slide(Vector3.UP)
	if battle.outside(hero.position):
		var bearing := atan2(offset.x,-offset.z)+pivot.rotation.y
		var direction := Vector2(sin(bearing),-cos(bearing))
		var tip := hud.size/2+direction*85
		var side := direction.orthogonal()*9
		hud.draw_colored_polygon(PackedVector2Array([tip+direction*13,tip-direction*10+side,tip-direction*10-side]),Color("72ffff"))
		hud.draw_rect(Rect2(hud.size.x/2-143,66,286,36),Color("902e1cea"))
		hud.draw_string(font,Vector2(0,91),"RETURN TO RING   %d m" % ceili(offset.length()-battle.radius),HORIZONTAL_ALIGNMENT_CENTER,hud.size.x,19)
	elif battle.elapsed>=12 and left>0:
		hud.draw_string(font,Vector2(0,79),"RING CLOSING",HORIZONTAL_ALIGNMENT_CENTER,hud.size.x,15,Color("153041"))
	if battle.weapon == "Bow":
		hud.draw_circle(hud.size/2,9,Color.WHITE,false,2)
		hud.draw_circle(hud.size/2,2,Color("ff8541"))
	draw_actions(false)
	if result != "":
		hud.draw_rect(Rect2(Vector2.ZERO,hud.size),Color("121932bc"))
		hud.draw_string(font,Vector2(0,hud.size.y/2),result,HORIZONTAL_ALIGNMENT_CENTER,hud.size.x,56)
		hud.draw_string(font,Vector2(0,hud.size.y/2+130),"Tap or press R for match setup",HORIZONTAL_ALIGNMENT_CENTER,hud.size.x,24)
		var summary := "%ds survived    /    %d eliminations    /    %d pickups" % [int(battle.elapsed),battle.eliminations,battle.picked]
		hud.draw_string(font,Vector2(0,hud.size.y/2+42),summary,HORIZONTAL_ALIGNMENT_CENTER,hud.size.x,23)
		hud.draw_string(font,Vector2(0,hud.size.y/2+80),battle.totals,HORIZONTAL_ALIGNMENT_CENTER,hud.size.x,19)

func ground_shadow(actor: Node3D):
	var spot := MeshInstance3D.new()
	var disk := CylinderMesh.new()
	disk.top_radius = 0.46
	disk.bottom_radius = 0.46
	disk.height = 0.005
	disk.radial_segments = 12
	var shade := StandardMaterial3D.new()
	shade.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	shade.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	shade.albedo_color = Color("39202b68")
	disk.material = shade
	spot.mesh = disk
	spot.position.y = 0.033
	actor.add_child(spot)

func apply_options():
	# Resolution affects 3D only, leaving text at viewport resolution.
	var viewport := get_viewport()
	viewport.scaling_3d_scale = [0.6,0.75,0.9,1.0][menu.quality]
	Engine.max_fps = [30,30,45,60][menu.quality]
	effects.set_music(menu.VOLUME[menu.music])
	if costume != null:
		costume.hide()
		costume.queue_free()
	costume = FortArt.new().outfit(model,true,menu.warrior)

func map_point(p: Vector3) -> Vector2:
	return Vector2(95+p.x*1.8,194+(p.z+12)*1.8)

func draw_map():
	hud.draw_rect(Rect2(20,118,150,152),Color("0e2339a8"))
	var center := map_point(hero.position)
	hud.draw_rect(Rect2(map_point(Vector3(-19,0,-44)),Vector2(69,114)),Color("657454"))
	hud.draw_rect(Rect2(map_point(Vector3(-19,0,-19)),Vector2(69,69)),Color("966341"))
	hud.draw_line(map_point(Vector3(-18,0,-36)),map_point(Vector3(18,0,-36)),Color("53bebe"),3)
	for side in [-1,1]:
		hud.draw_line(map_point(Vector3(side*19,0,-20)),map_point(Vector3(side*3,0,-20)),Color("f6ce91"),3)
	hud.draw_arc(map_point(battle.ring.position),battle.radius*1.8,0,TAU,48,Color("6cffff"),2)
	for enemy in bots:
		if enemy.body.position.distance_squared_to(hero.position)<144:
			hud.draw_circle(map_point(enemy.body.position),3,Color("ff6347"))
	var face := Vector2(-sin(pivot.rotation.y),-cos(pivot.rotation.y))
	hud.draw_line(center,center+face*12,Color.WHITE,3)
	hud.draw_circle(center,4,Color("fff7ce"))
	hud.draw_string(ThemeDB.fallback_font,Vector2(29,140),"N",HORIZONTAL_ALIGNMENT_LEFT,-1,16)

func draw_symbol(p: Vector2,key: String):
	var ink := Color("fff3d0")
	match key:
		"Guard":
			hud.draw_polyline(PackedVector2Array([p+Vector2(-8,-7),p+Vector2(8,-7),p+Vector2(6,3),p+Vector2(0,8),p+Vector2(-6,3),p+Vector2(-8,-7)]),ink,2,true)
		"Aim":
			hud.draw_circle(p,7,ink,false,2,true)
			hud.draw_circle(p,1.8,ink)
		"Roll":
			hud.draw_arc(p,7,-0.65,4.6,20,ink,2,true)
			hud.draw_line(p+Vector2(5,-5),p+Vector2(5,1),ink,2)
		"Jump","Low":
			var v := 1 if key=="Low" else -1
			hud.draw_polyline(PackedVector2Array([p+Vector2(-8,-3*v),p+Vector2(0,5*v),p+Vector2(8,-3*v)]),ink,2.5,true)
		_:
			hud.draw_line(p+Vector2(-8,8),p+Vector2(8,-8),ink,3,true)
			hud.draw_line(p+Vector2(-8,-1),p+Vector2(1,8),ink,2,true)
			if key=="Heavy":
				hud.draw_line(p+Vector2(-8,-8),p+Vector2(8,8),ink,3,true)

func draw_actions(editing):
	var font := ThemeDB.fallback_font
	for key in BUTTONS:
		if not editing and key == "Aim" and battle.weapon != "Bow":
			continue
		var pos: Vector2 = menu.center(hud.size,key,BUTTONS)
		var radius := 30 if menu.compact else 37
		var active: bool = (key=="Guard" and guarding()) or (key=="Aim" and aiming) or (key=="Low" and crouched)
		hud.draw_circle(pos,radius,Color("10203488") if not active else Color("117069c8"))
		hud.draw_arc(pos,radius,0,TAU,36,Color("fff1c7e0") if key=="Cut" else Color("ffffff98"),1.6,true)
		if key=="Cut" and recovery>0:
			hud.draw_arc(pos,radius+4,-PI/2,TAU*minf(1,recovery)-PI/2,24,Color("ffb944"),3,true)
		var caption = "Fire" if key=="Cut" and battle.weapon=="Bow" else ("Stand" if key=="Low" and crouched else key)
		draw_symbol(pos+Vector2(0,-9),key)
		hud.draw_string(font,pos+Vector2(-52,17),caption,HORIZONTAL_ALIGNMENT_CENTER,104,14 if menu.compact else 16)
