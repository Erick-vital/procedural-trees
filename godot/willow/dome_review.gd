extends "res://wind/review.gd"

func run(viewer: Node3D) -> void:
	app = viewer
	output = OS.get_cmdline_user_args()[1]
	var wind = app.wind
	wind.paused = true
	wind.seconds = 1.5
	await shot("panel")
	app.panel.hide()
	for index in 4:
		app.change_seed(index)
		var prefix = app.current + "-"
		wind.strength = 0
		for variant in 2:
			app.select(variant)
			var tag = prefix + ["actual-", "boveda-"][variant]
			app.reset_camera()
			await shot(tag+"frente")
			app.show_wood(true)
			await shot(tag+"madera")
			app.show_wood(false)
			app.yaw = PI/2
			app.frame()
			await shot(tag+"perfil")
			app.yaw = PI
			app.pitch = 0.06
			app.frame()
			await shot(tag+"dorso")
			app.yaw = 0.65
			app.pitch = 1.4
			app.zoom = 0.75
			app.frame()
			await shot(tag+"copa")
			app.pitch = 0.54
			app.frame()
			await shot(tag+"sombra")
		app.reset_camera()
		wind.strength = 1.25
		wind.layers = Vector4.ZERO
		await shot(prefix+"apagado")
		wind.layers = Vector4.ONE
		wind.seconds = 1.5
		await shot(prefix+"viento")
		wind.direction_degrees = -168
		await shot(prefix+"inverso")
		wind.direction_degrees = 12
		wind.seconds = 4.0
		await shot(prefix+"tarde")
		app.zoom = 2.0
		app.center.y = 3.1
		app.frame()
		await shot(prefix+"detalle")
	app.change_seed(0)
	app.select(2)
	wind.strength = 0
	await shot("ambos")
	app.show_wood(true)
	await shot("esqueletos")
	app.show_wood(false)
	if "--video" in OS.get_cmdline_user_args():
		await movie()
	app.get_tree().quit()


func movie() -> void:
	var caption := Label.new()
	caption.position = Vector2(34, 738)
	caption.add_theme_font_size_override("font_size", 21)
	caption.add_theme_color_override("font_color", Color("#f9f8ef"))
	caption.add_theme_color_override("font_outline_color", Color("#152e24"))
	caption.add_theme_constant_override("outline_size", 6)
	app.add_child(caption)
	for i in 420:
		if i == 0:
			app.show_wood(true)
			caption.text = "Sauce 7100     /     Actual a la izquierda     ·     Bóveda a la derecha"
		if i == 75:
			app.show_wood(false)
		if i == 150:
			app.select(1)
			app.reset_camera()
			app.yaw = -0.42
			caption.text = "Bóveda    /    Viento sobre la copa"
		if i == 315:
			app.reset_camera()
			app.zoom = 1.85
			app.center.y = 3.15
			app.yaw = 0.24
			caption.text = "Cascada    /    Detalle de las cortinas"
		app.yaw += 0.005 if i < 315 else 0.002
		app.frame()
		app.wind.seconds = float(i)*0.74/30.0
		app.wind.strength = smoothstep(106.0, 160.0, float(i))*1.2
		app.wind.apply()
		await app.get_tree().process_frame
		RenderingServer.force_draw(false)
		var image := app.get_viewport().get_texture().get_image()
		if image.save_jpg(output.path_join("movie/%04d.jpg" % i), 0.97) != OK:
			push_error("Falló la grabación del sauce")
			return
