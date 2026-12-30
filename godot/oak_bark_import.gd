@tool
extends EditorScenePostImport
## Asignar como script de importación a los robles con corteza pintada.
func _post_import(scene: Node) -> Object:
	_apply(scene)
	return scene


func _apply(node: Node) -> void:
	if node is MeshInstance3D and node.mesh != null:
		for i in node.mesh.get_surface_count():
			var mat = node.get_active_material(i)
			if mat is StandardMaterial3D and mat.resource_name in ["Painted_Bark", "Painted_Foliage"]:
				var colors = node.mesh.surface_get_arrays(i)[Mesh.ARRAY_COLOR]
				if colors != null and not colors.is_empty():
					if mat.resource_name == "Painted_Foliage":
						# Las versiones anteriores exportaban blanco uniforme.
						if colors[0] == Color.WHITE:
							continue
						# Ganancia suave para las puntas, sin emisión ni cambios de alfa.
						mat.albedo_color = Color(1.07, 1.065, 1.0, 1.0)
					mat.vertex_color_use_as_albedo = true
					mat.vertex_color_is_srgb = false
	for child in node.get_children():
		_apply(child)
