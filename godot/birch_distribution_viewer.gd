extends Node3D
## Comparación de ramas con la misma cámara al alternar distribuciones.
var names: Array
var titles := ["1   Actual", "2   A · Abanico", "3   B · Péndula", "4   C · Racimos"]
var cameras: Dictionary
var camera := Camera3D.new()
var sun := DirectionalLight3D.new()
var label := Label.new()
var branch: Node3D
var loaded := {}
var seed_id: int
var first_seed: int
var species: String
var variant := 0
var yaw := 0.0
var pitch := 0.0
var zoom := 1.0
var spinning := false
var dark := false
var env := Environment.new()

func _ready() -> void:
	cameras = JSON.parse_string(FileAccess.get_file_as_string("res://cameras.json"))
	var sample = JSON.parse_string(FileAccess.get_file_as_string("res://distribution.json"))
	names = sample.variants
	first_seed = int(sample.first_seed)
	seed_id = first_seed
	species = sample.species
	if species == "PINO":
		titles = ["1   Actual", "2   A · Abanico", "3   B · Cascada", "4   C · Estratificada"]
	get_viewport().msaa_3d = Viewport.MSAA_4X
	add_child(camera)
	camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	camera.current = true
	add_child(sun)
	sun.rotation_degrees = Vector3(-35, -25, 0)
	sun.light_energy = .75
	sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 60
	var world := WorldEnvironment.new()
	add_child(world)
	world.environment = env
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color("EEE9DF")
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color.WHITE
	env.ambient_light_energy = .35
	var layer := CanvasLayer.new()
	add_child(layer)
	layer.add_child(label)
	label.position = Vector2(22, 18)
	label.add_theme_font_size_override("font_size", 18)
	label.add_theme_constant_override("outline_size", 6)
	show_branch()

func show_branch() -> void:
	var path := "res://%d-%s.glb" % [seed_id, names[variant]]
	if branch:
		branch.hide()
	# Conservar las instancias evita liberar materiales durante cambios rápidos.
	if not loaded.has(path):
		branch = load(path).instantiate()
		var adapter := preload("res://painted_pine_asset.gd").new()
		adapter.configure(branch)
		adapter.free()
		add_child(branch)
		loaded[path] = branch
	else:
		branch = loaded[path]
		branch.show()
	var triangles = cameras[str(seed_id)].triangles[variant]
	label.text = "%s    /    %d      %s     ·     %d tris\n" % [species, seed_id, titles[variant], triangles]
	label.text += "     ".join(titles) + "    ← → Semilla\n"
	label.text += "Arrastrar para girar    Rueda para ampliar    Espacio Giro    B Fondo    R Reiniciar    H Ocultar"
	update_camera()

func update_camera() -> void:
	var config: Dictionary = cameras[str(seed_id)]
	var c: Array = config.center
	var center := Vector3(c[0], c[2], -c[1])
	var a: float = config.yaw + yaw
	var p: float = config.pitch + pitch
	camera.size = config.scale * zoom
	camera.position = center + Vector3(sin(a)*cos(p), sin(p), cos(a)*cos(p))*config.span*3
	camera.look_at(center)

func _process(delta: float) -> void:
	if spinning:
		yaw += delta * .35
		update_camera()

func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventMouseMotion and Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT):
		yaw -= event.relative.x*.008
		pitch = clampf(pitch+event.relative.y*.008, -1.64, 1.29)
	elif event is InputEventMouseButton and event.pressed:
		if event.button_index == MOUSE_BUTTON_WHEEL_UP:
			zoom = maxf(.2, zoom*.9)
		elif event.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			zoom = minf(4, zoom/.9)
	elif event is InputEventKey and event.pressed and not event.echo:
		match event.keycode:
			KEY_1, KEY_2, KEY_3, KEY_4:
				variant = event.keycode - KEY_1
				show_branch()
			KEY_LEFT, KEY_RIGHT:
				seed_id = wrapi(seed_id + (1 if event.keycode == KEY_RIGHT else -1), first_seed, first_seed + 4)
				show_branch()
			KEY_SPACE: spinning = not spinning
			KEY_B:
				dark = not dark
				env.background_color = Color("252A28") if dark else Color("EEE9DF")
			KEY_H: label.visible = not label.visible
			KEY_R:
				yaw = 0
				pitch = 0
				zoom = 1
				spinning = false
	update_camera()
