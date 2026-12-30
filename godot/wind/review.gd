extends RefCounted

var app: Node3D
var output: String


func original(index: int, key: String) -> void:
	var source = load("res://" + key + ".glb").instantiate()
	var tree: MeshInstance3D = source.find_children("*", "MeshInstance3D")[0]
	for i in 2:
		var mat: StandardMaterial3D = tree.mesh.surface_get_material(i).duplicate()
		mat.vertex_color_use_as_albedo = true
		mat.vertex_color_is_srgb = false
		mat.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
		if i == 1:
			mat.albedo_color = Color(1.07, 1.065, 1.0)
			mat.alpha_antialiasing_mode = BaseMaterial3D.ALPHA_ANTIALIASING_OFF
		tree.set_surface_override_material(i, mat)
	tree.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_DOUBLE_SIDED
	tree.extra_cull_margin = 4.0
	app.trees[index].hide()
	app.add_child(source)
	await shot(key+"-original")
	source.free()
	app.trees[index].show()


func shot(name: String) -> void:
	app.wind.apply()
	for i in 2:
		await app.get_tree().process_frame
		RenderingServer.force_draw(false)
	var image := app.get_viewport().get_texture().get_image()
	if image.save_png(output.path_join(name + ".png")) != OK:
		push_error("Falló la captura " + name)
		app.get_tree().quit(1)


func run(viewer: Node3D) -> void:
	app = viewer
	output = OS.get_cmdline_user_args()[1]
	var wind = app.wind
	var inputs = app.column.find_children("*", "HSlider", true, false)
	inputs[2].value = 0
	wind._process(1.0)
	if wind.seconds != 0:
		push_error("El reloj no se detuvo")
	inputs[2].value = 1
	app.toggle_pause()
	app.toggle_pause()
	wind.paused = true
	wind.seconds = 1.5
	await shot("panel")
	app.select(2)
	await shot("ambos")
	var boxes = app.column.find_children("*", "CheckBox", true, false)
	for i in 4:
		boxes[i].button_pressed = false
		if wind.layers[i] != 0 or wind.layers.dot(Vector4.ONE) != 3:
			push_error("Control de capa incorrecto")
		boxes[i].button_pressed = true
	for i in 4:
		var original_value = inputs[i].value
		inputs[i].value = 0
		if wind.get(["direction_degrees", "strength", "frequency", "turbulence"][i]) != 0:
			push_error("Control de viento incorrecto")
		inputs[i].value = original_value
	app.panel.hide()
	for index in 2:
		var key = ["e", "d"][index]
		app.select(index)
		app.reset_camera()
		wind.strength = 0
		await original(index, key)
		await shot(key+"-reposo")
		wind.strength = 1.3
		wind.layers = Vector4.ZERO
		await shot(key+"-sin-capas")
		for layer in 4:
			wind.layers = Vector4.ZERO
			wind.layers[layer] = 1
			await shot(key+"-capa"+str(layer))
		wind.layers = Vector4.ONE
		wind.direction_degrees = -168
		await shot(key+"-opuesto")
		wind.direction_degrees = 12
		for instant in [1.5, 4.0, 8.0]:
			wind.seconds = instant
			await shot(key+"-viento"+str(int(instant)))
		app.pitch = 0.77
		app.yaw = 0.6
		app.zoom = 0.74
		app.frame()
		await shot(key+"-sombra")
		wind.direction_degrees += 180
		wind.turbulence = 1
		wind.strength = 1.5
		await shot(key+"-inverso")
		wind.direction_degrees = 12
		wind.turbulence = 0.55
		wind.strength = 1.3
		app.pitch = -0.14
		app.yaw = -0.18
		app.zoom = 3.3
		app.center = Vector3(3.5, 4.8, 1.0)
		app.frame()
		await shot(key+"-detalle")
		wind.seconds = 1.5
	if "--video" in OS.get_cmdline_user_args():
		await movie()
	app.get_tree().quit()


func movie() -> void:
	var caption := Label.new()
	caption.position = Vector2(32, 740)
	caption.add_theme_color_override("font_color", Color("#1c3029"))
	caption.add_theme_font_size_override("font_size", 20)
	app.add_child(caption)
	var fps := 30
	for i in range(14*fps):
		if i == 0:
			app.select(0)
			app.reset_camera()
			app.yaw = -0.28
			app.zoom = 1.04
			app.frame()
			caption.text = "Roble 3100    /    E   ·   Optimizado"
		if i == 5*fps:
			app.select(1)
			app.reset_camera()
			app.center = Vector3(3, 5, 0)
			app.pitch = -0.12
			app.yaw = -0.18
			app.zoom = 2.4
			app.frame()
			caption.text = "Roble 3100    /    D   ·   Alta calidad"
			caption.add_theme_color_override("font_color", Color.WHITE)
			caption.add_theme_color_override("font_outline_color", Color("#182c27"))
			caption.add_theme_constant_override("outline_size", 6)
		if i == 9*fps:
			app.select(2)
			caption.text = "E   +   D    /    Viento compartido"
			caption.add_theme_color_override("font_color", Color("#1c3029"))
			caption.add_theme_constant_override("outline_size", 0)
		app.wind.seconds = float(i)/fps
		app.wind.apply()
		await app.get_tree().process_frame
		RenderingServer.force_draw(false)
		var image := app.get_viewport().get_texture().get_image()
		if image.save_jpg(output.path_join("movie/%04d.jpg" % i), 0.97) != OK:
			push_error("No se pudo guardar el fotograma")
			return
