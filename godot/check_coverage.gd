extends SceneTree
## Verificación sin render sobre los atlas originales. Las capturas se revisan aparte.
const Coverage = preload("res://foliage_coverage.gd")

func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	var results := {}
	var passed := true
	for directory in ["roble-pintado/v0.3.0", "roble-centenario/v0.1.0", "pino-pintado/v0.1.0", "pasto-pintado/v0.1.0"]:
		var source := Image.load_from_file(args[0].path_join(directory).path_join("foliage.png"))
		if source == null or source.generate_mipmaps() != OK:
			quit(1)
			return
		var grid: Vector2i = Coverage.LAYOUTS[1 if directory.begins_with("pino") else 2 if directory.begins_with("pasto") else 0]
		var levels := []
		var original := source.get_data()
		var output := Coverage.corrected(source, grid, levels)
		if not output or output.get_mipmap_count() != source.get_mipmap_count():
			quit(1)
			return
		var bytes := output.get_data()
		var first := source.get_mipmap_offset(1)
		passed = passed and source.get_data() == original and bytes.slice(0,first) == original.slice(0,first)
		for i in range(first, bytes.size(), 4):
			if bytes[i] != original[i] or bytes[i+1] != original[i+1] or bytes[i+2] != original[i+2]:
				passed = false
			if original[i+3] == 0 and bytes[i+3] != 0:
				passed = false
		var improved := false
		for level in range(1, levels.size()):
			var row: Dictionary = levels[level]
			passed = passed and row.error_after <= row.error_before + 1e-8
			improved = improved or row.error_after < row.error_before - 1e-5
			var count := 0
			var start := output.get_mipmap_offset(level)
			var end := bytes.size() if level == output.get_mipmap_count() else output.get_mipmap_offset(level+1)
			for i in range(start+3, end, 4):
				if bytes[i] >= 128: count += 1
			passed = passed and is_equal_approx(float(count)*4/(end-start), row.after)
		results[directory] = levels
		passed = passed and improved
	var file := FileAccess.open(args[1],FileAccess.WRITE)
	file.store_string(JSON.stringify({"passed":passed, "atlases":results, "godot":Engine.get_version_info()}, "  "))
	file.close()
	quit(0 if passed else 1)
