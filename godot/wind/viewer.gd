extends Node3D

const Wind = preload("environment.gd")
const INK := Color("#eff5e9")
const MINT := Color("#b8e090")
const MUTED := Color("#b8c9be")
var wind := Wind.new()
var trees: Array[MeshInstance3D] = []
var camera := Camera3D.new()
var panel := PanelContainer.new()
var column := VBoxContainer.new()
var selector := OptionButton.new()
var pause_button := Button.new()
var heading := Label.new()
var yaw := 0.0
var pitch := 0.17
var zoom := 1.0
var center := Vector3(-0.8, 6.6, 0)
var mode := 0
var reviewer: RefCounted


func _ready() -> void:
	add_child(wind)
	for key in ["e", "d"]:
		var tree := MeshInstance3D.new()
		tree.mesh = load("res://" + key + ".res")
		add_child(tree)
		wind.register_tree(tree)
		trees.append(tree)
	stage()
	controls()
	select(0)
	get_viewport().size_changed.connect(frame)
	if "--review" in OS.get_cmdline_user_args():
		reviewer = load("res://wind/review.gd").new()
		reviewer.run(self)


func stage() -> void:
	add_child(camera)
	camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	camera.far = 400
	var world := WorldEnvironment.new()
	var sky := Environment.new()
	sky.background_mode = Environment.BG_COLOR
	sky.background_color = Color("#e3e6df")
	sky.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	sky.ambient_light_color = Color("#f4f8ff")
	sky.ambient_light_energy = 0.55
	world.environment = sky
	add_child(world)
	var sun := DirectionalLight3D.new()
	sun.light_energy = 1.25
	sun.light_color = Color("#fff7e8")
	sun.rotation_degrees = Vector3(-43, -35, 0)
	sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 165
	sun.shadow_bias = 0.08
	sun.shadow_normal_bias = 1.5
	add_child(sun)
	var ground := MeshInstance3D.new()
	var surface := PlaneMesh.new()
	surface.size = Vector2(1100, 1100)
	ground.mesh = surface
	ground.position.y = -0.002
	var floor_paint := StandardMaterial3D.new()
	floor_paint.albedo_color = Color("#80847c")
	floor_paint.roughness = 1
	ground.material_override = floor_paint
	ground.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(ground)


func select(index: int) -> void:
	var pair_changed := (index == 2) != (mode == 2)
	mode = index
	selector.select(index)
	for i in 2:
		trees[i].visible = mode == 2 or mode == i
		trees[i].position.x = (2*i-1)*11.8 if mode == 2 else 0.0
	heading.text = ["6 998 triángulos", "11 999 triángulos", "E a la izquierda   /   D a la derecha"][mode]
	if pair_changed:
		reset_camera()
	else:
		frame()


func reset_camera() -> void:
	yaw = 0.0
	pitch = 0.25 if mode == 2 else 0.17
	zoom = 1.0
	center = Vector3(-0.8, 6.6, 0)
	frame()


func frame() -> void:
	var viewport := get_viewport().get_visible_rect().size
	var aspect := viewport.x / viewport.y
	var margin := 310.0 / viewport.y if panel.visible else 0.0
	var width := 51.0 if mode == 2 else 25.0
	camera.size = maxf(18.6, width/maxf(0.25, aspect-margin)) / zoom
	var target := center + Vector3.RIGHT.rotated(Vector3.UP, yaw) * margin * camera.size * 0.5
	var eye := Vector3(0, sin(pitch), cos(pitch)).rotated(Vector3.UP, yaw)
	camera.look_at_from_position(target + 92*eye, target)


func label(parent: Control, text: String, size: int, color: Color) -> Label:
	var item := Label.new()
	item.text = text
	item.add_theme_font_size_override("font_size", size)
	item.add_theme_color_override("font_color", color)
	parent.add_child(item)
	return item


func slider(title: String, field: String, limit: float, unit: String = "") -> void:
	var line := HBoxContainer.new()
	column.add_child(line)
	var name_label := label(line, title, 15, INK)
	name_label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var number := label(line, "", 15, MINT)
	var input := HSlider.new()
	input.min_value = -180 if unit == "°" else 0
	input.max_value = limit
	input.step = 1 if unit == "°" else 0.01
	input.value_changed.connect(func(value: float):
		wind.set(field, value)
		number.text = (("%.0f" if unit == "°" else "%.2f") % value) + unit)
	column.add_child(input)
	input.value = wind.get(field)


func toggle_pause() -> void:
	wind.paused = not wind.paused
	pause_button.text = "Reanudar" if wind.paused else "Pausar"


func controls() -> void:
	wind_controls("ROBLE MADURO     /     3100",
			["E   ·   Optimizado", "D   ·   Alta calidad", "Comparar ambos"],
			["Tronco", "Primarias", "Secundarias", "Follaje"])


func wind_controls(title: String, choices: Array, layers: Array) -> void:
	add_child(panel)
	panel.set_anchors_preset(Control.PRESET_CENTER_RIGHT)
	panel.grow_vertical = Control.GROW_DIRECTION_BOTH
	panel.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	panel.offset_top = 0
	panel.offset_bottom = 0
	panel.offset_right = -20
	panel.offset_left = -302
	var bg := StyleBoxFlat.new()
	bg.bg_color = Color("#182c27f7")
	bg.set_corner_radius_all(16)
	bg.set_content_margin_all(21)
	panel.add_theme_stylebox_override("panel", bg)
	panel.add_child(column)
	column.add_theme_constant_override("separation", 8)
	label(column, title, 13, MINT)
	label(column, "Viento procedural", 24, INK)
	column.add_child(selector)
	for item in choices:
		selector.add_item(item)
	selector.item_selected.connect(select)
	column.add_child(heading)
	heading.add_theme_font_size_override("font_size", 13)
	heading.add_theme_color_override("font_color", MUTED)
	column.add_child(HSeparator.new())
	slider("Dirección", "direction_degrees", 180, "°")
	slider("Intensidad", "strength", 1.5)
	slider("Frecuencia", "frequency", 2.0, " ×")
	slider("Turbulencia", "turbulence", 1.0)
	column.add_child(HSeparator.new())
	label(column, "CAPAS DE MOVIMIENTO", 13, MINT)
	var grid := GridContainer.new()
	grid.columns = 2
	column.add_child(grid)
	for i in 4:
		var box := CheckBox.new()
		box.text = layers[i]
		box.button_pressed = true
		box.add_theme_font_size_override("font_size", 14)
		box.toggled.connect(func(on: bool): wind.layers[i] = float(on))
		grid.add_child(box)
	var row := HBoxContainer.new()
	column.add_child(row)
	pause_button.text = "Pausar"
	pause_button.pressed.connect(toggle_pause)
	var home := Button.new()
	home.text = "Centrar"
	home.pressed.connect(reset_camera)
	for button in [pause_button, home]:
		button.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		row.add_child(button)
	var keys := "1 – 7" if choices.size() == 7 else "1 / 2 / 3"
	label(column, "Arrastra para girar   ·   Rueda para zoom\nBotón derecho para desplazar\nH  Panel     " + keys + "  Vista", 12, MUTED)


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo:
		match event.keycode:
			KEY_H:
				panel.visible = not panel.visible
				frame()
			KEY_1, KEY_2, KEY_3: select(event.keycode - KEY_1)
			KEY_SPACE: toggle_pause()
			KEY_R: reset_camera()
	if event is InputEventMouseMotion:
		if event.button_mask & MOUSE_BUTTON_MASK_LEFT:
			yaw -= event.relative.x * 0.006
			pitch = clampf(pitch + event.relative.y * 0.006, -1.42, 1.52)
			frame()
		elif event.button_mask & MOUSE_BUTTON_MASK_RIGHT:
			center += camera.basis * Vector3(-event.relative.x, event.relative.y, 0) * camera.size / get_viewport().get_visible_rect().size.y
			frame()
	if event is InputEventMouseButton and event.pressed:
		if event.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]:
			zoom = clampf(zoom * (1.16 if event.button_index == MOUSE_BUTTON_WHEEL_UP else 1/1.16), 0.65, 12.0)
			frame()
