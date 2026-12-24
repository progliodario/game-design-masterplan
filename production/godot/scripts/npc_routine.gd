extends CharacterBody3D
const WALK_SPEED: float = 1.65
const ARRIVAL_DISTANCE: float = 0.42
var waypoints: Array[Vector3] = []
var waypoint_index: int = 0
var _dialogue_index: int = 0
var _simulation_client: Node
var _nameplate: Label3D
var _activity_label: Label3D
var _social_command_sequence: int = 0

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_PAUSABLE
	_build_body()

func configure_waypoints(points: Array) -> void:
	waypoints.clear()
	for point in points:
		if point is Vector3:
			waypoints.append(point)
	waypoint_index = 0

func set_simulation_client(client: Node) -> void:
	_simulation_client = client


func refresh_kernel_status() -> bool:
	if _simulation_client == null or not bool(_simulation_client.call("is_connected_to_sidecar")):
		return false
	var person_response: Dictionary = await _simulation_client.call(
		"request", "read_person", {"person_id": "resident-luca"}
	)
	if not bool(person_response.get("ok", false)):
		return false
	var person_data: Dictionary = person_response.get("result", {})
	var activity_response: Dictionary = await _simulation_client.call(
		"request", "read_activity_plan", {"person_id": "resident-luca"}
	)
	if not bool(activity_response.get("ok", false)):
		return false
	var nearby_response: Dictionary = await _simulation_client.call(
		"request", "read_nearby",
		{
			"actor_id": "resident-luca",
			"location_id": str(person_data.get("location_id", "node-residence-a")),
			"limit": 8
		}
	)
	if not bool(nearby_response.get("ok", false)):
		return false
	var clock_response: Dictionary = await _simulation_client.call("request", "read_clock")
	if clock_response.get("ok", false):
		var scene_for_clock: Node = get_tree().current_scene
		var clock_hud: Node = scene_for_clock.get_node_or_null("GameHUD") if scene_for_clock != null else null
		if clock_hud != null:
			clock_hud.call("set_world_clock", str(clock_response.get("result", "")))
	var activity_data: Variant = person_data.get("current_activity")
	var activity_text: String = "libero"
	if typeof(activity_data) == TYPE_DICTIONARY:
		activity_text = str(activity_data.get("activity_id", activity_data.get("kind", "attività")))
	elif activity_data != null:
		activity_text = str(activity_data)
	var plan_data: Dictionary = activity_response.get("result", {})
	var selected_plan: Variant = plan_data.get("selected")
	var plan_text: String = str(plan_data.get("reason", plan_data.get("status", "nessuna attività pianificata")))
	if typeof(selected_plan) == TYPE_DICTIONARY:
		plan_text = str(selected_plan.get("activity_id", selected_plan.get("action_id", "piano disponibile")))
	if plan_text.length() > 72:
		plan_text = plan_text.substr(0, 69) + "..."
	var needs_value: Variant = person_data.get("needs", {})
	var needs_parts: PackedStringArray = []
	if typeof(needs_value) == TYPE_DICTIONARY:
		var need_keys: Array = needs_value.keys()
		need_keys.sort()
		for need_key in need_keys:
			if needs_parts.size() >= 4:
				break
			needs_parts.append("%s %s" % [str(need_key).replace("_", " "), str(needs_value[need_key])])
	var needs_message: String = "Bisogni di Luca: " + (" · ".join(needs_parts) if not needs_parts.is_empty() else "dati non disponibili")
	var nearby_entities: Array = nearby_response.get("result", {}).get("entities", [])
	var message: String = "%s · attività: %s · piano: %s · vicini: %d" % [
		str(person_data.get("name", "Luca")),
		activity_text,
		plan_text,
		nearby_entities.size()
	]
	var scene: Node = get_tree().current_scene
	var hud: Node = scene.get_node_or_null("GameHUD") if scene != null else null
	if hud != null:
		hud.call("set_npc_status", message)
		hud.call("set_needs_status", needs_message)
	if _activity_label != null:
		_activity_label.text = plan_text if activity_text == "libero" else activity_text
	return true


func set_offline_status() -> void:
	if _activity_label != null:
		_activity_label.text = "Simulazione offline"
	var scene: Node = get_tree().current_scene
	var hud: Node = scene.get_node_or_null("GameHUD") if scene != null else null
	if hud != null:
		hud.call("set_needs_status", "Bisogni di Luca: kernel offline")


func dispatch_social_interaction(action_id: String) -> bool:
	if _simulation_client == null or not bool(_simulation_client.call("is_connected_to_sidecar")):
		return false
	_social_command_sequence += 1
	var command_id: String = "godot-luca-social-%d-%d" % [Time.get_ticks_usec(), _social_command_sequence]
	var command: Dictionary = {
		"command_id": command_id,
		"actor_id": "resident-ada",
		"action": "social_interaction",
		"target_id": "resident-luca",
		"arguments": {"action_id": action_id, "channel": "in_person"}
	}
	var response: Dictionary = await _simulation_client.call("request", "dispatch_command", command)
	if not bool(response.get("ok", false)):
		return false
	var receipt: Dictionary = response.get("result", {})
	var completed: bool = str(receipt.get("status", "")) == "completed" and bool(receipt.get("success", false))
	var hud_message: String = "Luca: interazione sociale registrata." if completed else "Luca: in questo momento non è possibile."
	if not completed:
		hud_message = "Luca: " + str(receipt.get("error_message", "interazione non accettata"))
	var scene: Node = get_tree().current_scene
	var hud: Node = scene.get_node_or_null("GameHUD") if scene != null else null
	if hud != null:
		hud.call("show_message", hud_message)
	if completed:
		await refresh_kernel_status()
	return completed


func _build_body() -> void:
	var shape_node := CollisionShape3D.new()
	var shape := CapsuleShape3D.new()
	shape.radius = 0.34
	shape.height = 1.72
	shape_node.shape = shape
	shape_node.position.y = 0.86
	add_child(shape_node)
	var visual := MeshInstance3D.new()
	var capsule := CapsuleMesh.new()
	capsule.radius = 0.34
	capsule.height = 1.72
	visual.mesh = capsule
	visual.position.y = 0.86
	var material := StandardMaterial3D.new()
	material.albedo_color = Color(0.77, 0.47, 0.28)
	material.roughness = 0.82
	visual.material_override = material
	add_child(visual)
	var head := MeshInstance3D.new()
	var head_mesh := SphereMesh.new()
	head_mesh.radius = 0.22
	head_mesh.height = 0.44
	head.mesh = head_mesh
	head.position = Vector3(0.0, 1.83, 0.0)
	var skin := StandardMaterial3D.new()
	skin.albedo_color = Color(0.76, 0.57, 0.43)
	head.material_override = skin
	add_child(head)

	_nameplate = Label3D.new()
	_nameplate.name = "Nameplate"
	_nameplate.text = "Luca"
	_nameplate.position = Vector3(0.0, 2.45, 0.0)
	_nameplate.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	_nameplate.font_size = 42
	_nameplate.pixel_size = 0.005
	_nameplate.outline_size = 8
	_nameplate.outline_modulate = Color(0.04, 0.06, 0.08, 0.92)
	_nameplate.modulate = Color(1.0, 0.94, 0.78)
	add_child(_nameplate)

	_activity_label = Label3D.new()
	_activity_label.name = "ActivityLabel"
	_activity_label.text = "Nel quartiere"
	_activity_label.position = Vector3(0.0, 2.08, 0.0)
	_activity_label.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	_activity_label.font_size = 28
	_activity_label.pixel_size = 0.0045
	_activity_label.outline_size = 6
	_activity_label.outline_modulate = Color(0.04, 0.06, 0.08, 0.92)
	_activity_label.modulate = Color(0.82, 0.92, 1.0)
	add_child(_activity_label)

func _physics_process(delta: float) -> void:
	if waypoints.is_empty():
		velocity.x = move_toward(velocity.x, 0.0, WALK_SPEED)
		velocity.z = move_toward(velocity.z, 0.0, WALK_SPEED)
	else:
		var target := waypoints[waypoint_index]
		var offset := target - global_position
		offset.y = 0.0
		if offset.length() <= ARRIVAL_DISTANCE:
			waypoint_index = (waypoint_index + 1) % waypoints.size()
			target = waypoints[waypoint_index]
			offset = target - global_position
			offset.y = 0.0
		if offset.length_squared() > 0.001:
			var direction := offset.normalized()
			velocity.x = direction.x * WALK_SPEED
			velocity.z = direction.z * WALK_SPEED
			look_at(global_position + direction, Vector3.UP)
		else:
			velocity.x = 0.0
			velocity.z = 0.0
	var gravity := float(ProjectSettings.get_setting("physics/3d/default_gravity", 9.8))
	if not is_on_floor():
		velocity.y -= gravity * delta
	else:
		velocity.y = 0.0
	move_and_slide()

func get_interaction_label() -> String:
	return "Parla con Luca"

func interact(_actor: Node) -> String:
	var lines: Array[String] = [
		"Ciao! Sto facendo un giro nel quartiere.",
		"Qui la giornata scorre tranquilla. Tu che programmi hai?",
		"Ci vediamo in giro!"
	]
	var actions: Array[String] = ["greet", "small_talk", "compliment"]
	var action_id: String = actions[_dialogue_index % actions.size()]
	var result := lines[_dialogue_index % lines.size()]
	_dialogue_index += 1
	if _simulation_client != null:
		call_deferred("dispatch_social_interaction", action_id)
	return result

func get_waypoint_index() -> int:
	return waypoint_index

func set_waypoint_index(value: int) -> void:
	if waypoints.is_empty():
		waypoint_index = 0
	else:
		waypoint_index = posmod(value, waypoints.size())
