extends "res://wind/review.gd"

func run(viewer: Node3D) -> void:
	app = viewer
	output = OS.get_cmdline_user_args()[1]
	var wind = app.wind
	wind.paused = true
	wind.seconds = 1.5
	await shot("panel")
	app.panel.hide()
	var ground := app.find_children("*", "MeshInstance3D", false, false)[-1] as MeshInstance3D
	var sky: Environment = app.find_children("*", "WorldEnvironment", false, false)[0].environment
	var background := sky.background_color
	for index in 4:
		app.change_seed(index)
		var prefix = app.current + "-"
		wind.strength = 0
		app.select(2)
		await shot(prefix+"ambos")
		for variant in 2:
			app.select(variant)
			var tag = prefix + str(app.cases[app.current].variants[variant]) + "-"
			app.reset_camera()
			await shot(tag+"frente")
			app.show_wood(true)
			await shot(tag+"madera")
			app.show_wood(false)
			for view in [["perfil",PI/2,.09],["dorso",PI,.09],["oblicua",-.77,.21],
					["abajo",.6,-.21],["copa",.1,1.42],["sombra",.55,.54]]:
				app.yaw = view[1]
				app.pitch = view[2]
				ground.visible = view[0] != "abajo"
				app.frame()
				await shot(tag+view[0])
			app.reset_camera()
			app.zoom = .44
			app.frame()
			await shot(tag+"lejos")
			app.center.y = 5.8
			app.zoom = 2.6
			app.frame()
			await shot(tag+"detalle")
			# Fondo uniforme para separar huecos, incluso en la corteza blanca.
			ground.hide()
			sky.background_color = Color.MAGENTA
			app.reset_camera()
			app.pitch = 0
			for angle in 8:
				app.yaw = angle*PI/4
				app.frame()
				await shot(tag+"mascara-"+str(angle))
			sky.background_color = background
			ground.show()
		app.reset_camera()
		wind.strength = 1.1
		wind.layers = Vector4.ZERO
		await shot(prefix+"apagado")
		wind.layers = Vector4.ONE
		wind.seconds = 1.5
		await shot(prefix+"viento")
		wind.direction_degrees = -168
		await shot(prefix+"inverso")
		wind.direction_degrees = 12
		wind.seconds = 4
		await shot(prefix+"tarde")
	if "--video" in OS.get_cmdline_user_args():
		await movie()
	app.get_tree().quit()


func movie() -> void:
	app.change_seed(0)
	app.select(2)
	var caption := Label.new()
	caption.position = Vector2(32,742)
	caption.add_theme_font_size_override("font_size", 21)
	caption.add_theme_constant_override("outline_size", 6)
	caption.add_theme_color_override("font_outline_color", Color("#152e24"))
	app.add_child(caption)
	for i in 420:
		if i == 0:
			caption.text = "Pino 5100     /     2.3.0 a la izquierda     ·     P2 a la derecha" if app.pine else "Abedul 6100     /     Actual a la izquierda     ·     Racimos a la derecha"
		if i == 120:
			app.select(1)
			caption.text = "Pino P2     /     Viento en la copa" if app.pine else "Racimos     /     Viento en la copa"
		if i == 294:
			app.zoom = 2.25
			app.center.y = 6.5
			caption.text = "Ramillas     /     Detalle"
		app.yaw = i*.006
		app.frame()
		app.wind.seconds = float(i)/30.0
		app.wind.strength = smoothstep(90.0,134.0,float(i))*1.1
		app.wind.apply()
		await app.get_tree().process_frame
		RenderingServer.force_draw(false)
		if app.get_viewport().get_texture().get_image().save_jpg(output.path_join("movie/%04d.jpg" % i),.97) != OK:
			push_error("Falló la grabación del árbol")
			app.get_tree().quit(1)
			return
