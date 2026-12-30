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
		for variant in app.variants.size():
			app.select(variant)
			app.reset_camera()
			var tag: String = app.current + "-" + app.variants[variant] + "-"
			wind.strength = 0.0
			await shot(tag+"frente")
			app.show_wood(true)
			await shot(tag+"madera")
			app.show_wood(false)
			app.yaw = PI/2
			app.frame()
			await shot(tag+"perfil")
			app.yaw = PI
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
			app.zoom = 2.25
			app.center.y = 3.25
			app.frame()
			await shot(tag+"cerca")
			app.reset_camera()
			wind.strength = 1.25
			wind.layers = Vector4.ZERO
			await shot(tag+"apagado")
			wind.layers = Vector4.ONE
			wind.seconds = 1.5
			await shot(tag+"viento")
			wind.direction_degrees = -168
			await shot(tag+"inverso")
			wind.direction_degrees = 12
			wind.seconds = 4.0
			await shot(tag+"tarde")
			if app.openings:
				await visibility(variant, tag)
	app.change_seed(0)
	wind.strength = 0
	for i in 3:
		app.select((4 if app.openings else 3)+i)
		var labels := ["anterior","detalle","calidades"] if app.openings else ["calidades","anterior","detalle"]
		await shot(labels[i])
	if "--video" in OS.get_cmdline_user_args():
		await movie()
	app.get_tree().quit()


func visibility(variant: int, tag: String) -> void:
	app.wind.strength = 0
	var tree: MeshInstance3D = app.trees[variant]
	for i in 2:
		var mask := ShaderMaterial.new()
		mask.shader = preload("res://willow/visibility.gdshader")
		mask.set_shader_parameter("foliage", i == 1)
		mask.set_shader_parameter("atlas", tree.mesh.surface_get_material(i).get_shader_parameter("atlas"))
		tree.set_surface_override_material(i, mask)
	for i in 12:
		app.yaw = TAU*i/12.0
		app.frame()
		await shot(tag+"mask-%02d" % i)
	for i in 2:
		tree.set_surface_override_material(i, null)
	app.reset_camera()


func movie() -> void:
	var caption := Label.new()
	caption.position = Vector2(34, 738)
	caption.add_theme_font_size_override("font_size", 21)
	caption.add_theme_color_override("font_color", Color("#f9f8ef"))
	caption.add_theme_color_override("font_outline_color", Color("#152e24"))
	caption.add_theme_constant_override("outline_size", 6)
	app.add_child(caption)
	for i in 420:
		if app.openings:
			if i == 0 or i == 140:
				app.select(4 if i == 0 else 5)
				app.reset_camera()
				app.yaw = 0.65
				var quality := "Optimizado" if i == 0 else "Detalle"
				caption.text = quality + "    /    Sauce 7100      ·      S4 izquierda      /      S5 derecha"
			if i == 280:
				app.select(3)
				app.reset_camera()
				app.zoom = 1.6
				app.center.y = 3.65
				app.yaw = 1.1
				caption.text = "S5     /     Detalle    ·    Claros entre las cortinas"
			app.yaw += 0.011 if i < 280 else 0.005
			app.wind.seconds = float(i % 140)*0.74/30.0
			app.wind.strength = smoothstep(36.0, 80.0, float(i % 140))*1.2
		else:
			if i == 0:
				app.select(4)
				caption.text = "Sauce 7100     /     Bóveda S2                      Optimizado S4"
			if i == 105:
				app.select(3)
				caption.text = "S4     /     Optimizado   ·   6 994 tris                 Detalle   ·   11 806 tris"
			if i == 210 or i == 315:
				app.select(1 if i == 210 else 2)
				app.reset_camera()
				app.zoom = 1.9
				app.center.y = 3.25
				app.yaw = -0.14
				caption.text = "Cortinas    /    " + ("Optimizado" if i == 210 else "Detalle")
			app.yaw += 0.005 if i < 210 else 0.003
			app.wind.seconds = float(i if i < 315 else i-105)*0.74/30.0
			app.wind.strength = smoothstep(40.0, 95.0, float(i))*1.2
		app.frame()
		app.wind.apply()
		await app.get_tree().process_frame
		RenderingServer.force_draw(false)
		var image := app.get_viewport().get_texture().get_image()
		if image.save_jpg(output.path_join("movie/%04d.jpg" % i), 0.97) != OK:
			push_error("Falló la grabación del sauce")
			return
