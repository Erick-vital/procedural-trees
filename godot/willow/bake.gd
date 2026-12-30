extends "res://wind/bake.gd"

func _initialize() -> void:
	var cameras: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://cameras.json"))
	for seed_value in cameras:
		for suffix in cameras[seed_value].get("variants", ["reference", "foliage"]):
			if not bake(str(seed_value)+"-"+suffix, "res://willow/leaves.gdshader"):
				push_error("No se pudo preparar la rama de sauce")
				quit(1)
				return
	quit()
