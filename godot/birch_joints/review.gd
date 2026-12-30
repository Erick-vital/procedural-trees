extends "res://wind/review.gd"

func run(viewer: Node3D) -> void:
	app = viewer
	output = OS.get_cmdline_user_args()[1]
	var wind = app.wind
	wind.paused = true
	wind.seconds = 1.5
	await shot("panel")
	app.panel.hide()
	for seed_index in 4:
		app.change_seed(seed_index)
		var prefix = app.current+"-"
		for variant in 2:
			var tag = prefix+str(app.cases[app.current].variants[variant])+"-"
			app.select(variant)
			wind.strength = 0
			app.set_focus(0)
			for view in [["pie",-.65,.34],["bajo",.80,.13],["lateral",1.75,.36],
					["dorso",3.0,.3],["arriba",.35,.91]]:
				app.yaw = view[1]
				app.pitch = view[2]
				app.center.y = .14 if view[0] == "arriba" else .30
				app.zoom = .75 if view[0] == "arriba" else 1.
				app.frame()
				await shot(tag+view[0])
			for i in range(1,4):
				app.set_focus(i)
				await shot(tag+"rama"+str(i))
				app.yaw += .81
				app.pitch = -.18
				app.frame()
				await shot(tag+"horquilla"+str(i))
			app.set_focus(4)
			await shot(tag+"entero")
			app.show_wood(true)
			await shot(tag+"madera")
			app.show_wood(false)
			wind.strength = 1.15
			await shot(tag+"viento")
			wind.strength = 0
		app.select(2)
		app.set_focus(0)
		await shot(prefix+"bases")
		app.set_focus(1)
		await shot(prefix+"ramas")
	app.get_tree().quit()
