extends CharacterBody3D
const WALK_SPEED: float = 4.6
const SPRINT_SPEED: float = 7.2
const JUMP_VELOCITY: float = 5.0
const LOOK_SENSITIVITY: float = 0.0022
const INTERACTION_RANGE: float = 6.0
var hud: Node
var _spring_arm: SpringArm3D
var _camera: Camera3D
var _prompt_refresh: float = 0.0

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_PAUSABLE
	_build_player()

func _build_player() -> void:
	var collision := CollisionShape3D.new()
	var capsule_shape := CapsuleShape3D.new()
	capsule_shape.radius = 0.34
	capsule_shape.height = 1.8
	collision.shape = capsule_shape
	collision.position.y = 0.9
	add_child(collision)

	_build_humanoid()

	var camera_pivot := Node3D.new()
	camera_pivot.name = "CameraPivot"
	camera_pivot.position = Vector3(0.0, 1.55, 0.0)
	add_child(camera_pivot)
	_spring_arm = SpringArm3D.new()
	_spring_arm.name = "ThirdPersonSpringArm"
	_spring_arm.spring_length = 4.4
	_spring_arm.margin = 0.18
	_spring_arm.collision_mask = 1
	camera_pivot.add_child(_spring_arm)
	_camera = Camera3D.new()
	_camera.name = "ThirdPersonCamera"
	_camera.current = true
	_camera.fov = 72.0
	_spring_arm.add_child(_camera)

func _build_humanoid() -> void:
	var model := Node3D.new()
	model.name = "Humanoid"
	add_child(model)

	var skin := _make_material(Color(0.72, 0.48, 0.34), 0.82)
	var shirt := _make_material(Color(0.12, 0.34, 0.43), 0.76)
	var trousers := _make_material(Color(0.12, 0.16, 0.23), 0.84)
	var shoes := _make_material(Color(0.055, 0.07, 0.085), 0.9)
	var hair := _make_material(Color(0.12, 0.075, 0.045), 0.92)
	var accent := _make_material(Color(0.82, 0.57, 0.25), 0.7)

	_add_capsule_part(model, "Torso", Vector3(0.0, 1.12, 0.0), Vector3(0.48, 0.62, 0.28), shirt)
	_add_sphere_part(model, "Head", Vector3(0.0, 1.67, 0.0), Vector3(0.22, 0.25, 0.22), skin)
	_add_sphere_part(model, "Hair", Vector3(0.0, 1.83, -0.015), Vector3(0.225, 0.13, 0.225), hair)
	_add_capsule_part(model, "Neck", Vector3(0.0, 1.43, 0.0), Vector3(0.13, 0.16, 0.13), skin)
	_add_box_part(model, "Belt", Vector3(0.0, 0.82, 0.0), Vector3(0.43, 0.09, 0.27), accent)

	var left_arm := _make_limb(model, "LeftArmPivot", Vector3(-0.31, 1.37, 0.0), 0.59, 0.105, shirt, skin)
	var right_arm := _make_limb(model, "RightArmPivot", Vector3(0.31, 1.37, 0.0), 0.59, 0.105, shirt, skin)
	var left_leg := _make_limb(model, "LeftLegPivot", Vector3(-0.14, 0.83, 0.0), 0.76, 0.13, trousers, shoes)
	var right_leg := _make_limb(model, "RightLegPivot", Vector3(0.14, 0.83, 0.0), 0.76, 0.13, trousers, shoes)

	var badge := MeshInstance3D.new()
	badge.name = "ChestBadge"
	var badge_mesh := BoxMesh.new()
	badge_mesh.size = Vector3(0.105, 0.105, 0.025)
	badge.mesh = badge_mesh
	badge.position = Vector3(0.13, 1.24, 0.145)
	badge.material_override = accent
	model.add_child(badge)

	var animation_player := AnimationPlayer.new()
	animation_player.name = "CharacterAnimationPlayer"
	model.add_child(animation_player)
	var library := AnimationLibrary.new()
	library.add_animation("idle", _make_character_animation(2.4, [
		[left_arm, 0.025, 0.0], [right_arm, -0.025, 0.0],
		[left_leg, 0.012, 0.0], [right_leg, -0.012, 0.0]
	]))
	library.add_animation("walk", _make_character_animation(0.82, [
		[left_arm, 0.48, 0.0], [right_arm, -0.48, 0.0],
		[left_leg, -0.58, 0.0], [right_leg, 0.58, 0.0]
	]))
	library.add_animation("run", _make_character_animation(0.52, [
		[left_arm, 0.78, 0.0], [right_arm, -0.78, 0.0],
		[left_leg, -0.92, 0.0], [right_leg, 0.92, 0.0]
	]))
	library.add_animation("jump", _make_character_animation(0.42, [
		[left_arm, -0.82, 0.0], [right_arm, -0.82, 0.0],
		[left_leg, 0.35, 0.0], [right_leg, 0.35, 0.0]
	], false))
	animation_player.add_animation_library("", library)
	animation_player.play("idle")

func _make_material(color: Color, roughness: float) -> StandardMaterial3D:
	var material := StandardMaterial3D.new()
	material.albedo_color = color
	material.roughness = roughness
	return material

func _add_capsule_part(parent: Node3D, part_name: String, at: Vector3, dimensions: Vector3, material: Material) -> void:
	var instance := MeshInstance3D.new()
	instance.name = part_name
	var mesh := CapsuleMesh.new()
	mesh.radius = dimensions.x * 0.5
	mesh.height = dimensions.y
	instance.mesh = mesh
	instance.position = at
	instance.material_override = material
	parent.add_child(instance)

func _add_sphere_part(parent: Node3D, part_name: String, at: Vector3, dimensions: Vector3, material: Material) -> void:
	var instance := MeshInstance3D.new()
	instance.name = part_name
	var mesh := SphereMesh.new()
	mesh.radius = 0.5
	mesh.height = 1.0
	instance.mesh = mesh
	instance.scale = dimensions
	instance.position = at
	instance.material_override = material
	parent.add_child(instance)

func _add_box_part(parent: Node3D, part_name: String, at: Vector3, dimensions: Vector3, material: Material) -> void:
	var instance := MeshInstance3D.new()
	instance.name = part_name
	var mesh := BoxMesh.new()
	mesh.size = dimensions
	instance.mesh = mesh
	instance.position = at
	instance.material_override = material
	parent.add_child(instance)

func _make_limb(parent: Node3D, pivot_name: String, at: Vector3, length: float, radius: float, upper_material: Material, lower_material: Material) -> Node3D:
	var pivot := Node3D.new()
	pivot.name = pivot_name
	pivot.position = at
	parent.add_child(pivot)
	var upper := MeshInstance3D.new()
	upper.name = "Upper"
	var upper_mesh := CapsuleMesh.new()
	upper_mesh.radius = radius
	upper_mesh.height = length * 0.56
	upper.mesh = upper_mesh
	upper.position.y = -length * 0.25
	upper.material_override = upper_material
	pivot.add_child(upper)
	var lower := MeshInstance3D.new()
	lower.name = "Lower"
	var lower_mesh := CapsuleMesh.new()
	lower_mesh.radius = radius * 0.78
	lower_mesh.height = length * 0.48
	lower.mesh = lower_mesh
	lower.position.y = -length * 0.68
	lower.material_override = lower_material
	pivot.add_child(lower)
	return pivot

func _make_character_animation(duration: float, limbs: Array, loop: bool = true) -> Animation:
	var animation := Animation.new()
	animation.length = duration
	animation.loop_mode = Animation.LOOP_LINEAR if loop else Animation.LOOP_NONE
	for limb_data in limbs:
		var limb: Node3D = limb_data[0]
		var amplitude: float = float(limb_data[1])
		var offset: float = float(limb_data[2])
		var track := animation.add_track(Animation.TYPE_VALUE)
		animation.track_set_path(track, NodePath(str(limb.name) + ":rotation"))
		animation.track_insert_key(track, 0.0, Vector3(amplitude + offset, 0.0, 0.0))
		animation.track_insert_key(track, duration * 0.5, Vector3(-amplitude + offset, 0.0, 0.0))
		animation.track_insert_key(track, duration, Vector3(amplitude + offset, 0.0, 0.0))
	return animation

func _update_character_animation() -> void:
	var animation_player := get_node_or_null("Humanoid/CharacterAnimationPlayer") as AnimationPlayer
	if animation_player == null:
		return
	var desired: String
	if not is_on_floor():
		desired = "jump"
	elif Vector2(velocity.x, velocity.z).length() > SPRINT_SPEED * 0.72:
		desired = "run"
	elif Vector2(velocity.x, velocity.z).length() > 0.35:
		desired = "walk"
	else:
		desired = "idle"
	if animation_player.current_animation != desired:
		animation_player.play(desired, 0.12)

func _physics_process(delta: float) -> void:
	var input_axis := Input.get_vector("move_left", "move_right", "move_forward", "move_back")
	var local_direction := Vector3(input_axis.x, 0.0, input_axis.y)
	var direction := (global_transform.basis * local_direction).normalized()
	var speed := SPRINT_SPEED if Input.is_action_pressed("sprint") else WALK_SPEED
	if direction.length_squared() > 0.001:
		velocity.x = direction.x * speed
		velocity.z = direction.z * speed
	else:
		velocity.x = move_toward(velocity.x, 0.0, WALK_SPEED * 7.0 * delta)
		velocity.z = move_toward(velocity.z, 0.0, WALK_SPEED * 7.0 * delta)
	var gravity := float(ProjectSettings.get_setting("physics/3d/default_gravity", 9.8))
	if not is_on_floor():
		velocity.y -= gravity * delta
	elif Input.is_action_just_pressed("jump"):
		velocity.y = JUMP_VELOCITY
	else:
		velocity.y = 0.0
	move_and_slide()
	if Input.is_action_just_pressed("camera_zoom_in"):
		_adjust_camera_zoom(-0.55)
	elif Input.is_action_just_pressed("camera_zoom_out"):
		_adjust_camera_zoom(0.55)
	_update_character_animation()
	if Input.is_action_just_pressed("interact"):
		_try_interact()
	_prompt_refresh -= delta
	if _prompt_refresh <= 0.0:
		_prompt_refresh = 0.12
		_update_interaction_prompt()

func _input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.pressed:
		if event.button_index == MOUSE_BUTTON_WHEEL_UP:
			_adjust_camera_zoom(-0.55)
		elif event.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			_adjust_camera_zoom(0.55)
	elif event is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		_apply_look(event.relative)
	elif event is InputEventScreenDrag:
		var viewport_width: float = get_viewport().get_visible_rect().size.x
		if event.position.x > viewport_width * 0.42:
			_apply_look(event.relative)

func _adjust_camera_zoom(amount: float) -> void:
	if _spring_arm == null:
		return
	_spring_arm.spring_length = clampf(_spring_arm.spring_length + amount, 2.2, 7.5)

func _apply_look(relative: Vector2) -> void:
	rotate_y(-relative.x * LOOK_SENSITIVITY)
	if _spring_arm != null:
		_spring_arm.rotation.x = clampf(
			_spring_arm.rotation.x - relative.y * LOOK_SENSITIVITY,
			deg_to_rad(-52.0),
			deg_to_rad(28.0)
		)

func _interaction_target() -> Node:
	if _camera == null or not is_inside_tree():
		return null
	var origin := global_position + Vector3(0.0, 1.35, 0.0)
	var direction := -_camera.global_transform.basis.z.normalized()
	var query := PhysicsRayQueryParameters3D.create(origin, origin + direction * INTERACTION_RANGE)
	query.exclude = [get_rid()]
	query.collision_mask = 1
	var hit := get_world_3d().direct_space_state.intersect_ray(query)
	if hit.is_empty():
		return null
	return hit.get("collider") as Node

func _update_interaction_prompt() -> void:
	if hud == null or not is_instance_valid(hud):
		return
	var target := _interaction_target()
	if target != null and target.has_method("get_interaction_label"):
		hud.call("set_prompt", "E  ·  " + str(target.call("get_interaction_label")))
	else:
		hud.call("set_prompt", "")

func _try_interact() -> void:
	var target := _interaction_target()
	if target == null or not target.has_method("interact"):
		return
	var message: Variant = target.call("interact", self)
	if hud != null and is_instance_valid(hud):
		hud.call("show_message", str(message))
