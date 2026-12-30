extends RefCounted

var app: Node3D
var output: String


func shot(id: String) -> void:
	app.frame()
	app.wind.apply()
	for i in 2:
		await app.get_tree().process_frame
		RenderingServer.force_draw(false)
	var image := app.get_viewport().get_texture().get_image()
	if image.save_png(output.path_join(id + ".png")) != OK:
		push_error("Error al guardar " + id)


func run(viewer: Node3D) -> void:
	app = viewer
	output = OS.get_cmdline_user_args()[1]
	app.wind.paused = true
	app.wind.seconds = 1.5
	await shot("panel")
	app.panel.hide()
	var oak = app.oak
	oak.set_process(false)
	for level in 4:
		var mesh: ArrayMesh = oak.meshes[level]
		if mesh.get_surface_count() != 2:
			push_error("Materiales de LOD incorrectos")
		for i in 2:
			if mesh.surface_get_material(i) != oak.meshes[0].surface_get_material(i):
				push_error("Materiales sin compartir")
	for i in 4:
		var edge: float = oak.EDGES[i]
		for j in [-1, 0, 1]:
			app.distance.value = edge * (0.94 if j < 0 else 1.0)
			oak.update_distance(app.distance.value, oak.SECONDS if j != 0 else oak.SECONDS/2)
			await shot("auto%d_%d" % [i, j+1])
			if oak.current != (i+1 if j == 1 else i) or oak.slots[1].visible != (j == 0):
				push_error("Fallo de selección " + str(i))
			if j == 0 and absf(oak.blend-.5) > .001:
				push_error("Transición descentrada")
		oak.update_distance(edge*.99, oak.SECONDS)
		if oak.current != i+1:
			push_error("Oscilación cerca del umbral")
	for i in range(3,-1,-1):
		oak.update_distance(oak.EDGES[i]*.94, oak.SECONDS)
		if oak.current != i or oak.slots[1].visible:
			push_error("Fallo al acercar la cámara")
	app.wind.strength = 0
	app.distance.value = 36.0
	app.zoom = 1.72
	app.pitch = 0.06
	for child in app.get_children():
		if child is MeshInstance3D:
			child.hide()
	app.camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	app.camera.size = 17.0
	for j in 4:
		app.yaw = j*PI/4
		for i in 5:
			oak.forced = i
			await shot("vista%d_%d" % [j,i])
	if "--video" in OS.get_cmdline_user_args():
		await movie()
	app.get_tree().quit()


func movie() -> void:
	app.camera.projection = Camera3D.PROJECTION_PERSPECTIVE
	for child in app.get_children():
		if child is MeshInstance3D:
			child.show()
	app.panel.show()
	app.zoom = 1.0
	app.pitch = 0.15
	app.wind.strength = 1.0
	app.oak.forced = -1
	for i in 420:
		var t := float(i)/30
		app.yaw = -0.22 + 0.035*t
		app.distance.value = 12.0*pow(12.0, t/14.0)
		app.oak.update_distance(app.distance.value, 1.0/30)
		app.frame()
		app.wind.seconds = t
		app.wind.apply()
		await app.get_tree().process_frame
		RenderingServer.force_draw(false)
		var image := app.get_viewport().get_texture().get_image()
		if image.save_jpg(output.path_join("movie/%04d.jpg" % i), 0.97) != OK:
			push_error("No se pudo guardar el fotograma")
			return
