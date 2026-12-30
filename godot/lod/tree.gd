extends Node3D
## Una familia compartida y dos ranuras de dibujo. La segunda solo se activa al cruzar un umbral.
const EDGES := [15.0, 35.0, 65.0, 120.0]
const SECONDS := 0.30
const RETURN_RATIO := 0.965
const TRUNK_CENTER := Vector3(0, 6.6, 0)
static var meshes: Array[Mesh] = []
var slots: Array[MeshInstance3D] = []
var forced := -1
var current := -1
var target := -1
var blend := 0.0
var controller: Node


static func load_family() -> void:
	if not meshes.is_empty():
		return
	for i in 4:
		var mesh: ArrayMesh = load("res://lod%d.res" % i)
		for surface in 2:
			if i == 0:
				var mat := mesh.surface_get_material(surface) as ShaderMaterial
				var texture = mat.get_shader_parameter("atlas")
				mat.shader = load("res://lod/leaves.gdshader" if surface else "res://lod/bark.gdshader")
				mat.set_shader_parameter("atlas", texture)
			else:
				mesh.surface_set_material(surface, meshes[0].surface_get_material(surface))
		meshes.append(mesh)
	var quad := QuadMesh.new()
	quad.size = Vector2(26,26)
	quad.center_offset = Vector3(0,7,0)
	var paint := meshes[0].surface_get_material(1) as ShaderMaterial
	paint.set_shader_parameter("distant_atlas", load("res://impostor.png"))
	quad.material = paint
	meshes.append(quad)


func setup(wind: Node) -> void:
	controller = wind
	load_family()
	for i in 2:
		var slot := MeshInstance3D.new()
		slot.visible = false
		add_child(slot)
		slots.append(slot)


func _process(delta: float) -> void:
	var camera := get_viewport().get_camera_3d()
	if camera and controller:
		update_distance(camera.global_position.distance_to(to_global(TRUNK_CENTER)) / global_basis.x.length(), delta)


func update_distance(distance: float, delta := 0.0) -> void:
	var level := forced
	if level < 0:
		level = 0
		for i in 4:
			var threshold: float = EDGES[i] * (RETURN_RATIO if target > i else 1.0)
			if distance < threshold:
				break
			level += 1
	if current == level and target == level:
		return
	if level != target:
		if blend >= 0.5:
			current = target
		target = level
		blend = 0.0
	# El fundido termina incluso si la cámara se detiene en el umbral.
	if forced < 0 and current >= 0 and abs(current-target) == 1:
		blend = minf(1.0, blend + delta/SECONDS)
		if blend < 1.0:
			assign(0, current, Vector2(blend,1))
			assign(1, target, Vector2(0,blend))
			return
	current = target
	blend = 0.0
	assign(0, current, Vector2(0,1))
	slots[1].hide()


func assign(index: int, level: int, interval: Vector2) -> void:
	var slot := slots[index]
	if slot.mesh != meshes[level]:
		slot.mesh = meshes[level]
		controller.register_tree(slot)
		slot.set_instance_shader_parameter("is_impostor", level == 4)
		if level == 4:
			slot.extra_cull_margin = 14.0
	slot.set_instance_shader_parameter("lod_range", interval)
	slot.show()
