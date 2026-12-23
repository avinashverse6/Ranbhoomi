extends RefCounted

# Store node targets, never other AI dictionaries, to avoid reference cycles.
func decide(arena, bot, dt):
	var body: CharacterBody3D = bot.body
	var pos := body.position
	var battle = arena.battle
	var escape: bool = battle.outside(pos) or (battle.radius>5 and pos.distance_to(battle.ring.position)>battle.radius-1.2)
	bot.think -= dt
	if bot.think <= 0 or not is_instance_valid(bot.target) or bot.target.is_queued_for_deletion() or escape != bot.escape:
		bot.escape = escape
		bot.think = 0.55 if pos.distance_squared_to(arena.hero.position)>225 else 0.17
		var nearest = arena.hero
		var score := pos.distance_squared_to(arena.hero.position)
		if score>4 and score<225 and not sight(body,arena.hero):
			score += 64
		for other in arena.bots:
			if other.body == body:
				continue
			var d := pos.distance_squared_to(other.body.position)
			if d<score and d>4 and d<225 and not sight(body,other.body):
				d += 64
			if d < score:
				score = d
				nearest = other.body
		if bot.wind <= 0 or not is_instance_valid(bot.target) or bot.target.is_queued_for_deletion():
			if bot.target != nearest:
				bot.wind = 0.0
				bot.route_time = 0.0
			bot.target = nearest
		bot.salvage = null
		if bot.life <= 32 and score > 9 and not escape:
			var max_salvage := 81.0
			for item in battle.items:
				if item.kind == "Salve" and not battle.outside(item.marker.position) and pos.distance_squared_to(item.marker.position)<max_salvage:
					bot.salvage = item.marker
					max_salvage = pos.distance_squared_to(item.marker.position)
	var goal: Vector3 = bot.target.position
	if escape:
		goal = Vector3(0,0,battle.ring.position.z)
	elif is_instance_valid(bot.salvage) and not bot.salvage.is_queued_for_deletion():
		goal = bot.salvage.position
		if goal.distance_squared_to(pos)<2:
			for item in battle.items:
				if item.marker == bot.salvage:
					bot.life = mini(60,bot.life+24)
					battle.items.erase(item)
					item.marker.queue_free()
					bot.salvage = null
					break
	else:
		bot.salvage = null
	return goal

func sight(body,target) -> bool:
	var query := PhysicsRayQueryParameters3D.create(body.position+Vector3.UP,target.position+Vector3.UP,3,[body.get_rid()])
	return body.get_world_3d().direct_space_state.intersect_ray(query).get("collider") == target
