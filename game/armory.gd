extends RefCounted

var equipped := ""
var shield: Node3D
var arrow: MeshInstance3D
var trail := 0.0

func prepare(arena):
	shield = arena.box(arena.model,Vector3(-0.51,1,-0.2),Vector3(0.6,0.76,0.11),"895531")
	arena.box(shield,Vector3(0,0,-0.075),Vector3(0.3,0.3,0.05),"ffc260").rotation.z = PI/4
	shield.visible = false
	arrow = arena.box(arena,Vector3.ZERO,Vector3(0.045,0.045,1),"ffe092")
	arrow.visible = false

func refresh(arena,dt):
	trail -= dt
	arrow.visible = trail>0
	var gear = arena.battle
	shield.visible = gear.shield
	shield.position.x = -0.12 if arena.guarding() else -0.53
	shield.position.z = -0.5 if arena.guarding() else -0.2
	if equipped == gear.weapon:
		return
	equipped = gear.weapon
	var hand = arena.sword
	for old in hand.get_children():
		old.queue_free()
	match equipped:
		"Bow":
			for s in [-1,1]:
				arena.box(hand,Vector3(0,s*0.36,-0.26),Vector3(0.075,0.8,0.08),"f7b452").rotation.x = s*0.5
			arena.box(hand,Vector3(0,0,-0.07),Vector3(0.02,1.42,0.02),"ffeacc")
		"Gada","Axe","Spear":
			arena.box(hand,Vector3(0,0,-0.54),Vector3(0.085,0.085,1.22),"a56b3d")
			var head := {"Gada":Vector3(0.4,0.4,0.4),"Axe":Vector3(0.12,0.66,0.29),"Spear":Vector3(0.18,0.2,0.29)}
			arena.box(hand,Vector3(0,0,-1.15),head[equipped],"f9d884").rotation.x = 0.45
		"Katar","Dagger":
			arena.box(hand,Vector3(0,0,-0.35),Vector3(0.095,0.17,0.72),"adf1e8")
			if equipped == "Katar":
				for s in [-1,1]:
					arena.box(hand,Vector3(0.11*s,0,-0.16),Vector3(0.05,0.1,0.46),"faba41")
		_:
			arena.blade(hand)

func loose(arena):
	# Resolve the reticle first, then check the bow line so cover stops shots.
	var cam: Camera3D = arena.get_viewport().get_camera_3d()
	var space = arena.get_world_3d().direct_space_state
	var query := PhysicsRayQueryParameters3D.create(cam.global_position,cam.global_position-cam.global_basis.z*40,3,[arena.hero.get_rid()])
	var mark = space.intersect_ray(query)
	var start: Vector3 = arena.hero.position+Vector3.UP*arena.pivot.position.y
	var endpoint: Vector3 = mark.get("position",query.to)
	var path := endpoint-start
	if path.length()<0.1:
		return
	query.from = start
	query.to = start+path.limit_length(32)+path.normalized()*0.08
	var hit = space.intersect_ray(query)
	endpoint = hit.get("position",query.to)
	if endpoint.distance_to(start)>0.02:
		arrow.position = (start+endpoint)/2
		arrow.scale.z = start.distance_to(endpoint)
		arrow.look_at(endpoint)
		trail = 0.08
		arrow.visible = true
	for bot in arena.bots:
		if bot.body == hit.get("collider"):
			arena.deal_hit(bot,39 if arena.heavy else 25)
			break
