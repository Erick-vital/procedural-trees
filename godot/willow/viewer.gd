extends "res://wind/viewer.gd"

var cameras: Dictionary
var pick := OptionButton.new()
var current := "7100"
var whole := false
var bare := false
var variants: Array
var views := [[0], [1], [0, 1]]
var openings := false


func _ready() -> void:
	cameras = JSON.parse_string(FileAccess.get_file_as_string("res://cameras.json"))
	whole = cameras[current].get("whole", false)
	variants = cameras[current].get("variants", ["reference", "foliage"])
	openings = variants.size() == 4
	if openings:
		views = [[0], [1], [2], [3], [0, 2], [1, 3], [2, 3]]
	elif variants.size() == 3:
		views = [[0], [1], [2], [1, 2], [0, 1], [0, 2]]
	add_child(wind)
	for i in variants.size():
		var branch := MeshInstance3D.new()
		add_child(branch)
		trees.append(branch)
	stage()
	if whole:
		var sun := find_children("*","DirectionalLight3D",false,false)[0] as DirectionalLight3D
		sun.light_energy = 0.91
		sun.rotation_degrees = Vector3(-39, -39, 0)
	wind.direction_degrees = 12 if whole else -76
	wind.strength = 1.05
	wind.frequency = 0.74
	if whole:
		var choices := ["Actual   ·   1.1.0", "Bóveda   ·   S2", "Comparar ambos"]
		if openings:
			choices = ["S4   ·   Optimizado", "S4   ·   Detalle", "S5   ·   Optimizado", "S5   ·   Detalle",
					"Optimizado   ·   S4 / S5", "Detalle   ·   S4 / S5", "S5   ·   Optimizado / Detalle"]
		elif variants.size() == 3:
			choices = ["Bóveda   ·   S2", "Optimizado   ·   S4", "Detalle   ·   S4",
					"Optimizado  /  Detalle", "Bóveda  /  Optimizado", "Bóveda  /  Detalle"]
		wind_controls("SAUCE LLORÓN    /    ADULTO", choices,
				["Tronco", "Brazos", "Hebras", "Follaje"])
		var skeleton := CheckBox.new()
		skeleton.text = "Mostrar solo madera"
		skeleton.toggled.connect(show_wood)
		column.add_child(skeleton)
	else:
		wind_controls("SAUCE LLORÓN    /    RAMA", ["Actual   ·   1.1.0", "Cascada   ·   S1", "Comparar ambas"],
				["Base fija", "Primaria", "Hebras", "Follaje"])
		# No hay tronco en esta muestra.
		var boxes = column.find_children("*", "CheckBox", true, false)
		boxes[0].hide()
	for key in cameras:
		pick.add_item("Semilla    "+key)
	column.add_child(pick)
	column.move_child(pick, 2)
	pick.item_selected.connect(change_seed)
	mode = 4 if openings else 1
	change_seed(0)
	get_viewport().size_changed.connect(frame)
	if "--review" in OS.get_cmdline_user_args():
		var test := "dome_review" if whole else "review"
		if variants.size() >= 3:
			test = "layers_review"
		reviewer = load("res://willow/" + test + ".gd").new()
		reviewer.run(self)


func change_seed(index: int) -> void:
	pick.select(index)
	current = cameras.keys()[index]
	wind.materials.clear()
	for i in variants.size():
		var key = current + "-" + variants[i]
		trees[i].mesh = load("res://" + key + ".res")
		wind.register_tree(trees[i])
	if whole:
		show_wood(bare)
	select(mode)
	reset_camera()


func show_wood(on: bool) -> void:
	bare = on
	for tree in trees:
		tree.mesh.surface_get_material(1).set_shader_parameter("hide_leaves", on)


func select(index: int) -> void:
	mode = index
	selector.select(mode)
	for i in trees.size():
		trees[i].visible = i in views[mode]
	if variants.size() >= 3:
		if mode < variants.size():
			heading.text = "%d tris    ·    Viento en GPU" % int(cameras[current].triangles[mode])
		else:
			heading.text = "S4 izquierda    /    S5 derecha" if openings and mode < 6 else "Izquierda y derecha en el orden elegido"
	elif whole:
		heading.text = ["6 694 tris    ·    Referencia estática", "6 982 tris    ·    Viento en GPU", "Actual a la izquierda    /    S2 a la derecha"][mode]
	else:
		heading.text = ["804 tris    ·    Referencia estática", "832 tris    ·    Viento en GPU", "Actual a la izquierda    /    S1 a la derecha"][mode]
	frame()


func reset_camera() -> void:
	yaw = cameras[current].yaw
	pitch = 0.09
	zoom = 1.0
	var p = cameras[current].center
	center = Vector3(p[0],p[1],p[2])
	frame()


func frame() -> void:
	var viewport := get_viewport().get_visible_rect().size
	var margin := 310.0 / viewport.y if panel.visible else 0.0
	var pair: bool = views[mode].size() == 2
	var width := 18.7 if pair else 10.5
	if whole:
		width = 30.5 if pair else 16.5
	camera.size = maxf(13.2 if whole else 10.9, width/maxf(0.25,viewport.aspect()-margin)) / zoom
	var right := Vector3.RIGHT.rotated(Vector3.UP,yaw)
	var target := center + right * margin * camera.size * 0.5
	for i in views[mode].size():
		trees[views[mode][i]].position = right * (2*i-1)*(7.55 if whole else 4.7) if pair else Vector3.ZERO
	var eye := Vector3(0, sin(pitch), cos(pitch)).rotated(Vector3.UP,yaw)
	camera.look_at_from_position(target + 70*eye, target)


func _unhandled_input(event: InputEvent) -> void:
	if openings and event is InputEventKey and event.pressed and not event.echo:
		if event.keycode >= KEY_4 and event.keycode <= KEY_7:
			select(event.keycode - KEY_1)
			return
	super._unhandled_input(event)
