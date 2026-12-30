extends Node
## Un controlador para los materiales compartidos de todas las instancias.
@export_range(-180, 180) var direction_degrees := 12.0
@export_range(0, 1.5) var strength := 1.0
@export_range(0, 2) var frequency := 1.0
@export_range(0, 1) var turbulence := 0.55
var layers := Vector4.ONE
var seconds := 0.0
var paused := false
var materials: Array[ShaderMaterial] = []


func register_tree(tree: MeshInstance3D) -> void:
	tree.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_DOUBLE_SIDED
	tree.extra_cull_margin = 4.0
	for i in tree.mesh.get_surface_count():
		var mat := tree.mesh.surface_get_material(i) as ShaderMaterial
		if not materials.has(mat):
			materials.append(mat)
	apply()


func _process(delta: float) -> void:
	if not paused:
		seconds = fposmod(seconds + delta * clampf(frequency, 0, 2), 100.0)
	apply()


func apply() -> void:
	var direction := Vector2.from_angle(deg_to_rad(direction_degrees))
	for mat in materials:
		mat.set_shader_parameter("seconds", seconds)
		mat.set_shader_parameter("direction", direction)
		mat.set_shader_parameter("strength", clampf(strength, 0, 1.5))
		mat.set_shader_parameter("turbulence", clampf(turbulence, 0, 1))
		mat.set_shader_parameter("layers", layers)
