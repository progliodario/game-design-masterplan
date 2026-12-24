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
	capsule_shape.radius = 0.38
	capsule_shape.height = 1.8
	collision.shape = capsule_shape
	collision.position.y = 0.9
	add_child(collision)
	var visual := MeshInstance3D.new()
	var capsule_mesh := CapsuleMesh.new()
	capsule_mesh.radius = 0.38
	capsule_mesh.height = 1.8
	visual.mesh = capsule_mesh
	visual.position.y = 0.9
	var clothing := StandardMaterial3D.new()
	clothing.albedo_color = Color(0.17, 0.35, 0.62)
	clothing.roughness = 0.78
	visual.material_override = clothing
	add_child(visual)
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
	if Input.is_action_just_pressed("interact"):
		_try_interact()
	_prompt_refresh -= delta
	if _prompt_refresh <= 0.0:
		_prompt_refresh = 0.12
		_update_interaction_prompt()

func _input(event: InputEvent) -> void:
	if event is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		_apply_look(event.relative)
	elif event is InputEventScreenDrag:
		var viewport_width: float = get_viewport().get_visible_rect().size.x
		if event.position.x > viewport_width * 0.42:
			_apply_look(event.relative)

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
