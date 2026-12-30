extends "res://wind/viewer.gd"

var cases: Dictionary
var picker := OptionButton.new()
var current := "6100"
var bare := false
var pine := false


func _ready() -> void:
	cases = JSON.parse_string(FileAccess.get_file_as_string("res://cameras.json"))
	pine = cases.values()[0].variants[1] == "estratificada"
	add_child(wind)
	for i in 2:
		var tree := MeshInstance3D.new()
		add_child(tree)
		trees.append(tree)
	stage()
	var sun := find_children("*","DirectionalLight3D",false,false)[0] as DirectionalLight3D
	sun.light_energy = .70
	var world := find_children("*","WorldEnvironment",false,false)[0] as WorldEnvironment
	world.environment.ambient_light_energy = .43
	sun.rotation_degrees = Vector3(-39,-32,0)
	wind.strength = .85
	wind.frequency = 1.05
	if pine:
		wind_controls("PINO    /    ADULTO   ·   12 m",
			["Actual   ·   2.3.0", "Estratificada   ·   P2", "Comparar ambos"],
			["Tronco","Primarias","Ramillas","Acículas"])
	else:
		wind_controls("ABEDUL    /    ADULTO   ·   10 m",
			["Actual   ·   1.0.0", "Racimos   ·   A2", "Comparar ambos"],
			["Tronco","Primarias","Ramillas","Follaje"])
	for key in cases:
		picker.add_item("Semilla    " + key)
	column.add_child(picker)
	column.move_child(picker, 2)
	picker.item_selected.connect(change_seed)
	var wood := CheckBox.new()
	wood.text = "Mostrar solo madera"
	wood.toggled.connect(show_wood)
	column.add_child(wood)
	mode = 1
	change_seed(0)
	get_viewport().size_changed.connect(frame)
	# Esperar a que Godot resuelva el tamaño de la ventana y del panel.
	await get_tree().process_frame
	frame()
	if "--review" in OS.get_cmdline_user_args():
		reviewer = load("res://birch/review.gd").new()
		reviewer.run(self)


func change_seed(index: int) -> void:
	picker.select(index)
	current = cases.keys()[index]
	wind.materials.clear()
	for i in 2:
		var name_key = current + "-" + cases[current].variants[i]
		trees[i].mesh = load("res://" + name_key + ".res")
		wind.register_tree(trees[i])
	show_wood(bare)
	select(mode)
	reset_camera()


func show_wood(value: bool) -> void:
	bare = value
	for tree in trees:
		tree.mesh.surface_get_material(1).set_shader_parameter("hide_leaves", value)


func select(index: int) -> void:
	mode = index
	selector.select(index)
	for i in 2:
		trees[i].visible = mode == i or mode == 2
	if mode == 2:
		heading.text = "2.3.0 izquierda   /   P2 derecha" if pine else "Actual a la izquierda   /   Racimos a la derecha"
	else:
		heading.text = "%d tris    ·    %s" % [int(cases[current].triangles[mode]),
				"Referencia estática" if mode == 0 else "Viento en GPU"]
	frame()


func reset_camera() -> void:
	yaw = 0
	pitch = .09
	zoom = 1
	center = Vector3(0,6 if pine else 5,0)
	frame()


func frame() -> void:
	var viewport := get_viewport().get_visible_rect().size
	var margin := 310.0 / viewport.y if panel.visible else 0.0
	var width := 15.6 if mode == 2 else 8.1
	var height := 12.1 if panel.visible else 11.45
	if pine:
		height = 14.3 if panel.visible else 13.4
	camera.size = maxf(height, width/maxf(.25,viewport.aspect()-margin)) / zoom
	var right := Vector3.RIGHT.rotated(Vector3.UP,yaw)
	var target := center + right * margin * camera.size * .5
	for i in 2:
		trees[i].position = right*(2*i-1)*3.78 if mode == 2 else Vector3.ZERO
	var eye := Vector3(0, sin(pitch), cos(pitch)).rotated(Vector3.UP,yaw)
	camera.look_at_from_position(target + 70*eye, target)
