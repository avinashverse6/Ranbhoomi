extends RefCounted

var equipped := ""
var shield: Node3D

func prepare(arena):
	shield = arena.box(arena.model,Vector3(-0.51,1,-0.2),Vector3(0.6,0.76,0.11),"895531")
	arena.box(shield,Vector3(0,0,-0.075),Vector3(0.3,0.3,0.05),"ffc260").rotation.z = PI/4
	shield.visible = false
func refresh(arena,_dt):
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
			make_bow(arena,hand)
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
	launch(arena,arena.hero,start,endpoint,39 if arena.heavy else 25)

# Pooled, swept projectiles. Check the traversed segment even at low frame rates.
var flights := []
var released := 0

func make_bow(arena,hand):
	for side in [-1,1]:
		arena.box(hand,Vector3(0,side*0.22,-0.19),Vector3(0.056,0.49,0.052),"d5984e").rotation.x = side*0.23
		arena.box(hand,Vector3(0,side*0.54,-0.08),Vector3(0.047,0.29,0.051),"e4c47a").rotation.x = side*0.73
	arena.box(hand,Vector3(0,0,0.016),Vector3(0.014,1.28,0.014),"fff9cd")

func launch(arena,source,start: Vector3,goal: Vector3,damage: int):
	var shot = null
	for entry in flights:
		if entry.time<=0:
			shot = entry
			break
	if shot==null:
		if flights.size()>=12:
			return
		var shaft = arena.box(arena,start,Vector3(0.052,0.052,0.87),"ffc659")
		arena.box(shaft,Vector3(0,0,0.43),Vector3(0.14,0.075,0.27),"ff5324")
		shot = {"mesh":shaft}
		flights.append(shot)
	var delta := goal-start
	if delta.length()<0.1:
		shot.time = 0
		shot.mesh.hide()
		return
	shot.mesh.position = start
	shot.mesh.show()
	shot.mesh.look_at(goal)
	shot.player = source==arena.hero
	shot.exclude = source.get_rid()
	shot.velocity = delta.normalized()*(38 if shot.player else 19)
	shot.time = 0.86 if shot.player else 1.0
	shot.damage = damage
	released += 1

func step(arena,dt: float,hits: Dictionary):
	for shot in flights:
		if shot.time<=0:
			continue
		var start: Vector3 = shot.mesh.position
		var end: Vector3 = start+shot.velocity*dt
		var ray := PhysicsRayQueryParameters3D.create(start,end,3,[shot.exclude])
		var contact = arena.get_world_3d().direct_space_state.intersect_ray(ray)
		shot.mesh.position = end
		shot.time -= dt
		if not contact.is_empty():
			var body = contact.collider
			if shot.player:
				for enemy in arena.bots:
					if enemy.body == body:
						arena.deal_hit(enemy,shot.damage)
						break
			elif body is CharacterBody3D:
				hits[body] = hits.get(body,0)+1
			shot.time = 0
		if shot.time<=0:
			shot.mesh.hide()
