extends SceneTree

func _initialize():
	run.call_deferred()

func run():
	Engine.set_meta("smoke_test",true)
	change_scene_to_file(ProjectSettings.get_setting("application/run/main_scene"))
	await scene_changed
	var arena = current_scene
	arena.menu.choose("Play",arena)
	for i in 6600:
		await physics_frame
		if arena.result != "":
			arena.effects.stop()
			var until := Time.get_ticks_msec()+250
			while Time.get_ticks_msec() < until:
				await process_frame
			print("Match outcome ",arena.result," at ",arena.battle.elapsed," seconds")
			quit(0 if arena.result == "DEFEAT" and arena.hp == 0 else 1)
			return
	quit(2)
