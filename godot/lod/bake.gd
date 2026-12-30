extends "res://wind/bake.gd"

func _initialize() -> void:
	for level in 4:
		if not bake("lod" + str(level)):
			push_error("No se pudo preparar el LOD " + str(level))
			quit(1)
			return
	quit()
