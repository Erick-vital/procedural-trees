extends "res://wind/viewer.gd"
const Family = preload("tree.gd")
var oak := Family.new()
var distance := HSlider.new()
var readout: Label
var travelling := false
var travel_time := 0.0


func _ready() -> void:
	add_child(wind)
	add_child(oak)
	oak.setup(wind)
	stage()
	camera.projection = Camera3D.PROJECTION_PERSPECTIVE
	center = Family.TRUNK_CENTER
	controls()
	frame()
	get_viewport().size_changed.connect(frame)
	if "--review" in OS.get_cmdline_user_args():
		reviewer = load("res://lod/review.gd").new()
		reviewer.run(self)


func controls() -> void:
	add_child(panel)
	panel.set_anchors_preset(Control.PRESET_TOP_LEFT)
	panel.offset_left = 20
	panel.offset_top = 20
	panel.offset_right = 293
	var bg := StyleBoxFlat.new()
	bg.bg_color = Color("#182c27f2")
	bg.set_corner_radius_all(16)
	bg.set_content_margin_all(18)
	panel.add_theme_stylebox_override("panel", bg)
	panel.add_child(column)
	column.add_theme_constant_override("separation", 9)
	label(column, "ROBLE MADURO    /    3100", 13, MINT)
	column.add_child(heading)
	heading.add_theme_font_size_override("font_size", 22)
	heading.add_theme_color_override("font_color", INK)
	readout = label(column, "", 15, MINT)
	for title in ["Automático", "LOD 0   ·   Maestro", "LOD 1   ·   Cercano", "LOD 2   ·   Medio", "LOD 3   ·   Lejano", "LOD 4   ·   Impostor"]:
		selector.add_item(title)
	column.add_child(selector)
	selector.item_selected.connect(func(i): oak.forced = i-1; frame())
	distance.min_value = 5
	distance.max_value = 160
	distance.step = 0.1
	distance.value = 27
	column.add_child(distance)
	distance.value_changed.connect(func(_value): frame())
	var play := CheckButton.new()
	play.text = "Recorrido automático"
	play.toggled.connect(func(on): travelling = on; travel_time = 0)
	column.add_child(play)
	slider("Viento", "strength", 1.5)
	slider("Dirección", "direction_degrees", 180, "°")
	pause_button.text = "Pausar viento"
	pause_button.pressed.connect(toggle_pause)
	column.add_child(pause_button)
	label(column, "Arrastrar para girar    ·    H  Panel\nRueda para acercar    ·    A  Auto\n0 – 4   Fijar nivel    ·    Z  Ampliar", 12, MUTED)


func _process(delta: float) -> void:
	if travelling:
		travel_time += delta
		distance.value = 13 + 130*pow(0.5-0.5*cos(travel_time*TAU/32), 1.7)
	if oak.target != oak.current or heading.text.contains("→"):
		display_level()


func frame() -> void:
	var d := distance.value
	camera.fov = 55.0 / zoom
	var eye := Vector3(0, sin(pitch), cos(pitch)).rotated(Vector3.UP, yaw)
	camera.look_at_from_position(center + d*eye, center)
	oak.update_distance(d)
	display_level()


func display_level() -> void:
	var d := distance.value
	var index := oak.current
	heading.text = "LOD %d    ·    %.1f m" % [index, d]
	if oak.current != oak.target:
		heading.text = "%d → %d    ·    %.1f m" % [index, oak.target, d]
		readout.text = "Transición   %d %%" % roundi(100*oak.blend)
	elif index == 4:
		readout.text = "2 triángulos   ·   16 vistas"
	else:
		var total := 0
		for surface in Family.meshes[index].get_surface_count():
			total += Family.meshes[index].surface_get_array_index_len(surface)/3
		readout.text = "%d triángulos" % total


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo:
		match event.keycode:
			KEY_H: panel.visible = not panel.visible
			KEY_Z: zoom = 1.0 if zoom > 1 else 3.5
			KEY_A: oak.forced = -1
			KEY_0, KEY_1, KEY_2, KEY_3, KEY_4: oak.forced = event.keycode - KEY_0
		selector.select(oak.forced+1)
		frame()
	if event is InputEventMouseMotion and event.button_mask & MOUSE_BUTTON_MASK_LEFT:
		yaw -= event.relative.x * 0.006
		pitch = clampf(pitch + event.relative.y * 0.006, -0.25, 0.8)
		frame()
	if event is InputEventMouseButton and event.pressed:
		if event.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]:
			distance.value *= 0.93 if event.button_index == MOUSE_BUTTON_WHEEL_UP else 1.075
