extends SceneTree

func _initialize():
	run.call_deferred()

func run():
	Engine.set_meta("smoke_test",true)
	for count in [5,8,10]:
		Engine.set_meta("profile_count",count)
		seed(2924)
		change_scene_to_file(ProjectSettings.get_setting("application/run/main_scene"))
		await scene_changed
		var a = current_scene
		a.menu.volume = 0
		a.menu.choose("Play",a)
		var timings := PackedInt64Array()
		var prev := Time.get_ticks_usec()
		for tick in 900:
			await physics_frame
			var now := Time.get_ticks_usec()
			if tick>=60:
				timings.append(now-prev)
			prev = now
		timings.sort()
		print("HEADLESS initial=",count," final=",a.bots.size()," median_us=",timings[420]," p95_us=",timings[798]," static_MB=",snapped(OS.get_static_memory_usage()/1e6,0.1))
	quit()
