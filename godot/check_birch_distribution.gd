extends SceneTree
func _initialize():
	call_deferred("run")
func run():
	var scene = load("res://preview.tscn").instantiate()
	root.add_child(scene)
	for i in 4:
		for j in 4:
			var key := InputEventKey.new()
			key.keycode = KEY_1 + j
			key.pressed = true
			scene._unhandled_input(key)
			await process_frame
			var name = "res://%d-%s.glb" % [scene.first_seed+i,scene.names[j]]
			if scene.branch.scene_file_path != name or scene.branch.find_children("*","MeshInstance3D").size() != 1:
				push_error(name)
				quit(1)
				return
		var arrow := InputEventKey.new()
		arrow.keycode = KEY_RIGHT
		arrow.pressed = true
		scene._unhandled_input(arrow)
	await process_frame
	await RenderingServer.frame_post_draw
	print("16 ramas cargadas con los controles del visor")
	quit(0)
