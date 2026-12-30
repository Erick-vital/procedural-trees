@tool
extends Node3D
## Adaptador opcional de GLB pintados con MASK 0.5. Solo cambia el alfa de los mipmaps.
@export_enum("Roble 5x5", "Pino 1x3", "Pasto 2x2") var atlas := 0
const LAYOUTS := [Vector2i(5,5), Vector2i(1,3), Vector2i(2,2)]
static var cache := {}

static func histogram(data: PackedByteArray, offset: int, width: int, rect: Rect2i) -> PackedInt32Array:
	var bins := PackedInt32Array()
	bins.resize(256)
	for y in range(rect.position.y, rect.end.y):
		var start := offset + 4*(y*width + rect.position.x) + 3
		for i in range(start, start + 4*rect.size.x, 4):
			bins[data[i]] += 1
	return bins

static func visible_count(bins: PackedInt32Array, cutoff: int) -> int:
	var count := 0
	for a in range(cutoff, 256):
		count += bins[a]
	return count

static func threshold(bins: PackedInt32Array, target: float) -> int:
	# En empates elegir el cambio mínimo. Nunca convertir el fondo en follaje.
	var best := 128
	var error := absf(visible_count(bins, best) - target)
	var count := 0
	for a in range(255, 0, -1):
		count += bins[a]
		var delta := absf(count - target)
		if delta < error or (delta == error and absi(a-128) < absi(best-128)):
			error = delta
			best = a
	return best

static func region(size: Vector2i, grid: Vector2i, cell: Vector2i) -> Rect2i:
	var low := size*cell/grid
	return Rect2i(low, size*(cell+Vector2i.ONE)/grid-low)

static func corrected(source: Image, grid: Vector2i, report: Array) -> Image:
	if source == null or source.is_empty() or not LAYOUTS.has(grid) or source.get_width() > 2048 or source.get_height() > 2048:
		return null
	var im := source.duplicate() as Image
	if im.is_compressed() and im.decompress() != OK:
		return null
	im.convert(Image.FORMAT_RGBA8)
	if not im.has_mipmaps() and im.generate_mipmaps() != OK:
		return null
	var size := im.get_size()
	if size.x < grid.x or size.y < grid.y:
		return null
	var data := im.get_data()
	var fractions := {}
	var total := 0
	for y in grid.y:
		for x in grid.x:
			var cell := Vector2i(x,y)
			var rect := region(size, grid, cell)
			var count := visible_count(histogram(data, 0, size.x, rect), 128)
			fractions[cell] = float(count)/rect.get_area()
			total += count
	var average := float(total)/(size.x*size.y)
	report.append({"width":size.x, "coverage":average})
	for level in range(1, im.get_mipmap_count()+1):
		size = Vector2i(maxi(1,size.x >> 1), maxi(1,size.y >> 1))
		var offset := im.get_mipmap_offset(level)
		# Las celdas menores de 4x4 ya no representan bien el motivo individual.
		var merged := size.x < 4*grid.x or size.y < 4*grid.y
		var layout := Vector2i.ONE if merged else grid
		var before := 0
		var after := 0
		var initial_error := 0.0
		var final_error := 0.0
		for y in layout.y:
			for x in layout.x:
				var cell := Vector2i(x,y)
				var rect := region(size, layout, cell)
				var bins := histogram(data, offset, size.x, rect)
				var target := rect.get_area()*(average if merged else float(fractions[cell]))
				var cut := threshold(bins, target)
				var raw := visible_count(bins, 128)
				var fixed := visible_count(bins, cut)
				before += raw
				after += fixed
				initial_error += absf(raw-target)
				final_error += absf(fixed-target)
				if cut == 128:
					continue
				var lookup := PackedByteArray()
				lookup.resize(256)
				for a in 256:
					# Dos tramos monótonos. Conservar 0 y 255 y recolocar el corte en 128.
					lookup[a] = floori(128.0*a/cut) if a < cut else 255 - floori(127.0*(255-a)/maxi(1,255-cut))
				for row in range(rect.position.y, rect.end.y):
					var start := offset + 4*(row*size.x + rect.position.x) + 3
					for i in range(start, start + rect.size.x*4, 4):
						data[i] = lookup[data[i]]
		var pixels := float(size.x*size.y)
		report.append({"width":size.x, "before":before/pixels, "after":after/pixels,
			"error_before":initial_error/pixels, "error_after":final_error/pixels})
	return Image.create_from_data(im.get_width(), im.get_height(), true, Image.FORMAT_RGBA8, data)

static func texture_for(source: Texture2D, grid: Vector2i) -> Texture2D:
	var key := str(source.get_instance_id(), ":", grid)
	if cache.has(key):
		var hit = cache[key].get_ref()
		if hit != null:
			return hit
	var image := corrected(source.get_image(), grid, [])
	if image == null:
		push_error("Atlas incompatible con la corrección de cobertura")
		return source
	var texture := ImageTexture.create_from_image(image)
	cache[key] = weakref(texture)
	return texture

func _ready() -> void:
	configure(self)

func configure(node: Node) -> void:
	if node is MeshInstance3D and node.mesh:
		node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_DOUBLE_SIDED
		for i in node.mesh.get_surface_count():
			var source = node.mesh.surface_get_material(i)
			if not source is StandardMaterial3D or source.resource_name != "Painted_Foliage" or source.albedo_texture == null:
				continue
			var mat: StandardMaterial3D = source.duplicate()
			mat.albedo_texture = texture_for(source.albedo_texture, LAYOUTS[atlas])
			mat.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
			mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
			mat.alpha_scissor_threshold = .5
			mat.alpha_antialiasing_mode = BaseMaterial3D.ALPHA_ANTIALIASING_OFF
			mat.cull_mode = BaseMaterial3D.CULL_DISABLED
			node.set_surface_override_material(i, mat)
	for child in node.get_children():
		configure(child)
