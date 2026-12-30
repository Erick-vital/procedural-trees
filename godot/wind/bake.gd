extends SceneTree
## Convertir una sola vez el GLB importado en ArrayMesh con tres canales de viento.
var shared_atlases: Array[Texture2D] = []


func _initialize() -> void:
	for key in ["e", "d"]:
		if not bake(key):
			push_error("No se pudo preparar el viento en " + key)
			quit(1)
			return
	quit()


func bake(key: String, leaves := "res://wind/leaves.gdshader") -> bool:
	var scene = load("res://" + key + ".glb").instantiate()
	var source: ArrayMesh = scene.find_children("*", "MeshInstance3D")[0].mesh
	scene.free()
	var data := FileAccess.open("res://" + key + ".wind", FileAccess.READ)
	if source.get_surface_count() != 2 or data.get_buffer(4).get_string_from_ascii() != "OW01":
		return false
	var mesh := ArrayMesh.new()
	var flags := 0
	for shift in [Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT, Mesh.ARRAY_FORMAT_CUSTOM1_SHIFT, Mesh.ARRAY_FORMAT_CUSTOM2_SHIFT]:
		flags |= Mesh.ARRAY_CUSTOM_RGBA_FLOAT << shift
	for surface in 2:
		var mat := source.surface_get_material(surface) as StandardMaterial3D
		var leaf := surface == 1
		if mat.resource_name != ("Painted_Foliage" if leaf else "Painted_Bark"):
			return false
		var count := data.get_32()
		if count < 1 or count > 20000 or data.get_position() + 60 * count > data.get_length():
			return false
		var lookup := {}
		for i in count:
			var point := Vector3(data.get_float(), data.get_float(), data.get_float())
			lookup[point] = data.get_buffer(48).to_float32_array()
		var arrays := source.surface_get_arrays(surface)
		var vertices: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
		if arrays[Mesh.ARRAY_COLOR] == null or not mat.albedo_texture.get_image().has_mipmaps():
			return false
		var used := {}
		var channels := [PackedFloat32Array(), PackedFloat32Array(), PackedFloat32Array()]
		for p in vertices:
			if not lookup.has(p):
				push_error("Vértice sin atributos " + str(p))
				return false
			used[p] = true
			for i in 3:
				channels[i].append_array(lookup[p].slice(4*i, 4*i+4))
		if used.size() != count:
			return false
		for i in 3:
			arrays[Mesh.ARRAY_CUSTOM0+i] = channels[i]
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays, [], {}, flags)
		for i in 3:
			if mesh.surface_get_arrays(surface)[Mesh.ARRAY_CUSTOM0+i] != channels[i]:
				return false
		var paint := ShaderMaterial.new()
		paint.shader = load(leaves if leaf else "res://wind/bark.gdshader")
		paint.resource_name = mat.resource_name
		if shared_atlases.size() == surface:
			shared_atlases.append(mat.albedo_texture)
		elif mat.albedo_texture.get_image().get_data() != shared_atlases[surface].get_image().get_data():
			return false
		paint.set_shader_parameter("atlas", shared_atlases[surface])
		mesh.surface_set_material(surface, paint)
	return data.get_position() == data.get_length() and ResourceSaver.save(mesh, "res://"+key+".res") == OK
