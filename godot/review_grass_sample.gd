extends SceneTree
## G0: revisión visual acotada; composición estática, sin población de mundo.
var report := {"passed": true, "errors": [], "captures": [], "materials": []}
var config: Dictionary
var scene: Node3D
var content: Node3D
var camera: Camera3D
var environment: Environment
var grass_material: StandardMaterial3D

func _initialize() -> void:
	call_deferred("run")

func check(ok: bool, message: String) -> void:
	if not ok:
		report.passed = false
		report.errors.append(message)

func setup(node: Node, grass: bool) -> void:
	if node is MeshInstance3D:
		node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_DOUBLE_SIDED
		for surface in node.mesh.get_surface_count():
			var mat: StandardMaterial3D = node.get_active_material(surface)
			check(mat != null, "Material ausente")
			if mat == null: continue
			var leaf: bool = mat.resource_name == "Painted_Foliage"
			if grass:
				if grass_material == null:
					grass_material = mat.duplicate()
				mat = grass_material
			else:
				mat = mat.duplicate()
			mat.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
			mat.cull_mode = BaseMaterial3D.CULL_DISABLED
			if leaf:
				check(mat.transparency == BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR, "Follaje sin MASK")
				check(absf(mat.alpha_scissor_threshold-.5)<.001, "Umbral alterado")
				mat.alpha_antialiasing_mode = BaseMaterial3D.ALPHA_ANTIALIASING_OFF
			if grass:
				check(mat.albedo_texture != null, "Textura ausente")
				var im := mat.albedo_texture.get_image()
				check(im.has_mipmaps(), "Mipmaps ausentes")
				check(im.get_width()<=2048 and im.get_height()<=2048, "Atlas excesivo")
				check(absf(mat.roughness-.95)<.001, "Rugosidad alterada")
				var arrays = node.mesh.surface_get_arrays(surface)
				var indices = arrays[Mesh.ARRAY_INDEX]
				check(indices.size()==36, "La mata debe tener12 triángulos")
			node.set_surface_override_material(surface, mat)
	for child in node.get_children(): setup(child, grass)

func clear_content() -> void:
	for child in content.get_children():
		content.remove_child(child)
		child.queue_free()

func grass(seed: int, position: Vector3, yaw: float = 0.0, scale_factor: float = 1.0) -> Node3D:
	var node: Node3D = load("res://grass-"+str(seed)+".glb").instantiate()
	content.add_child(node)
	node.position = position
	node.rotation.y = yaw
	node.scale = Vector3.ONE*scale_factor
	setup(node, true)
	return node

func capture(id: String, target: Vector3, direction: Vector3, size: float, dark: bool=false) -> void:
	camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	camera.size = size
	camera.position = target+direction.normalized()*maxf(size*2,2)
	camera.look_at(target, Vector3.FORWARD if absf(direction.normalized().y)>.99 else Vector3.UP)
	environment.background_color = Color("202b32") if dark else Color("e7e3d7")
	await process_frame
	await process_frame
	await RenderingServer.frame_post_draw
	var path: String = config.output+"/"+id+".png"
	var im := root.get_texture().get_image()
	check(im.get_width()==900 and im.get_height()==900,"Captura incorrecta")
	check(im.save_png(path)==OK,"No se pudo guardar captura")
	report.captures.append(path)

func run() -> void:
	config = JSON.parse_string(FileAccess.get_file_as_string(OS.get_cmdline_user_args()[0]))
	root.size = Vector2i(900,900)
	root.scaling_3d_scale = 1.0
	root.msaa_3d = Viewport.MSAA_4X
	scene = Node3D.new(); scene.name="GrassSample";root.add_child(scene)
	content = Node3D.new();content.name="Content";scene.add_child(content)
	var world := WorldEnvironment.new();environment=Environment.new();world.environment=environment;scene.add_child(world)
	environment.background_mode=Environment.BG_COLOR
	environment.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
	environment.ambient_light_color=Color.WHITE;environment.ambient_light_energy=.35
	environment.tonemap_mode=Environment.TONE_MAPPER_LINEAR
	var sun := DirectionalLight3D.new();sun.name="Sun";scene.add_child(sun)
	sun.rotation_degrees=Vector3(-45,-30,0);sun.light_energy=.75;sun.shadow_enabled=true
	camera=Camera3D.new();camera.name="Camera";scene.add_child(camera);camera.current=true;camera.far=200
	for value in config.seeds:
		var seed: int = int(value)
		clear_content();grass(seed,Vector3.ZERO)
		await capture(str(seed)+"-front",Vector3(0,.21,0),Vector3(0,.18,1),.85)
		await capture(str(seed)+"-side",Vector3(0,.21,0),Vector3(1,.18,0),.85)
		await capture(str(seed)+"-perspective",Vector3(0,.21,0),Vector3(1,.65,1),.85)
		await capture(str(seed)+"-top",Vector3(0,.1,0),Vector3.UP,.85)
		await capture(str(seed)+"-far",Vector3(0,.21,0),Vector3(1,.65,1),2.4)
		await capture(str(seed)+"-dark",Vector3(0,.21,0),Vector3(1,.65,1),.85,true)
	clear_content()
	for i in range(4):grass(config.seeds[i],Vector3((i-1.5)*.7,0,0))
	await capture("variants",Vector3(0,.18,0),Vector3(1,1,3),3.4)
	clear_content()
	var oak: Node3D=load("res://oak.glb").instantiate();content.add_child(oak);setup(oak,false)
	for p in config.placements:grass(p.seed,Vector3(p.x,0,p.z),p.yaw,p.scale)
	var ground:=MeshInstance3D.new();ground.name="DiagnosticGround";var plane:=PlaneMesh.new();plane.size=Vector2(32,32);ground.mesh=plane
	var mat:=StandardMaterial3D.new();mat.albedo_color=Color("706c4d");mat.roughness=1;ground.material_override=mat;ground.position.y=-.006;content.add_child(ground)
	await capture("patch-close",Vector3(.2,.7,.7),Vector3(1,.75,1),7.8)
	await capture("patch-top",Vector3.ZERO,Vector3(0,1,.1),8.0)
	await capture("oak-context",Vector3(0,6,0),Vector3(1,.55,1),20.0)
	for node in scene.get_children():node.owner=scene
	func_owner(content)
	var packed:=PackedScene.new();check(packed.pack(scene)==OK,"Escena no empaquetada");check(ResourceSaver.save(packed,"res://sample.tscn")==OK,"Escena no guardada")
	report.engine=Engine.get_version_info();report.gpu=RenderingServer.get_video_adapter_name();report.patch_instances=config.placements.size();report.patch_triangles=config.placements.size()*12
	var file:=FileAccess.open(config.report,FileAccess.WRITE);file.store_string(JSON.stringify(report,"  "));file.close()
	scene.queue_free()
	await process_frame
	await process_frame
	quit(0 if report.passed else 1)

func func_owner(node: Node) -> void:
	for child in node.get_children():
		child.scene_file_path = ""
		child.owner=scene
		func_owner(child)
