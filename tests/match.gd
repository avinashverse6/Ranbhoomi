extends SceneTree

func _initialize():
	run.call_deferred()

func run():
	Engine.set_meta("smoke_test",true)
	for level in 3:
		change_scene_to_file(ProjectSettings.get_setting("application/run/main_scene"))
		await scene_changed
		var arena = current_scene
		arena.menu.difficulty = level
		arena.menu.volume = 0
		arena.menu.choose("Play",arena)
		var start := Time.get_ticks_usec()
		var ticks := 0
		for i in 6600:
			await physics_frame
			ticks += 1
			if arena.result != "":
				break
		print("Passive ",arena.menu.LEVELS[level]," ",arena.result," t=",snapped(arena.battle.elapsed,0.1)," rivals=",arena.bots.size()," us/tick=",(Time.get_ticks_usec()-start)/ticks)
		if arena.result == "" or (arena.result=="DEFEAT") != (arena.hp==0) or arena.battle.eliminations!=0:
			quit(2)
			return
	quit()
