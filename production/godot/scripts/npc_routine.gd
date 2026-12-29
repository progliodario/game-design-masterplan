extends CharacterBody3D

const PLAYER_PERSON_ID: String = "player-protagonist"
var person_id: String = "resident-luca"
var display_name: String = "Luca"
const WALK_SPEED: float = 1.65
const ARRIVAL_DISTANCE: float = 0.42
var _simulation_client: Node
var _route_anchors: Dictionary = {}
var _route_nodes: Dictionary = {}
var _route_edges: Dictionary = {}
var _kernel_schedule: Array = []
var _kernel_world_loaded: bool = false
var _kernel_location_id: String = ""
var _active_journey: Dictionary = {}
var _journey_path: Array[String] = []
var _journey_signature: String = ""
var _nameplate: Label3D
var _activity_label: Label3D
var _social_command_sequence: int = 0
var _npc_animation_player: AnimationPlayer

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_PAUSABLE
	_build_body()

func configure_route_anchors(anchors: Dictionary, visual_offset: Vector3 = Vector3.ZERO) -> void:
	_route_anchors.clear()
	for key in anchors:
		var anchor: Vector3 = anchors[key]
		_route_anchors[str(key)] = anchor + visual_offset

func set_simulation_client(client: Node) -> void:
	if _simulation_client != client:
		_kernel_world_loaded = false
		_route_nodes.clear()
		_route_edges.clear()
		_kernel_schedule.clear()
		_journey_path.clear()
		_journey_signature = ""
	_simulation_client = client

func _refresh_kernel_world_model() -> bool:
	var snapshot_response: Dictionary = await _simulation_client.call("request", "read_snapshot")
	if not bool(snapshot_response.get("ok", false)):
		return false
	var snapshot: Dictionary = snapshot_response.get("result", {})
	var nodes: Variant = snapshot.get("route_nodes", {})
	var edges: Variant = snapshot.get("route_edges", {})
	var people: Variant = snapshot.get("people", {})
	if typeof(nodes) != TYPE_DICTIONARY or typeof(edges) != TYPE_DICTIONARY or typeof(people) != TYPE_DICTIONARY:
		return false
	var person: Variant = people.get(person_id, {})
	if typeof(person) != TYPE_DICTIONARY:
		return false
	_route_nodes = nodes.duplicate(true)
	_route_edges = edges.duplicate(true)
	var schedule: Variant = person.get("schedule", [])
	_kernel_schedule = schedule.duplicate(true) if typeof(schedule) == TYPE_ARRAY else []
	_kernel_world_loaded = not _route_nodes.is_empty()
	return _kernel_world_loaded

func apply_kernel_person_state(person_data: Dictionary) -> void:
	_kernel_location_id = str(person_data.get("location_id", ""))
	var journey: Variant = person_data.get("active_journey")
	if typeof(journey) == TYPE_DICTIONARY and not journey.is_empty():
		_active_journey = journey.duplicate(true)
		var origin: String = str(_active_journey.get("origin_id", ""))
		var destination: String = str(_active_journey.get("destination_id", ""))
		var mode: String = str(_active_journey.get("mode", "walk"))
		var signature: String = "%s>%s:%s:%s" % [origin, destination, mode, str(_active_journey.get("total_minutes", 0))]
		if signature != _journey_signature:
			_journey_signature = signature
			_journey_path = _find_kernel_route(origin, destination, mode)
		if _journey_path.is_empty() and _activity_label != null:
			_activity_label.text = "Percorso non disponibile"
	else:
		_active_journey.clear()
		_journey_path.clear()
		_journey_signature = ""
		if _route_anchors.has(_kernel_location_id):
			global_position = _route_anchors[_kernel_location_id]

func get_kernel_location_id() -> String:
	return _kernel_location_id

func get_kernel_route_path(origin_id: String, destination_id: String, mode: String = "walk") -> Array[String]:
	return _find_kernel_route(origin_id, destination_id, mode)

func get_kernel_route_position(path: Array[String], progress: float) -> Vector3:
	return _position_along_route(path, progress)

func get_next_schedule_summary(clock_text: String) -> String:
	return _next_schedule_summary(clock_text)

func _next_schedule_summary(clock_text: String) -> String:
	if _kernel_schedule.is_empty() or clock_text.length() < 16:
		return "Nessun impegno pianificato"
	var clock_value: String = clock_text.substr(11, 5)
	if clock_value.length() != 5 or clock_value.substr(2, 1) != ":":
		return "Piano non disponibile"
	var current_minutes: int = int(clock_value.substr(0, 2)) * 60 + int(clock_value.substr(3, 2))
	var best_delta: int = 1441
	var best_entry: Dictionary = {}
	for entry in _kernel_schedule:
		if typeof(entry) != TYPE_DICTIONARY:
			continue
		var time_value: String = str(entry.get("time", entry.get("arrival_time", "")))
		if time_value.length() != 5 or time_value.substr(2, 1) != ":":
			continue
		var target_minutes: int = int(time_value.substr(0, 2)) * 60 + int(time_value.substr(3, 2))
		var delta_minutes: int = posmod(target_minutes - current_minutes, 1440)
		if delta_minutes < best_delta:
			best_delta = delta_minutes
			best_entry = entry
	if best_entry.is_empty():
		return "Nessun impegno pianificato"
	var activity: String = str(best_entry.get("activity", best_entry.get("activity_id", "impegno"))).replace("_", " ")
	var scheduled_time: String = str(best_entry.get("time", best_entry.get("arrival_time", "")))
	return "Prossimo: %s · %s" % [activity, scheduled_time]

func _find_kernel_route(origin_id: String, destination_id: String, mode: String) -> Array[String]:
	var result: Array[String] = []
	if not _route_nodes.has(origin_id) or not _route_nodes.has(destination_id):
		return result
	if origin_id == destination_id:
		result.append(origin_id)
		return result
	var costs: Dictionary = {origin_id: 0}
	var previous: Dictionary = {}
	var visited: Dictionary = {}
	while true:
		var current_id: String = ""
		var current_cost: int = 2147483647
		var node_ids: Array = _route_nodes.keys()
		node_ids.sort()
		for candidate in node_ids:
			var candidate_id: String = str(candidate)
			if not visited.has(candidate_id) and costs.has(candidate_id) and int(costs[candidate_id]) < current_cost:
				current_id = candidate_id
				current_cost = int(costs[candidate_id])
		if current_id.is_empty():
			break
		if current_id == destination_id:
			break
		visited[current_id] = true
		var edge_ids: Array = _route_edges.keys()
		edge_ids.sort()
		for edge_key in edge_ids:
			var edge: Dictionary = _route_edges[edge_key]
			if bool(edge.get("closed", false)) or not edge.get("modes", []).has(mode):
				continue
			var start_id: String = str(edge.get("start_id", ""))
			var end_id: String = str(edge.get("end_id", ""))
			var neighbour: String = ""
			if start_id == current_id:
				neighbour = end_id
			elif bool(edge.get("bidirectional", false)) and end_id == current_id:
				neighbour = start_id
			if neighbour.is_empty() or visited.has(neighbour):
				continue
			var next_cost: int = current_cost + maxi(1, int(edge.get("minutes", 1)))
			if next_cost < int(costs.get(neighbour, 2147483647)):
				costs[neighbour] = next_cost
				previous[neighbour] = current_id
	if not costs.has(destination_id):
		return result
	var cursor: String = destination_id
	while cursor != origin_id:
		result.push_front(cursor)
		cursor = str(previous.get(cursor, ""))
		if cursor.is_empty():
			return []
	result.push_front(origin_id)
	return result

func _position_along_route(path: Array[String], progress: float) -> Vector3:
	var points: Array[Vector3] = []
	for node_id in path:
		if not _route_anchors.has(node_id):
			return global_position
		points.append(_route_anchors[node_id])
	if points.is_empty():
		return global_position
	if points.size() == 1:
		return points[0]
	var total_distance: float = 0.0
	for index in range(points.size() - 1):
		total_distance += points[index].distance_to(points[index + 1])
	if total_distance <= 0.001:
		return points[0]
	var remaining_distance: float = total_distance * clampf(progress, 0.0, 1.0)
	for index in range(points.size() - 1):
		var segment_distance: float = points[index].distance_to(points[index + 1])
		if remaining_distance <= segment_distance:
			return points[index].lerp(points[index + 1], remaining_distance / maxf(segment_distance, 0.001))
		remaining_distance -= segment_distance
	return points[points.size() - 1]


func refresh_kernel_status() -> bool:
	if _simulation_client == null or not bool(_simulation_client.call("is_connected_to_sidecar")):
		return false
	var person_response: Dictionary = await _simulation_client.call(
		"request", "read_person", {"person_id": person_id}
	)
	if not bool(person_response.get("ok", false)):
		return false
	var person_data: Dictionary = person_response.get("result", {})
	var activity_response: Dictionary = await _simulation_client.call(
		"request", "read_activity_plan", {"person_id": person_id}
	)
	if not bool(activity_response.get("ok", false)):
		return false
	var nearby_response: Dictionary = await _simulation_client.call(
		"request", "read_nearby",
		{
			"actor_id": person_id,
			"location_id": str(person_data.get("location_id", "node-residence-a")),
			"limit": 8
		}
	)
	if not bool(nearby_response.get("ok", false)):
		return false
	var clock_response: Dictionary = await _simulation_client.call("request", "read_clock")
	var clock_text: String = str(clock_response.get("result", "")) if clock_response.get("ok", false) else ""
	if clock_response.get("ok", false):
		var scene_for_clock: Node = _get_gameplay_scene()
		if scene_for_clock != null:
			var clock_hud: Node = scene_for_clock.get_node_or_null("GameHUD")
			if clock_hud != null:
				clock_hud.call("set_world_clock", clock_text)
			if scene_for_clock.has_method("set_world_time"):
				scene_for_clock.call("set_world_time", clock_text)
	if not _kernel_world_loaded:
		await _refresh_kernel_world_model()
	apply_kernel_person_state(person_data)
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
	var needs_message: String = "Bisogni di %s: " % display_name + (" · ".join(needs_parts) if not needs_parts.is_empty() else "dati non disponibili")
	var nearby_entities: Array = nearby_response.get("result", {}).get("entities", [])
	var schedule_summary: String = _next_schedule_summary(clock_text)
	var message: String = "%s · attività: %s · %s · vicini: %d" % [
		str(person_data.get("name", display_name)),
		activity_text,
		schedule_summary,
		nearby_entities.size()
	]
	var scene: Node = _get_gameplay_scene()
	var hud: Node = scene.get_node_or_null("GameHUD") if scene != null else null
	if hud != null:
		hud.call("set_npc_status", message)
		hud.call("set_needs_status", needs_message)
	if _activity_label != null:
		if not _active_journey.is_empty():
			_activity_label.text = "In viaggio verso " + str(_active_journey.get("destination_id", "destinazione"))
		elif activity_text != "libero":
			_activity_label.text = activity_text
		else:
			_activity_label.text = schedule_summary
	return true


func refresh_kernel_person_state() -> bool:
	if _simulation_client == null or not bool(_simulation_client.call("is_connected_to_sidecar")):
		return false
	var response: Dictionary = await _simulation_client.call("request", "read_person", {"person_id": person_id})
	if not bool(response.get("ok", false)):
		return false
	if not _kernel_world_loaded:
		var world_model_loaded: bool = await _refresh_kernel_world_model()
		if not world_model_loaded:
			return false
	var person_data: Dictionary = response.get("result", {})
	apply_kernel_person_state(person_data)
	var activity_value: Variant = person_data.get("current_activity")
	var activity_text := "libero"
	if typeof(activity_value) == TYPE_DICTIONARY:
		activity_text = str(activity_value.get("activity_id", activity_value.get("kind", "attività")))
	elif activity_value != null:
		activity_text = str(activity_value)
	if _activity_label != null:
		if not _active_journey.is_empty():
			_activity_label.text = "In viaggio verso " + str(_active_journey.get("destination_id", "destinazione"))
		else:
			_activity_label.text = activity_text
	return true


func set_offline_status() -> void:
	_active_journey.clear()
	_journey_path.clear()
	_journey_signature = ""
	if _activity_label != null:
		_activity_label.text = "Simulazione offline"
	var scene: Node = _get_gameplay_scene()
	var hud: Node = scene.get_node_or_null("GameHUD") if scene != null else null
	if hud != null:
		hud.call("set_needs_status", "Bisogni di %s: kernel offline" % display_name)


func _read_social_history_summary() -> String:
	if _simulation_client == null or not bool(_simulation_client.call("is_connected_to_sidecar")):
		return "Registro non disponibile: la conversazione resta comunque utilizzabile."
	var response: Dictionary = await _simulation_client.call(
		"request", "read_memories", {"person_id": person_id, "limit": 128}
	)
	if not bool(response.get("ok", false)):
		return "Registro non disponibile: la conversazione resta comunque utilizzabile."
	var result_value: Variant = response.get("result", {})
	var result: Dictionary = result_value if typeof(result_value) == TYPE_DICTIONARY else {}
	var records_value: Variant = result.get("records", [])
	var records: Array = records_value if typeof(records_value) == TYPE_ARRAY else []
	var interactions: PackedStringArray = PackedStringArray()
	var action_labels := {
		"greet": "Saluto", "small_talk": "Conversazione", "compliment": "Complimento",
		"offer_help": "Aiuto offerto", "argue": "Discussione", "apologize": "Scuse",
		"ask_favor": "Richiesta di favore", "invite": "Invito", "decline": "Rifiuto"
	}
	for record_index in range(records.size() - 1, -1, -1):
		var record_value: Variant = records[record_index]
		if typeof(record_value) != TYPE_DICTIONARY:
			continue
		var record: Dictionary = record_value
		if str(record.get("kind", "")) != "social.interaction_resolved":
			continue
		if str(record.get("provenance", "")) != "participant_event":
			continue
		var participants_value: Variant = record.get("participants", [])
		var participants: Array = participants_value if typeof(participants_value) == TYPE_ARRAY else []
		if not participants.has(PLAYER_PERSON_ID) or not participants.has(person_id):
			continue
		var payload_value: Variant = record.get("payload", {})
		var payload: Dictionary = payload_value if typeof(payload_value) == TYPE_DICTIONARY else {}
		if str(payload.get("channel", "")) != "in_person":
			continue
		var action_id: String = str(payload.get("action_id", ""))
		var action_label: String = str(action_labels.get(action_id, "Interazione"))
		var event_time: String = str(record.get("timestamp", ""))
		if event_time.length() >= 16:
			event_time = event_time.substr(11, 5)
		else:
			event_time = "orario n/d"
		var outcome: String = "esito positivo" if bool(payload.get("accepted", false)) else "esito negativo"
		interactions.append("%s · %s · %s" % [action_label, event_time, outcome])
		if interactions.size() >= 2:
			break
	if interactions.is_empty():
		return "Nessuna interazione in presenza con te risulta registrata."
	return "Ultimi eventi con te: " + " · ".join(interactions) + ". Registro di partecipazione, non prova di pensieri o comprensione."


func open_social_dialogue(actor: Node) -> bool:
	if _simulation_client == null or not bool(_simulation_client.call("is_connected_to_sidecar")):
		_show_social_feedback("%s non è raggiungibile: simulazione non connessa." % display_name)
		return false
	if not actor is Node3D:
		_show_social_feedback("Interazione non valida.")
		return false
	var scene_for_presence: Node = _get_gameplay_scene()
	if scene_for_presence == null or not scene_for_presence.has_method("sync_player_presence"):
		_show_social_feedback("Presenza del protagonista non disponibile.")
		return false
	var presence_synced: bool = await scene_for_presence.call("sync_player_presence", (actor as Node3D).global_position)
	if not presence_synced:
		_show_social_feedback("Avvicinati a un luogo riconosciuto del quartiere.")
		return false
	var context_response: Dictionary = await _simulation_client.call(
		"request", "read_social_context",
		{"actor_id": PLAYER_PERSON_ID, "target_id": person_id, "channel": "in_person"}
	)
	if not bool(context_response.get("ok", false)):
		_show_social_feedback("Contesto sociale non disponibile: " + str(context_response.get("error", {}).get("message", "errore kernel")))
		return false
	var context: Dictionary = context_response.get("result", {})
	var scene: Node = _get_gameplay_scene()
	var hud: Node = scene.get_node_or_null("GameHUD") if scene != null else null
	if hud == null or not hud.has_method("open_social_dialogue"):
		_show_social_feedback("Pannello conversazione non disponibile.")
		return false
	var history_summary: String = await _read_social_history_summary()
	if scene.has_method("set_active_social_npc"):
		scene.call("set_active_social_npc", self)
	hud.call("open_social_dialogue", context, history_summary)
	return true


func dispatch_social_interaction(action_id: String, actor: Node) -> bool:
	if _simulation_client == null or not bool(_simulation_client.call("is_connected_to_sidecar")):
		_show_social_feedback("Simulazione non connessa.")
		return false
	if not actor is Node3D:
		_show_social_feedback("Interazione non valida.")
		return false
	var scene_for_presence: Node = _get_gameplay_scene()
	if scene_for_presence == null or not scene_for_presence.has_method("sync_player_presence"):
		_show_social_feedback("Presenza del protagonista non disponibile.")
		return false
	var presence_synced: bool = await scene_for_presence.call("sync_player_presence", (actor as Node3D).global_position)
	if not presence_synced:
		_show_social_feedback("Avvicinati a un luogo riconosciuto del quartiere.")
		return false

	var hud: Node = scene_for_presence.get_node_or_null("GameHUD")
	var previous_context: Dictionary = hud.call("get_social_dialogue_context") if hud != null else {}
	if hud != null and hud.has_method("set_social_dialogue_pending"):
		hud.call("set_social_dialogue_pending", action_id)

	var context_response: Dictionary = await _simulation_client.call(
		"request", "read_social_context",
		{"actor_id": PLAYER_PERSON_ID, "target_id": person_id, "channel": "in_person"}
	)
	if not bool(context_response.get("ok", false)):
		if hud != null:
			hud.call("update_social_dialogue", previous_context, "Non è stato possibile aggiornare le condizioni della conversazione.", previous_context)
		return false
	var current_context: Dictionary = context_response.get("result", {})
	var selected_option: Dictionary = {}
	for option_value in current_context.get("options", []):
		var option: Dictionary = option_value
		if str(option.get("action_id", "")) == action_id:
			selected_option = option
			break
	if selected_option.is_empty() or not bool(selected_option.get("available", false)):
		var unavailable_message := "Questa scelta ora non è disponibile."
		if str(selected_option.get("reason", "")) == "trust_required":
			unavailable_message = "%s non è ancora abbastanza in confidenza per questa richiesta." % display_name
		if hud != null:
			hud.call("update_social_dialogue", current_context, unavailable_message, previous_context)
		return false

	_social_command_sequence += 1
	var command_id: String = "godot-player-%s-social-%d-%d" % [person_id, Time.get_ticks_usec(), _social_command_sequence]
	var command: Dictionary = {
		"command_id": command_id,
		"actor_id": PLAYER_PERSON_ID,
		"action": "social_interaction",
		"target_id": person_id,
		"arguments": {"action_id": action_id, "channel": "in_person"}
	}
	var response: Dictionary = await _simulation_client.call("request", "dispatch_command", command)
	if not bool(response.get("ok", false)):
		var bridge_message: String = "La richiesta non è riuscita: " + str(response.get("error", {}).get("message", "errore bridge"))
		if hud != null:
			hud.call("update_social_dialogue", current_context, bridge_message, previous_context)
		else:
			_show_social_feedback(bridge_message)
		return false

	var receipt: Dictionary = response.get("result", {})
	var completed: bool = str(receipt.get("status", "")) == "completed"
	var accepted: bool = completed and bool(receipt.get("success", false))
	var outcome: Dictionary = receipt.get("result", {})
	var feedback: String
	if accepted:
		feedback = "%s ha accolto la tua iniziativa." % display_name
	elif completed and str(outcome.get("reason", "")) == "trust_required":
		feedback = "%s non se la sente: fiducia attuale %d/100, necessaria %d/100." % [
			display_name,
			int(outcome.get("target_trust_before", selected_option.get("current_target_trust", 0))),
			int(outcome.get("required_trust", selected_option.get("required_trust", 0)))
		]
	elif completed:
		feedback = "%s non ha accettato questa interazione." % display_name
	else:
		feedback = "La simulazione non ha completato la richiesta."

	await refresh_kernel_status()
	var after_context_response: Dictionary = await _simulation_client.call(
		"request", "read_social_context",
		{"actor_id": PLAYER_PERSON_ID, "target_id": person_id, "channel": "in_person"}
	)
	if bool(after_context_response.get("ok", false)):
		var after_context: Dictionary = after_context_response.get("result", {})
		if hud != null:
			var history_summary: String = await _read_social_history_summary()
			hud.call("set_social_memory_summary", history_summary)
			hud.call("update_social_dialogue", after_context, feedback, previous_context)
	else:
		if hud != null:
			hud.call("update_social_dialogue", current_context, feedback + " I rapporti aggiornati non sono al momento leggibili.", previous_context)
		else:
			_show_social_feedback(feedback)
	return accepted

func _get_gameplay_scene() -> Node:
	var ancestor: Node = self
	while ancestor != null:
		if ancestor.has_method("sync_player_presence"):
			return ancestor
		ancestor = ancestor.get_parent()
	return get_tree().current_scene

func _show_social_feedback(message: String) -> void:
	var scene: Node = get_tree().current_scene
	var hud: Node = scene.get_node_or_null("GameHUD") if scene != null else null
	if hud != null:
		hud.call("show_message", message)


func _npc_material(color: Color, roughness: float = 0.82) -> StandardMaterial3D:
	var material := StandardMaterial3D.new()
	material.albedo_color = color
	material.roughness = roughness
	return material

func _add_npc_capsule(parent: Node3D, part_name: String, at: Vector3, dimensions: Vector3, material: Material) -> MeshInstance3D:
	var instance := MeshInstance3D.new()
	instance.name = part_name
	var mesh := CapsuleMesh.new()
	mesh.radius = dimensions.x * 0.5
	mesh.height = dimensions.y
	instance.mesh = mesh
	instance.position = at
	instance.material_override = material
	parent.add_child(instance)
	return instance

func _add_npc_sphere(parent: Node3D, part_name: String, at: Vector3, dimensions: Vector3, material: Material) -> MeshInstance3D:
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
	return instance

func _make_npc_limb(parent: Node3D, pivot_name: String, at: Vector3, length: float, radius: float, upper_material: Material, lower_material: Material) -> Node3D:
	var pivot := Node3D.new()
	pivot.name = pivot_name
	pivot.position = at
	parent.add_child(pivot)
	_add_npc_capsule(pivot, "Upper", Vector3(0.0, -length * 0.25, 0.0), Vector3(radius * 2.0, length * 0.56, radius * 2.0), upper_material)
	_add_npc_capsule(pivot, "Lower", Vector3(0.0, -length * 0.68, 0.0), Vector3(radius * 1.56, length * 0.48, radius * 1.56), lower_material)
	return pivot

func _make_npc_animation(duration: float, limbs: Array) -> Animation:
	var animation := Animation.new()
	animation.length = duration
	animation.loop_mode = Animation.LOOP_LINEAR
	for limb_data in limbs:
		var limb: Node3D = limb_data[0]
		var amplitude: float = float(limb_data[1])
		var track := animation.add_track(Animation.TYPE_VALUE)
		animation.track_set_path(track, NodePath(str(limb.name) + ":rotation"))
		animation.track_insert_key(track, 0.0, Vector3(amplitude, 0.0, 0.0))
		animation.track_insert_key(track, duration * 0.5, Vector3(-amplitude, 0.0, 0.0))
		animation.track_insert_key(track, duration, Vector3(amplitude, 0.0, 0.0))
	return animation

func _build_humanoid() -> void:
	var model := Node3D.new()
	model.name = "Humanoid"
	add_child(model)
	var skin := _npc_material(Color(0.72, 0.49, 0.36))
	var shirt_color: Color = Color(0.19, 0.39, 0.31)
	if person_id == "resident-ada":
		shirt_color = Color(0.39, 0.25, 0.48)
	elif person_id == "resident-marta":
		shirt_color = Color(0.22, 0.36, 0.53)
	var shirt := _npc_material(shirt_color)
	var trousers := _npc_material(Color(0.16, 0.20, 0.27))
	var shoes := _npc_material(Color(0.055, 0.065, 0.075), 0.92)
	var hair := _npc_material(Color(0.10, 0.065, 0.045), 0.94)
	var accent := _npc_material(Color(0.82, 0.61, 0.29), 0.7)
	_add_npc_capsule(model, "Torso", Vector3(0.0, 1.12, 0.0), Vector3(0.50, 0.66, 0.31), shirt)
	_add_npc_sphere(model, "Head", Vector3(0.0, 1.68, 0.0), Vector3(0.43, 0.49, 0.43), skin)
	_add_npc_sphere(model, "Hair", Vector3(0.0, 1.84, -0.025), Vector3(0.44, 0.25, 0.44), hair)
	_add_npc_capsule(model, "Neck", Vector3(0.0, 1.43, 0.0), Vector3(0.15, 0.18, 0.15), skin)
	var left_arm := _make_npc_limb(model, "LeftArmPivot", Vector3(-0.33, 1.37, 0.0), 0.59, 0.105, shirt, skin)
	var right_arm := _make_npc_limb(model, "RightArmPivot", Vector3(0.33, 1.37, 0.0), 0.59, 0.105, shirt, skin)
	var left_leg := _make_npc_limb(model, "LeftLegPivot", Vector3(-0.14, 0.83, 0.0), 0.76, 0.13, trousers, shoes)
	var right_leg := _make_npc_limb(model, "RightLegPivot", Vector3(0.14, 0.83, 0.0), 0.76, 0.13, trousers, shoes)
	var chest_badge := MeshInstance3D.new()
	chest_badge.name = "WorkBadge"
	var badge_mesh := BoxMesh.new()
	badge_mesh.size = Vector3(0.10, 0.10, 0.025)
	chest_badge.mesh = badge_mesh
	chest_badge.position = Vector3(0.14, 1.24, 0.16)
	chest_badge.material_override = accent
	model.add_child(chest_badge)
	_npc_animation_player = AnimationPlayer.new()
	_npc_animation_player.name = "CharacterAnimationPlayer"
	model.add_child(_npc_animation_player)
	var library := AnimationLibrary.new()
	library.add_animation("idle", _make_npc_animation(2.5, [
		[left_arm, 0.025], [right_arm, -0.025], [left_leg, 0.01], [right_leg, -0.01]
	]))
	library.add_animation("walk", _make_npc_animation(0.86, [
		[left_arm, 0.44], [right_arm, -0.44], [left_leg, -0.54], [right_leg, 0.54]
	]))
	library.add_animation("run", _make_npc_animation(0.56, [
		[left_arm, 0.76], [right_arm, -0.76], [left_leg, -0.88], [right_leg, 0.88]
	]))
	_npc_animation_player.add_animation_library("", library)
	_npc_animation_player.play("idle")

func _update_npc_animation() -> void:
	if _npc_animation_player == null:
		return
	var horizontal_speed: float = Vector2(velocity.x, velocity.z).length()
	var desired: String = "run" if horizontal_speed > WALK_SPEED * 1.45 else ("walk" if horizontal_speed > 0.12 else "idle")
	if _npc_animation_player.current_animation != desired:
		_npc_animation_player.play(desired, 0.14)

func _build_body() -> void:
	var shape_node := CollisionShape3D.new()
	var shape := CapsuleShape3D.new()
	shape.radius = 0.34
	shape.height = 1.72
	shape_node.shape = shape
	shape_node.position.y = 0.86
	add_child(shape_node)
	_build_humanoid()

	_nameplate = Label3D.new()
	_nameplate.name = "Nameplate"
	_nameplate.text = display_name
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
	if not _active_journey.is_empty() and not _journey_path.is_empty():
		var total_minutes: float = maxf(1.0, float(_active_journey.get("total_minutes", 1)))
		var remaining_minutes: float = clampf(float(_active_journey.get("remaining_minutes", total_minutes)), 0.0, total_minutes)
		var progress: float = (total_minutes - remaining_minutes) / total_minutes
		var target: Vector3 = _position_along_route(_journey_path, progress)
		var offset: Vector3 = target - global_position
		offset.y = 0.0
		if offset.length() > ARRIVAL_DISTANCE:
			var direction: Vector3 = offset.normalized()
			velocity.x = direction.x * WALK_SPEED
			velocity.z = direction.z * WALK_SPEED
			look_at(global_position + direction, Vector3.UP)
		else:
			velocity.x = 0.0
			velocity.z = 0.0
	else:
		velocity.x = move_toward(velocity.x, 0.0, WALK_SPEED)
		velocity.z = move_toward(velocity.z, 0.0, WALK_SPEED)
	var gravity := float(ProjectSettings.get_setting("physics/3d/default_gravity", 9.8))
	if not is_on_floor():
		velocity.y -= gravity * delta
	else:
		velocity.y = 0.0
	move_and_slide()
	_update_npc_animation()

func get_interaction_label() -> String:
	return "Parla con %s" % display_name

func interact(actor: Node) -> String:
	if _simulation_client == null or not bool(_simulation_client.call("is_connected_to_sidecar")):
		return "%s è qui, ma la simulazione sociale non è connessa." % display_name
	call_deferred("open_social_dialogue", actor)
	return "Hai iniziato a parlare con %s. Scegli come rispondere." % display_name

