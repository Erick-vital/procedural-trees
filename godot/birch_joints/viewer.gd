extends "res://birch/viewer.gd"

var focus := 0
var focus_picker := OptionButton.new()
var light: DirectionalLight3D
var wood_toggle: CheckBox


func _ready() -> void:
	await super._ready()
	light = find_children("*","DirectionalLight3D",false,false)[0]
	light.light_energy = .59
	light.rotation_degrees = Vector3(-48, -54, 0)
	var world := find_children("*","WorldEnvironment",false,false)[0] as WorldEnvironment
	world.environment.ambient_light_energy = .34
	selector.set_item_text(0,"A2   ·   Original")
	var restored: bool = cases[current].variants[1] == "a4"
	selector.set_item_text(1,"A4   ·   Ramas" if restored else "A3   ·   Uniones")
	for item in ["Raíces", "Primera rama", "Segunda rama", "Tercera rama", "Árbol completo"]:
		focus_picker.add_item(item)
	column.add_child(focus_picker)
	column.move_child(focus_picker,3)
	focus_picker.item_selected.connect(set_focus)
	wood_toggle = column.get_child(column.get_child_count()-1)
	wind.strength = 0
	column.find_children("*","HSlider",true,false)[1].value = 0
	select(1 if restored else 2)
	set_focus(0)
	if "--joints" in OS.get_cmdline_user_args():
		reviewer = load("res://birch_joints/review.gd").new()
		reviewer.run(self)


func set_focus(index: int) -> void:
	focus = index
	focus_picker.select(index)
	wood_toggle.button_pressed = focus > 0 and focus < 4
	reset_camera()


func select(index: int) -> void:
	mode = index
	selector.select(index)
	for i in 2:
		trees[i].visible = mode == i or mode == 2
	if mode == 2:
		heading.text = "A2 izquierda    /    %s derecha" % str(cases[current].variants[1]).to_upper()
	else:
		heading.text = "%d tris    ·    Viento en GPU" % int(cases[current].triangles[mode])
	frame()


func reset_camera() -> void:
	zoom = 1
	if focus == 4:
		super.reset_camera()
		return
	if focus == 0:
		yaw = -.65
		pitch = .34
		center = Vector3(0,.30,0)
	else:
		var target = cases[current].joints[focus-1]
		var p = target.center
		center = Vector3(p[0],p[1],p[2])
		yaw = target.yaw
		pitch = .06
	frame()


func frame() -> void:
	if not light:
		return
	if focus == 4:
		light.directional_shadow_max_distance = 165
		camera.near = .05
		super.frame()
		return
	var viewport := get_viewport().get_visible_rect().size
	var margin := 310.0 / viewport.y if panel.visible else 0.0
	var width := 1.65 if focus == 0 else .84
	var height := 1.04 if focus == 0 else .68
	var pair := mode == 2
	camera.size = maxf(height, width*(2 if pair else 1)/maxf(.25,viewport.aspect()-margin)) / zoom
	var right := Vector3.RIGHT.rotated(Vector3.UP,yaw)
	var target := center + right * margin * camera.size * .5
	for i in 2:
		trees[i].position = right*(i-.5)*width if pair else Vector3.ZERO
	var eye := Vector3(0, sin(pitch), cos(pitch)).rotated(Vector3.UP,yaw)
	light.directional_shadow_max_distance = 9
	camera.near = .05
	camera.look_at_from_position(target + 4*eye,target)
