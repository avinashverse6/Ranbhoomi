extends Node3D

const DURATION := 90.0
const GEAR := {
	"Talwar":[2.85,21,44,1.0,"eae5cb"],
	"Khanda":[2.55,30,60,1.2,"ffba36"],
	"Spear":[3.75,18,38,0.9,"56ecbd"],
	"Bow":[32,25,39,1.45,"ff88c8"],
	"Gada":[2.35,36,68,1.48,"d68d37"],
	"Katar":[1.9,18,32,0.6,"aef7ed"],
	"Axe":[2.65,28,54,1.1,"d292ff"],
	"Dagger":[1.8,15,30,0.51,"f8ebdf"],
	"Shield":[0,0,0,0,"6481bd"],
	"Armour":[0,0,0,0,"55beff"],
	"Salve":[0,0,0,0,"fc7272"]
}
var elapsed := 0.0
var radius := 35.0
var ring := Node3D.new()
var items: Array[Dictionary] = []
var pack := ["Talwar"]
var weapon := "Talwar"
var shield := false
var armour := 0
var eliminations := 0
var picked := 0
var grid := AStarGrid2D.new()
var slots: Array[Vector3] = []
var record := ConfigFile.new()
var totals := ""
var stats_path := "user://matches.cfg"

func prepare():
	grid.region = Rect2i(-19,-44,39,64)
	grid.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES
	grid.update()
	for i in 4:
		var angle := i*PI/2
		for x in range(-8,-3):
			for z in range(-8,-5):
				grid.set_point_solid(cell(Vector3(x,0,z).rotated(Vector3.UP,angle)))
		for x in range(14,20):
			for z in range(14,20):
				grid.set_point_solid(cell(Vector3(x,0,z).rotated(Vector3.UP,angle)))
		for p in [Vector3(0,0,-14),Vector3(10,0,-11),Vector3(6,0,-10)]:
			slots.append(p.rotated(Vector3.UP,angle))
	for side in [-1,1]:
		block(Vector3(11.5*side,0,-20),Vector3(17,4,1))
		slots.append(Vector3(6*side,0,-30))
		slots.append(Vector3(3*side,0,-41))
	slots.shuffle()
	add_child(ring)
	var mesh := CylinderMesh.new()
	mesh.top_radius = 1
	mesh.bottom_radius = 1
	mesh.height = 1.5
	mesh.cap_top = false
	mesh.cap_bottom = false
	mesh.radial_segments = 64
	var material := StandardMaterial3D.new()
	material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	material.cull_mode = BaseMaterial3D.CULL_DISABLED
	material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	material.albedo_color = Color("40eaff65")
	mesh.material = material
	var wall := MeshInstance3D.new()
	wall.mesh = mesh
	ring.add_child(wall)
	ring.position = Vector3(0,0.75,-12)
	ring.scale = Vector3(radius,1,radius)
	for i in 4:
		var point := Vector3(0,0,-4).rotated(Vector3.UP,i*PI/2)
		drop(point,["Khanda","Spear","Armour","Salve"][i])
		drop(point*2.6,["Armour","Khanda","Salve","Spear"][i])
	var supplies := {"Bow":Vector3(3,0,-13),"Gada":Vector3(-12,0,1),"Katar":Vector3(12,0,3),"Axe":Vector3(-3,0,-31),"Dagger":Vector3(4,0,12),"Shield":Vector3(-3,0,-13)}
	for kind in supplies:
		drop(supplies[kind],kind)
	drop(Vector3(0,0,-38),"Bow")
	drop(Vector3(0,0,15),"Shield")
	if OS.has_feature("editor") and Engine.has_meta("smoke_test"):
		stats_path = "user://test-matches.cfg"
	record.load(stats_path)

func cell(pos: Vector3) -> Vector2i:
	return Vector2i(clampi(roundi(pos.x),-19,19),clampi(roundi(pos.z),-44,19))

func steer(bot: Dictionary, target: Vector3, dt: float) -> Vector3:
	var pos: Vector3 = bot.body.position
	bot.route_time -= dt
	if bot.route_time <= 0:
		bot.route_time = 0.32
		var path := grid.get_id_path(walkable(pos),walkable(target),true)
		bot.waypoint = target
		if path.size() > 2:
			var next := path[1]
			bot.waypoint = Vector3(next.x,0,next.y)
	var heading: Vector3 = bot.waypoint-pos
	if heading.length_squared() < 0.04:
		bot.route_time = 0.0
	return heading.slide(Vector3.UP).normalized()

func drop(point: Vector3, kind: String):
	var marker := MeshInstance3D.new()
	var mesh := BoxMesh.new()
	mesh.size = Vector3(0.5,0.5,0.5)
	var paint := StandardMaterial3D.new()
	paint.albedo_color = Color(GEAR[kind][4])
	mesh.material = paint
	marker.mesh = mesh
	marker.position = Vector3(point.x,0.54,point.z)
	marker.rotation = Vector3(0.7,0.4,0.7)
	add_child(marker)
	items.append({"marker":marker,"kind":kind})

func collect(pos: Vector3, sword: Node3D, health: int) -> int:
	for entry in items:
		if pos.distance_squared_to(entry.marker.position) > 2.25:
			continue
		match entry.kind:
			"Shield":
				if shield:
					continue
				shield = true
			"Salve":
				if health >= 100:
					continue
				health = mini(100,health+30)
			"Armour":
				if armour == 40:
					continue
				armour = 40
			_:
				if entry.kind in pack:
					continue
				pack.append(entry.kind)
				equip(entry.kind,sword)
		picked += 1
		items.erase(entry)
		entry.marker.queue_free()
		break
	return health

func damage(health: int, amount: int) -> int:
	var absorbed := mini(armour,amount)
	armour -= absorbed
	return maxi(0,health-amount+absorbed)

func outside(pos: Vector3) -> bool:
	return Vector2(pos.x,pos.z-ring.position.z).length() > radius

func advance(dt: float) -> bool:
	var previous := floori(elapsed)
	elapsed += dt
	var progress := clampf((elapsed-12)/(DURATION-12),0,1)
	radius = lerpf(35,2,progress)
	ring.position.z = lerpf(-12,0,progress)
	ring.scale = Vector3(radius,1,radius)
	return floori(elapsed) > previous

func save_result(won: bool,level: String):
	var best := maxi(eliminations,int(record.get_value("local","best",0)))
	record.set_value("local","best",best)
	record.set_value("local","seconds",int(record.get_value("local","seconds",0))+int(elapsed))
	record.set_value("local","pickups",int(record.get_value("local","pickups",0))+picked)
	record.set_value(level,"matches",int(record.get_value(level,"matches",0))+1)
	record.set_value(level,"wins",int(record.get_value(level,"wins",0))+int(won))
	var matches := int(record.get_value("local","matches",0))+1
	var wins := int(record.get_value("local","wins",0))+int(won)
	var kills := int(record.get_value("local","eliminations",0))+eliminations
	record.set_value("local","matches",matches)
	record.set_value("local","wins",wins)
	record.set_value("local","eliminations",kills)
	totals = "%d matches   /   %d wins   /   %d eliminations" % [matches,wins,kills]
	totals += "   /   Best %d KOs" % best
	if record.save(stats_path) != OK:
		totals = "Stats could not be saved"

func block(foot: Vector3,size: Vector3):
	var x_limit := size.x/2+0.38
	var z_limit := size.z/2+0.38
	for x in range(ceili(foot.x-x_limit),floori(foot.x+x_limit)+1):
		for z in range(ceili(foot.z-z_limit),floori(foot.z+z_limit)+1):
			if grid.is_in_bounds(x,z):
				grid.set_point_solid(Vector2i(x,z))

func walkable(pos: Vector3) -> Vector2i:
	var start := cell(pos)
	if not grid.is_point_solid(start):
		return start
	for offset in [Vector2i.LEFT,Vector2i.RIGHT,Vector2i.UP,Vector2i.DOWN]:
		var next: Vector2i = start+offset
		if grid.is_in_boundsv(next) and not grid.is_point_solid(next):
			return next
	return start

func equip(kind: String,sword: Node3D):
	if kind in pack:
		weapon = kind
		sword.scale = {"Talwar":Vector3.ONE,"Khanda":Vector3(1,2,0.85),"Spear":Vector3(0.65,0.65,1.8)}.get(kind,Vector3.ONE)
