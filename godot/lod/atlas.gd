extends SceneTree
## Dieciséis acimuts del maestro en reposo, con el mismo sol y ambiente del visor.
func _initialize() -> void:
	render.call_deferred()


func render() -> void:
	var view := SubViewport.new()
	view.size = Vector2i(512, 512)
	view.transparent_bg = true
	view.own_world_3d = true
	view.msaa_3d = Viewport.MSAA_4X
	view.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(view)
	var camera := Camera3D.new()
	camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	camera.environment = Environment.new()
	camera.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	camera.environment.ambient_light_color = Color("#f4f8ff")
	camera.environment.ambient_light_energy = 0.55
	view.add_child(camera)
	var sun := DirectionalLight3D.new()
	sun.light_energy = 1.25
	sun.light_color = Color("#fff7e8")
	sun.rotation_degrees = Vector3(-43,-35,0)
	sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 165
	sun.shadow_bias = 0.08
	sun.shadow_normal_bias = 1.5
	view.add_child(sun)
	var tree := MeshInstance3D.new()
	tree.mesh = load("res://lod0.res")
	tree.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_DOUBLE_SIDED
	view.add_child(tree)
	camera.size = 26
	var center := Vector3(0, 7, 0)
	var atlas := Image.create(2048, 2048, false, Image.FORMAT_RGBA8)
	for i in 16:
		camera.look_at_from_position(center + Vector3.BACK.rotated(Vector3.UP, i*TAU/16.0)*92, center)
		for frame in 2:
			await process_frame
			RenderingServer.force_draw(false)
		var im := view.get_texture().get_image()
		im.convert(Image.FORMAT_RGBA8)
		if im.get_used_rect().size.x < 250 or im.get_pixel(0,0).a > 0.01:
			push_error("Vista vacía o fondo opaco")
			quit(1)
			return
		im.fix_alpha_edges()
		atlas.blit_rect(im, Rect2i(0,0,512,512), Vector2i(i%4, i/4)*512)
	quit(0 if atlas.save_png("res://impostor.png") == OK else 1)
