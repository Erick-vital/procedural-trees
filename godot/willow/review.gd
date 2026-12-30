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
		for variant in 2:
			app.select(variant)
			var tag = prefix + ["actual-", "cascada-"][variant]
			wind.strength = 0
			app.reset_camera()
			await shot(tag+"frente")
			app.yaw += 1.22
			app.frame()
			await shot(tag+"perfil")
			app.reset_camera()
			app.pitch = 0.72
			app.zoom = 0.67
			app.frame()
			await shot(tag+"sombra")
			app.reset_camera()
			app.zoom = 2.1
			app.center.y -= 1.85
			app.frame()
			await shot(tag+"detalle")
		app.reset_camera()
		wind.strength = 1.3
		wind.layers = Vector4.ZERO
		await shot(prefix+"apagado")
		wind.layers = Vector4.ONE
		wind.direction_degrees = -76
		wind.seconds = 1.5
		await shot(prefix+"viento")
		wind.direction_degrees = 104
		await shot(prefix+"inverso")
		wind.direction_degrees = -76
		wind.seconds = 4.0
		await shot(prefix+"tarde")
	app.change_seed(0)
	app.select(2)
	wind.strength = 0
	await shot("ambas")
	if "--video" in OS.get_cmdline_user_args():
		await movie()
	app.get_tree().quit()


func movie() -> void:
	var caption := Label.new()
	caption.position = Vector2(30, 734)
	caption.add_theme_font_size_override("font_size", 21)
	caption.add_theme_color_override("font_color", Color("#f9f8ef"))
	caption.add_theme_color_override("font_outline_color", Color("#152e24"))
	caption.add_theme_constant_override("outline_size", 6)
	app.add_child(caption)
	for i in 420:
		if i == 0:
			caption.text = "Sauce 7100     /     Actual                                      Cascada     ·     Viento progresivo"
		if i == 150:
			app.select(1)
			app.reset_camera()
			app.zoom = 1.74
			app.center.y -= 1.8
			caption.text = "Cascada     /     Detalle de las hebras"
		if i == 300:
			app.reset_camera()
			caption.text = "Sauce 7100     /     Cascada     ·     832 triángulos"
		if i >= 150:
			app.yaw += 0.0035
			app.frame()
		app.wind.seconds = float(i)*0.74/30.0
		app.wind.strength = smoothstep(24.0, 78.0, float(i))*1.18
		app.wind.apply()
		await app.get_tree().process_frame
		RenderingServer.force_draw(false)
		var image := app.get_viewport().get_texture().get_image()
		if image.save_jpg(output.path_join("movie/%04d.jpg" % i), 0.97) != OK:
			push_error("Falló la grabación del sauce")
			return
