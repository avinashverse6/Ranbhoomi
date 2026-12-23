extends Node3D

var hero := CharacterBody3D.new()
var pivot := Node3D.new()
var model := Node3D.new()
var stick := Vector2.ZERO
var origin := Vector2.ZERO
var move_id := -1
var look_id := -1
var hud := Control.new()
var legs := []
var phase := 0.0
var paints := {}

func box(parent, pos: Vector3, size: Vector3, tint: String, solid := false):
	var item := MeshInstance3D.new()
	var mesh := BoxMesh.new()
	mesh.size = size
	item.mesh = mesh
	if not paints.has(tint):
		var paint := StandardMaterial3D.new()
		paint.albedo_color = Color(tint)
		paints[tint] = paint
	item.material_override = paints[tint]
	parent.add_child(item)
	item.position = pos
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
	var sun := DirectionalLight3D.new()
	add_child(sun)
	sun.rotation_degrees = Vector3(-48,-32,0)
	box(self, Vector3(0,-0.25,0), Vector3(42,0.5,42), "deb678", true)
	for i in 4:
		var side := Node3D.new()
		add_child(side)
		side.rotation.y = i * PI/2
		box(side, Vector3(0,2,-20), Vector3(41,4,1), "ae543b", true)
		box(side, Vector3(0,3.8,-20), Vector3(41,0.3,1.2), "ffcf85")
		for x in range(-18,19,3):
			box(side, Vector3(x,4.4,-20), Vector3(1.4,1,1), "bd6947")
		box(side, Vector3(17,3,-17), Vector3(5,6,5), "914430", true)
		box(side, Vector3(17,6,-17), Vector3(6,0.5,6), "ffcf85")
		box(side, Vector3(17,7.6,-17), Vector3(0.12,3,0.12), "523830")
		box(side, Vector3(18,8.5,-17), Vector3(2,1,0.08), "ff620e")
		box(side, Vector3(-6,0.8,-7), Vector3(4,1.6,2), "975338", true)
		box(side, Vector3(0,0.01,-6), Vector3(12,0.02,0.24), "fff2bc")
	add_child(hero)
	var col := CollisionShape3D.new()
	var capsule := CapsuleShape3D.new()
	capsule.height = 1.9
	capsule.radius = 0.38
	col.shape = capsule
	hero.add_child(col)
	col.position.y = 0.95
	hero.add_child(model)
	box(model, Vector3(0,1.07,0), Vector3(0.62,0.82,0.4), "205067")
	box(model, Vector3(0,0.93,0), Vector3(0.66,0.13,0.44), "ffc14c")
	box(model, Vector3(0,1.62,0), Vector3(0.4,0.4,0.4), "985534")
	box(model, Vector3(0,1.84,0), Vector3(0.53,0.23,0.53), "f96216")
	for s in [-1,1]:
		legs.append(box(model, Vector3(0.16*s,0.35,0), Vector3(0.26,0.7,0.32), "342842"))
		box(model, Vector3(0.42*s,1.15,0), Vector3(0.2,0.63,0.28), "985534")
	hero.add_child(pivot)
	pivot.position.y = 1.55
	pivot.rotation.x = -0.27
	var boom := SpringArm3D.new()
	boom.spring_length = 5
	boom.add_excluded_object(hero.get_rid())
	pivot.add_child(boom)
	boom.add_child(Camera3D.new())
	add_child(hud)
	hud.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hud.draw.connect(draw_controls)
	hud.resized.connect(hud.queue_redraw)
	hud.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)

func draw_controls():
	var center := origin if move_id >= 0 else Vector2(135,hud.size.y-130)
	hud.draw_circle(center,82,Color("17263e80"))
	hud.draw_circle(center+stick*62,32,Color("ffdd99cf"))
	hud.draw_string(ThemeDB.fallback_font,Vector2(32,48),"RANBHOOMI   /   TRAINING COURT",HORIZONTAL_ALIGNMENT_LEFT,-1,23,Color("282335"))
	hud.draw_string(ThemeDB.fallback_font,hud.size-Vector2(300,50),"SWIPE OR DRAG TO LOOK",HORIZONTAL_ALIGNMENT_LEFT,-1,19,Color("282335"))

func look(delta: Vector2):
	pivot.rotation.y -= delta.x*0.005
	pivot.rotation.x = clampf(pivot.rotation.x-delta.y*0.005,-1.05,0.16)

func _input(event):
	if event is InputEventScreenTouch:
		if not event.pressed or event.canceled:
			if event.index == move_id:
				move_id = -1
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
			hud.queue_redraw()
		elif event.index == look_id:
			look(event.relative)
	elif event is InputEventMouseMotion and event.button_mask & MOUSE_BUTTON_MASK_LEFT:
		look(event.relative)

func _notification(what):
	if what == NOTIFICATION_APPLICATION_FOCUS_OUT:
		move_id = -1
		look_id = -1
		stick = Vector2.ZERO
		hud.queue_redraw()

func _physics_process(dt):
	var keys := Vector2(int(Input.is_key_pressed(KEY_D))-int(Input.is_key_pressed(KEY_A)),
		int(Input.is_key_pressed(KEY_S))-int(Input.is_key_pressed(KEY_W)))
	var axis := (keys+stick).limit_length()
	var motion := Vector3(axis.x,0,axis.y).rotated(Vector3.UP,pivot.rotation.y)
	hero.velocity = motion*5 + Vector3.UP*(minf(hero.velocity.y,0)-20*dt)
	hero.move_and_slide()
	if motion.length_squared() > 0.001:
		model.rotation.y = lerp_angle(model.rotation.y,atan2(-motion.x,-motion.z),minf(1,dt*15))
	phase += dt*12
	legs[0].rotation.x = sin(phase)*axis.length()*0.55
	legs[1].rotation.x = -legs[0].rotation.x
