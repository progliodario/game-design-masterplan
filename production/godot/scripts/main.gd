extends Node3D
const PLAYER_SCRIPT = preload("res://scripts/player_controller.gd")
const NPC_SCRIPT = preload("res://scripts/npc_routine.gd")
const DOOR_SCRIPT = preload("res://scripts/door.gd")
const HUD_SCRIPT = preload("res://scripts/game_hud.gd")
const INTERACTABLE_SCRIPT = preload("res://scripts/world_interactable.gd")
const SIMULATION_BRIDGE_CLIENT_SCRIPT = preload("res://scripts/simulation_bridge_client.gd")
const SAVE_PATH_PREFIX: String = "user://life_sim_save_"
const SAVE_SCHEMA_VERSION: int = 1
const KERNEL_SAVE_SLOT: String = "main"
const PLAYER_PERSON_ID: String = "player-protagonist"
const MAX_PRESENCE_ANCHOR_DISTANCE: float = 26.0
var player: CharacterBody3D
var npc: CharacterBody3D
var _npc_population: Array[Node] = []
var _npc_roster_discovered: bool = false
var _active_social_npc: Node
var door: StaticBody3D
var hud: Node
var simulation_client: Node
var _closing: bool = false
var _world_environment: WorldEnvironment
var _sun_light: DirectionalLight3D
var _street_lights: Array[OmniLight3D] = []
var player_needs: Dictionary = {"hunger": 76.0, "energy": 82.0, "hygiene": 68.0, "fun": 62.0, "social": 54.0}
var player_money: int = 50
var work_shift_active: bool = false
var work_shift_minutes: int = 0
var completed_shifts: int = 0
var _offline_needs_accumulator: float = 0.0
var _player_route_anchors: Dictionary = {}
var _presence_command_sequence: int = 0
var _player_need_command_sequence: int = 0
var _shop_command_sequence: int = 0
var _pending_storage_transfer: Dictionary = {}
var _storage_transfer_in_flight: bool = false
var _shop_catalog: Dictionary = {}
var _world_time_action_in_progress: bool = false
var _world_clock_tick_in_progress: bool = false
var _last_kernel_clock_text: String = ""
var _last_activity_plan_bucket: String = ""
var _last_activity_plan: Dictionary = {}
var _last_player_person_model: Dictionary = {}
var _activity_plan_request_in_flight: bool = false
var _last_completed_player_activity_id: String = ""
var _last_player_activity_result: String = ""

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	_register_input_actions()
	_build_lighting()
	_build_district()
	_build_house()
	_create_door()
	_create_npc()
	_create_player()
	_create_hud()
	if OS.has_feature("android"):
		call_deferred("_start_android_simulation_host")
	if OS.has_feature("windows") and not OS.has_feature("editor") and (not OS.has_feature("headless") or OS.get_environment("LIFE_SIM_SIDECAR_AUTOSTART") == "1"):
		get_tree().auto_accept_quit = false
		call_deferred("_start_simulation_sidecar")
	if not OS.has_feature("android") and not OS.has_feature("ios"):
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED

func _process(delta: float) -> void:
	if get_tree().paused:
		return
	if simulation_client != null and bool(simulation_client.call("is_connected_to_sidecar")):
		return
	_offline_needs_accumulator += delta
	while _offline_needs_accumulator >= 2.0:
		_offline_needs_accumulator -= 2.0
		_advance_player_needs(1.0)
		var local_clock: String = Time.get_datetime_string_from_system(false, false)
		if hud != null:
			hud.call("set_world_clock", local_clock)
		set_world_time(local_clock)


func _start_android_simulation_host() -> void:
	simulation_client = SIMULATION_BRIDGE_CLIENT_SCRIPT.new() as Node
	simulation_client.name = "SimulationBridgeClient"
	add_child(simulation_client)
	var connection: Dictionary = await simulation_client.call("start_android_runtime")
	if not bool(connection.get("ok", false)):
		var failure_message: String = str(connection.get("error", {}).get("message", "plugin Android non disponibile"))
		hud.call("set_npc_status", "Kernel offline · " + failure_message)
		hud.call("set_needs_status", "Bisogni: simulazione non collegata")
		for resident in _npc_population:
			if is_instance_valid(resident):
				resident.call("set_offline_status")
		_show_message("Modalità offline: " + failure_message)
		return
	_set_npc_population_simulation_client()
	if player != null:
		await sync_player_presence(player.global_position)
	await refresh_player_status_from_kernel()
	await _refresh_kernel_clock_display()
	await npc.call("refresh_kernel_status")
	await _refresh_npc_population_state()
	_show_message("Kernel CPython Android collegato.")
	call_deferred("_simulation_clock_loop")
	print("ANDROID IN-PROCESS SIMULATIONBRIDGE CONNECTED")




func _start_simulation_sidecar() -> void:
	simulation_client = SIMULATION_BRIDGE_CLIENT_SCRIPT.new() as Node
	simulation_client.name = "SimulationBridgeClient"
	add_child(simulation_client)
	var connection: Dictionary = await simulation_client.call("start_packaged_sidecar")
	if not bool(connection.get("ok", false)):
		var failure_message: String = str(connection.get("error", {}).get("message", "bridge non disponibile"))
		_show_message("Simulazione offline: " + failure_message)
		if hud != null:
			hud.call("set_npc_status", "Kernel offline · " + failure_message)
		for resident in _npc_population:
			if is_instance_valid(resident):
				resident.call("set_offline_status")
		push_error("PACKAGED SIMULATION SIDECAR START FAILED: " + failure_message)
		if OS.get_environment("LIFE_SIM_SIDECAR_AUTOSTART") == "1":
			get_tree().quit(1)
		return
	_set_npc_population_simulation_client()
	if player != null:
		await sync_player_presence(player.global_position)
	await refresh_player_status_from_kernel()
	await _refresh_kernel_clock_display()
	await _refresh_player_activity_plan(true)
	_show_message("Simulazione collegata.")
	if npc != null:
		await npc.call("refresh_kernel_status")
	await _refresh_npc_population_state()
	if OS.get_environment("LIFE_SIM_SIDECAR_AUTOSTART") != "1":
		call_deferred("_simulation_clock_loop")
	print("PACKAGED SIMULATION SIDECAR CONNECTED: pid=%d" % int(connection.get("result", {}).get("pid", -1)))
	if OS.get_environment("LIFE_SIM_SIDECAR_AUTOSTART") == "1":
		var shutdown: Dictionary = await simulation_client.call("stop_packaged_sidecar")
		if not bool(shutdown.get("ok", false)):
			push_error("PACKAGED SIMULATION SIDECAR SHUTDOWN FAILED: " + str(shutdown.get("error", {})))
			get_tree().quit(1)
			return
		print("PACKAGED SIMULATION SIDECAR STOPPED")
		var restarted: Dictionary = await simulation_client.call("start_packaged_sidecar")
		if not bool(restarted.get("ok", false)):
			push_error("PACKAGED SIMULATION SIDECAR RESTART FAILED: " + str(restarted.get("error", {})))
			get_tree().quit(1)
			return
		print("PACKAGED SIMULATION SIDECAR RESTARTED")
		var health: Dictionary = await simulation_client.call("request", "read_clock")
		if not bool(health.get("ok", false)):
			push_error("PACKAGED SIMULATION SIDECAR RESTART HEALTH CHECK FAILED.")
			get_tree().quit(1)
			return
		var final_shutdown: Dictionary = await simulation_client.call("stop_packaged_sidecar")
		if not bool(final_shutdown.get("ok", false)):
			push_error("PACKAGED SIMULATION SIDECAR FINAL SHUTDOWN FAILED.")
			get_tree().quit(1)
			return
		print("PACKAGED SIMULATION SIDECAR STOPPED")
		get_tree().quit(0)


func _simulation_clock_loop() -> void:
	while not _closing and simulation_client != null and bool(simulation_client.call("is_connected_to_sidecar")):
		await get_tree().create_timer(2.0).timeout
		if _closing:
			break
		if get_tree().paused or _world_time_action_in_progress:
			continue
		_world_clock_tick_in_progress = true
		var tick: Dictionary = await simulation_client.call("request", "advance_world", {"minutes": 1})
		_world_clock_tick_in_progress = false
		if not bool(tick.get("ok", false)):
			_show_message("Connessione al kernel interrotta: tentativo di ripristino.")
			if hud != null:
				hud.call("set_npc_status", "Kernel disconnesso · ripristino automatico…")
			if not await _restart_simulation_sidecar():
				if hud != null:
					hud.call("set_npc_status", "Kernel offline · riavvio non riuscito")
				break
			continue
		if not await _refresh_kernel_clock_display():
			_show_message("Orologio del mondo non disponibile dal kernel.")
		await refresh_player_status_from_kernel()
		if player != null and is_instance_valid(player):
			await sync_player_presence(player.global_position)
		if npc != null and is_instance_valid(npc):
			await npc.call("refresh_kernel_status")
		await _refresh_npc_population_state()



func _refresh_kernel_clock_display() -> bool:
	if simulation_client == null or not is_instance_valid(simulation_client):
		return false
	var response: Dictionary = await simulation_client.call("request", "read_clock")
	if not bool(response.get("ok", false)):
		return false
	var clock_text: String = str(response.get("result", ""))
	_last_kernel_clock_text = clock_text
	if clock_text.length() < 16 or clock_text.substr(10, 1) != "T":
		return false
	if hud != null and is_instance_valid(hud):
		hud.call("set_world_clock", clock_text)
	set_world_time(clock_text)
	return true

func _advance_world_time_for_player_action(minutes: int) -> bool:
	if minutes <= 0 or simulation_client == null or not bool(simulation_client.call("is_connected_to_sidecar")):
		return false
	_world_time_action_in_progress = true
	while _world_clock_tick_in_progress and not _closing:
		await get_tree().process_frame
	var remaining: int = minutes
	if minutes > 60:
		_show_message("Attività in corso: 0 / %d minuti simulati." % minutes)
	while remaining > 0 and not _closing:
		var step_minutes: int = mini(60, remaining)
		var tick: Dictionary = await simulation_client.call("request", "advance_world", {"minutes": step_minutes})
		if not bool(tick.get("ok", false)):
			_world_time_action_in_progress = false
			_show_message("Il tempo non è avanzato: " + str(tick.get("error", {}).get("message", "kernel non disponibile")))
			return false
		remaining -= step_minutes
		if minutes > 60:
			_show_message("Attività in corso: %d / %d minuti simulati." % [minutes - remaining, minutes])
		await get_tree().process_frame
	if _closing:
		_world_time_action_in_progress = false
		return false
	var clock_ok: bool = await _refresh_kernel_clock_display()
	var status_ok: bool = await refresh_player_status_from_kernel()
	await _refresh_player_activity_plan(true)
	if player != null and is_instance_valid(player):
		await sync_player_presence(player.global_position)
	if npc != null and is_instance_valid(npc):
		await npc.call("refresh_kernel_status")
	await _refresh_npc_population_state()
	_world_time_action_in_progress = false
	return clock_ok and status_ok


func _restart_simulation_sidecar() -> bool:
	if simulation_client == null or _closing:
		return false
	for attempt in range(3):
		if OS.has_feature("android"):
			await simulation_client.call("stop_android_runtime")
		else:
			await simulation_client.call("stop_packaged_sidecar")
		var delay_seconds: float = float(1 << attempt)
		await get_tree().create_timer(delay_seconds).timeout
		if _closing:
			return false
		var restarted: Dictionary
		if OS.has_feature("android"):
			restarted = await simulation_client.call("start_android_runtime")
		else:
			restarted = await simulation_client.call("start_packaged_sidecar")
		if bool(restarted.get("ok", false)):
			_set_npc_population_simulation_client()
			await npc.call("refresh_kernel_status")
			await _refresh_npc_population_state()
			_show_message("Simulazione ripristinata.")
			if hud != null:
				hud.call("set_npc_status", "Kernel riconnesso · simulazione ripresa")
			print("PACKAGED SIMULATION SIDECAR RESTARTED")
			return true
	_show_message("Kernel non raggiungibile: riprovare più tardi.")
	return false


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_CLOSE_REQUEST and not _closing:
		_closing = true
		call_deferred("_close_game")


func _close_game() -> void:
	if simulation_client != null:
		if OS.has_feature("android"):
			await simulation_client.call("stop_android_runtime")
		else:
			await simulation_client.call("stop_packaged_sidecar")
	get_tree().quit()

func _register_input_actions() -> void:
	_bind_key("move_forward", KEY_W)
	_bind_key("move_forward", KEY_UP)
	_bind_key("move_back", KEY_S)
	_bind_key("move_back", KEY_DOWN)
	_bind_key("move_left", KEY_A)
	_bind_key("move_left", KEY_LEFT)
	_bind_key("move_right", KEY_D)
	_bind_key("move_right", KEY_RIGHT)
	_bind_key("sprint", KEY_SHIFT)
	_bind_key("jump", KEY_SPACE)
	_bind_key("camera_zoom_in", KEY_PAGEUP)
	_bind_key("camera_zoom_out", KEY_PAGEDOWN)
	_bind_key("interact", KEY_E)
	_bind_key("open_shop", KEY_B)
	_bind_key("open_inventory", KEY_I)
	_bind_key("open_pantry", KEY_P)

func _bind_key(action: StringName, keycode: int) -> void:
	if not InputMap.has_action(action):
		InputMap.add_action(action, 0.2)
	var key_event := InputEventKey.new()
	key_event.physical_keycode = keycode
	InputMap.action_add_event(action, key_event)

func _input(event: InputEvent) -> void:
	if not (event is InputEventKey) or not event.pressed or event.echo:
		return
	match event.physical_keycode:
		KEY_ESCAPE:
			if hud != null and bool(hud.call("is_social_dialogue_open")):
				hud.call("close_social_dialogue")
			elif get_tree().paused:
				_resume_game()
			else:
				_pause_game()
		KEY_F5:
			call_deferred("_save_selected_slot", "slot-1")
		KEY_F9:
			call_deferred("_load_selected_slot", "slot-1")
		KEY_B:
			call_deferred("_open_shop")
		KEY_I:
			if hud != null:
				hud.call("set_inventory_panel_visible", true)
		KEY_P:
			call_deferred("_open_pantry")

func _build_lighting() -> void:
	_world_environment = WorldEnvironment.new()
	_world_environment.name = "WorldEnvironment"
	var environment := Environment.new()
	environment.background_mode = Environment.BG_COLOR
	environment.background_color = Color(0.54, 0.72, 0.84)
	environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	environment.ambient_light_color = Color(0.78, 0.84, 0.92)
	environment.ambient_light_energy = 0.72
	environment.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	_world_environment.environment = environment
	add_child(_world_environment)
	_sun_light = DirectionalLight3D.new()
	_sun_light.name = "DaylightSun"
	_sun_light.rotation_degrees = Vector3(-48.0, -32.0, 0.0)
	_sun_light.light_energy = 1.25
	_sun_light.shadow_enabled = true
	add_child(_sun_light)
	set_world_time("2026-05-04T12:00:00+00:00")

func set_world_time(clock_text: String) -> void:
	if clock_text.length() < 16 or clock_text.substr(10, 1) != "T":
		return
	var time_text: String = clock_text.substr(11, 5)
	if time_text.substr(2, 1) != ":":
		return
	var hour: float = float(int(time_text.substr(0, 2))) + float(int(time_text.substr(3, 2))) / 60.0
	var morning: float = clampf((hour - 5.0) / 2.0, 0.0, 1.0)
	var evening: float = clampf((21.0 - hour) / 2.0, 0.0, 1.0)
	var daylight: float = minf(morning, evening)
	var night_factor: float = 1.0 - daylight
	if _world_environment != null and _world_environment.environment != null:
		var environment: Environment = _world_environment.environment
		environment.background_color = Color(0.025, 0.045, 0.085).lerp(Color(0.54, 0.72, 0.84), daylight)
		environment.ambient_light_color = Color(0.30, 0.36, 0.49).lerp(Color(0.78, 0.84, 0.92), daylight)
		environment.ambient_light_energy = lerpf(0.34, 0.78, daylight)
	if _sun_light != null:
		_sun_light.light_energy = lerpf(0.025, 1.25, daylight)
		_sun_light.light_color = Color(1.0, 0.72, 0.48).lerp(Color(1.0, 0.97, 0.9), daylight)
		_sun_light.rotation_degrees.x = lerpf(8.0, -48.0, daylight)
	for street_light in _street_lights:
		if is_instance_valid(street_light):
			street_light.light_energy = night_factor * 1.8
			street_light.visible = night_factor > 0.03

func _build_district() -> void:
	_add_static_box(self, "DistrictGround", Vector3(0.0, -0.3, 0.0), Vector3(90.0, 0.6, 90.0), Color(0.31, 0.42, 0.34))
	_add_static_box(self, "MainRoad", Vector3(0.0, 0.025, 18.0), Vector3(24.0, 0.05, 12.0), Color(0.16, 0.18, 0.2))
	_add_static_box(self, "RoadNorthSidewalk", Vector3(0.0, 0.11, 10.9), Vector3(24.0, 0.18, 2.2), Color(0.58, 0.58, 0.54))
	_add_static_box(self, "RoadSouthSidewalk", Vector3(0.0, 0.11, 25.1), Vector3(24.0, 0.18, 2.2), Color(0.58, 0.58, 0.54))
	for marker_x in range(-10, 11, 4):
		_add_static_box(self, "RoadMarking", Vector3(float(marker_x), 0.065, 18.0), Vector3(1.8, 0.025, 0.12), Color(0.88, 0.83, 0.62))
	for stripe in range(7):
		_add_static_box(self, "CrosswalkStripe", Vector3(-2.5 + float(stripe) * 0.82, 0.078, 13.0), Vector3(0.48, 0.028, 0.82), Color(0.91, 0.9, 0.82))
	_add_static_box(self, "SquarePath", Vector3(12.0, 0.015, 4.0), Vector3(13.0, 0.04, 18.0), Color(0.56, 0.57, 0.49))
	_add_static_box(self, "ParkGrass", Vector3(13.0, 0.01, 4.0), Vector3(10.0, 0.03, 14.0), Color(0.27, 0.46, 0.32))
	_add_static_box(self, "ParkPlanterWest", Vector3(8.0, 0.22, 4.0), Vector3(0.48, 0.42, 11.5), Color(0.42, 0.32, 0.23))
	_add_static_box(self, "ParkPlanterEast", Vector3(18.0, 0.22, 4.0), Vector3(0.48, 0.42, 11.5), Color(0.42, 0.32, 0.23))
	_add_shrub_cluster(Vector3(8.9, 0.0, -3.2), Color(0.24, 0.43, 0.28))
	_add_shrub_cluster(Vector3(17.0, 0.0, -3.0), Color(0.29, 0.48, 0.31))
	_add_shrub_cluster(Vector3(8.9, 0.0, 8.0), Color(0.22, 0.39, 0.25))
	_add_shrub_cluster(Vector3(17.0, 0.0, 8.0), Color(0.28, 0.45, 0.29))
	_add_flower_bed(Vector3(10.0, 0.0, 10.1))
	_add_flower_bed(Vector3(15.0, 0.0, -2.0))
	for bollard_x in [-4.8, -3.8, 3.8, 4.8]:
		_add_visual_box(self, "SidewalkBollard", Vector3(bollard_x, 0.43, 12.1), Vector3(0.18, 0.78, 0.18), Color(0.24, 0.29, 0.31))
		_add_visual_box(self, "SidewalkBollardCap", Vector3(bollard_x, 0.84, 12.1), Vector3(0.22, 0.08, 0.22), Color(0.84, 0.68, 0.43))

	var buildings := [
		{"name": "DistantBuildingA", "center": Vector3(-18.0, 3.0, -8.0), "size": Vector3(9.0, 6.0, 13.0), "wall": Color(0.63, 0.59, 0.51), "trim": Color(0.34, 0.29, 0.24), "accent": Color(0.72, 0.43, 0.24)},
		{"name": "DistantBuildingB", "center": Vector3(23.0, 4.0, -13.0), "size": Vector3(11.0, 8.0, 15.0), "wall": Color(0.59, 0.62, 0.66), "trim": Color(0.27, 0.32, 0.39), "accent": Color(0.77, 0.68, 0.48)},
		{"name": "DistantBuildingC", "center": Vector3(-21.0, 3.5, 23.0), "size": Vector3(12.0, 7.0, 11.0), "wall": Color(0.68, 0.57, 0.48), "trim": Color(0.37, 0.25, 0.19), "accent": Color(0.83, 0.72, 0.55)},
		{"name": "DistantBuildingD", "center": Vector3(23.0, 3.0, 27.0), "size": Vector3(10.0, 6.0, 12.0), "wall": Color(0.67, 0.66, 0.58), "trim": Color(0.33, 0.35, 0.32), "accent": Color(0.48, 0.61, 0.55)}
	]
	for building in buildings:
		var center: Vector3 = building["center"]
		var size: Vector3 = building["size"]
		_add_static_box(self, str(building["name"]), center, size, building["wall"])
		_decorate_building(center, size, building["trim"], building["accent"])

	_add_tree(Vector3(9.0, 0.0, -1.0))
	_add_tree(Vector3(16.0, 0.0, -1.0))
	_add_tree(Vector3(9.0, 0.0, 8.0))
	_add_tree(Vector3(17.0, 0.0, 8.0))
	_add_tree(Vector3(-11.0, 0.0, 6.0))
	_add_tree(Vector3(-13.0, 0.0, 13.0))
	_add_bench(Vector3(12.5, 0.25, 4.0))
	_add_bench(Vector3(12.5, 0.25, -2.0))
	_add_lamp(Vector3(6.5, 0.0, 13.0))
	_add_lamp(Vector3(-7.0, 0.0, 13.0))
	_add_lamp(Vector3(6.5, 0.0, 24.0))
	_add_lamp(Vector3(-7.0, 0.0, 24.0))
	_add_visual_box(self, "PlazaLandmarkBase", Vector3(12.5, 0.32, 11.0), Vector3(2.4, 0.64, 2.4), Color(0.44, 0.4, 0.32))
	_add_visual_box(self, "PlazaLandmarkColumn", Vector3(12.5, 1.7, 11.0), Vector3(0.8, 2.2, 0.8), Color(0.75, 0.7, 0.58))
	_add_visual_box(self, "PlazaLandmarkCap", Vector3(12.5, 2.9, 11.0), Vector3(1.5, 0.3, 1.5), Color(0.79, 0.57, 0.31))
	_add_visual_box(self, "ParkSign", Vector3(18.1, 1.25, 9.5), Vector3(0.12, 0.8, 1.5), Color(0.16, 0.28, 0.23))
	_add_interactable_box("DistrictJobBoard", Vector3(5.5, 0.9, 6.2), Vector3(0.7, 1.7, 0.28), Color(0.35, 0.24, 0.16), "Accetta un turno · 30 min", "Bacheca dei lavori del quartiere.", "work_shift")
	_add_visual_box(self, "JobBoardHeader", Vector3(5.5, 1.65, 6.03), Vector3(0.58, 0.24, 0.04), Color(0.84, 0.68, 0.39))
	_add_visual_box(self, "JobBoardNotice", Vector3(5.5, 1.05, 6.03), Vector3(0.46, 0.7, 0.04), Color(0.83, 0.79, 0.65))

func _decorate_building(center: Vector3, size: Vector3, trim: Color, accent: Color) -> void:
	var facade_z: float = center.z - size.z * 0.5 - 0.055
	var floors: int = maxi(1, int(floor(size.y / 2.5)))
	var columns: int = maxi(2, int(floor(size.x / 2.8)))
	var spacing: float = size.x / float(columns)
	for floor_index in range(floors):
		var window_y: float = center.y - size.y * 0.5 + 1.65 + float(floor_index) * 2.25
		for column_index in range(columns):
			var window_x: float = center.x - size.x * 0.5 + spacing * (float(column_index) + 0.5)
			_add_visual_box(self, "FacadeWindowFrame", Vector3(window_x, window_y, facade_z), Vector3(1.22, 1.34, 0.12), trim)
			_add_visual_box(self, "FacadeWindowGlass", Vector3(window_x, window_y, facade_z - 0.075), Vector3(0.94, 1.04, 0.035), Color(0.18, 0.3, 0.36))
			_add_visual_box(self, "WindowSill", Vector3(window_x, window_y - 0.66, facade_z - 0.1), Vector3(1.35, 0.1, 0.22), accent)
	_add_visual_box(self, "EntranceFrame", Vector3(center.x, center.y - size.y * 0.5 + 1.05, facade_z - 0.08), Vector3(1.55, 2.15, 0.18), trim)
	_add_visual_box(self, "EntranceDoor", Vector3(center.x, center.y - size.y * 0.5 + 1.0, facade_z - 0.19), Vector3(1.18, 1.9, 0.08), accent)
	_add_visual_box(self, "FacadeCornice", Vector3(center.x, center.y + size.y * 0.5 + 0.12, center.z), Vector3(size.x + 0.35, 0.24, size.z + 0.35), trim)
	_add_visual_box(self, "FacadePlinth", Vector3(center.x, center.y - size.y * 0.5 + 0.18, facade_z - 0.04), Vector3(size.x, 0.32, 0.16), trim)

func _add_visual_box(parent: Node3D, node_name: String, at: Vector3, dimensions: Vector3, color: Color) -> MeshInstance3D:
	var visual := MeshInstance3D.new()
	visual.name = node_name
	var mesh := BoxMesh.new()
	mesh.size = dimensions
	visual.mesh = mesh
	visual.position = at
	var material := StandardMaterial3D.new()
	material.albedo_color = color
	material.roughness = 0.82
	visual.material_override = material
	parent.add_child(visual, true)
	return visual

func _add_visual_sphere(parent: Node3D, node_name: String, at: Vector3, dimensions: Vector3, color: Color) -> MeshInstance3D:
	var visual := MeshInstance3D.new()
	visual.name = node_name
	var mesh := SphereMesh.new()
	mesh.radius = 0.5
	mesh.height = 1.0
	mesh.radial_segments = 8
	mesh.rings = 4
	visual.mesh = mesh
	visual.position = at
	visual.scale = dimensions
	var material := StandardMaterial3D.new()
	material.albedo_color = color
	material.roughness = 0.94
	visual.material_override = material
	parent.add_child(visual, true)
	return visual

func _add_shrub_cluster(center: Vector3, leaf_color: Color) -> void:
	_add_visual_sphere(self, "ParkShrubLeaf", center + Vector3(-0.34, 0.48, 0.0), Vector3(0.9, 0.72, 0.82), leaf_color)
	_add_visual_sphere(self, "ParkShrubLeaf", center + Vector3(0.32, 0.44, -0.08), Vector3(0.82, 0.68, 0.76), leaf_color.lightened(0.08))
	_add_visual_sphere(self, "ParkShrubLeaf", center + Vector3(0.0, 0.72, 0.2), Vector3(0.78, 0.72, 0.74), leaf_color.darkened(0.06))

func _add_flower_bed(center: Vector3) -> void:
	_add_visual_box(self, "FlowerBedSoil", center + Vector3(0.0, 0.12, 0.0), Vector3(1.8, 0.2, 0.72), Color(0.31, 0.23, 0.17))
	for flower_index in range(5):
		var x_offset: float = -0.64 + float(flower_index) * 0.32
		_add_visual_sphere(self, "FlowerBedFoliage", center + Vector3(x_offset, 0.42, 0.0), Vector3(0.32, 0.42, 0.3), Color(0.28, 0.49, 0.29))
		var bloom_color: Color = [Color(0.88, 0.58, 0.46), Color(0.91, 0.78, 0.43), Color(0.73, 0.65, 0.82)][flower_index % 3]
		_add_visual_sphere(self, "FlowerBloom", center + Vector3(x_offset, 0.68, 0.0), Vector3(0.22, 0.2, 0.22), bloom_color)

func _build_house() -> void:
	var wall := Color(0.76, 0.72, 0.64)
	var trim := Color(0.32, 0.36, 0.39)
	_add_static_box(self, "HomeFloor", Vector3(0.0, 0.12, -11.0), Vector3(12.0, 0.25, 12.0), Color(0.56, 0.49, 0.39))
	_add_static_box(self, "HomeLeftWall", Vector3(-5.9, 1.75, -11.0), Vector3(0.3, 3.0, 12.0), wall)
	_add_static_box(self, "HomeRightWall", Vector3(5.9, 1.75, -11.0), Vector3(0.3, 3.0, 12.0), wall)
	_add_static_box(self, "HomeBackWall", Vector3(0.0, 1.75, -16.9), Vector3(12.0, 3.0, 0.3), wall)
	_add_static_box(self, "HomeFrontLeftWall", Vector3(-3.55, 1.75, -5.0), Vector3(4.9, 3.0, 0.3), wall)
	_add_static_box(self, "HomeFrontRightWall", Vector3(3.55, 1.75, -5.0), Vector3(4.9, 3.0, 0.3), wall)
	_add_static_box(self, "HomeDoorLintel", Vector3(0.0, 3.08, -5.0), Vector3(2.2, 0.34, 0.34), trim)
	_add_static_box(self, "HomeFrontStep", Vector3(0.0, 0.18, -4.25), Vector3(2.5, 0.36, 1.0), Color(0.48, 0.48, 0.45))
	_add_static_box(self, "HomeRoof", Vector3(0.0, 3.38, -11.0), Vector3(12.8, 0.34, 13.0), Color(0.24, 0.29, 0.31))
	_add_visual_box(self, "HomeRoofFrontTrim", Vector3(0.0, 3.2, -4.55), Vector3(12.8, 0.24, 0.34), trim)
	_add_visual_box(self, "HomeRoofRidge", Vector3(0.0, 3.62, -11.0), Vector3(12.2, 0.16, 0.3), Color(0.72, 0.56, 0.37))
	_add_visual_box(self, "HomePorchCanopy", Vector3(0.0, 3.0, -4.1), Vector3(4.1, 0.18, 2.0), Color(0.31, 0.37, 0.38))
	_add_visual_box(self, "HomePorchPostLeft", Vector3(-1.75, 1.55, -3.55), Vector3(0.14, 3.0, 0.14), trim)
	_add_visual_box(self, "HomePorchPostRight", Vector3(1.75, 1.55, -3.55), Vector3(0.14, 3.0, 0.14), trim)
	for window_x in [-3.65, 3.65]:
		_add_visual_box(self, "HomeWindowFrame", Vector3(window_x, 2.0, -5.19), Vector3(1.8, 1.5, 0.12), trim)
		_add_visual_box(self, "HomeWindowGlass", Vector3(window_x, 2.0, -5.27), Vector3(1.48, 1.18, 0.035), Color(0.24, 0.39, 0.44))
		_add_visual_box(self, "HomeWindowMullion", Vector3(window_x, 2.0, -5.3), Vector3(0.09, 1.2, 0.04), Color(0.86, 0.81, 0.68))
		_add_visual_box(self, "HomeWindowSill", Vector3(window_x, 1.22, -5.28), Vector3(2.0, 0.12, 0.28), Color(0.43, 0.35, 0.28))
		_add_visual_box(self, "HomeShutterLeft", Vector3(window_x - 1.0, 2.0, -5.21), Vector3(0.24, 1.48, 0.12), Color(0.28, 0.42, 0.4))
		_add_visual_box(self, "HomeShutterRight", Vector3(window_x + 1.0, 2.0, -5.21), Vector3(0.24, 1.48, 0.12), Color(0.28, 0.42, 0.4))
	_add_visual_box(self, "HomeDoorNumber", Vector3(1.1, 2.35, -5.23), Vector3(0.28, 0.32, 0.05), Color(0.82, 0.67, 0.39))
	_add_visual_box(self, "HomeDoorLight", Vector3(-1.25, 2.75, -5.28), Vector3(0.28, 0.42, 0.16), Color(0.96, 0.78, 0.43))
	_add_visual_box(self, "HomeGardenPlanterLeft", Vector3(-2.8, 0.28, -3.95), Vector3(1.3, 0.48, 0.75), Color(0.43, 0.29, 0.21))
	_add_visual_box(self, "HomeGardenPlanterRight", Vector3(2.8, 0.28, -3.95), Vector3(1.3, 0.48, 0.75), Color(0.43, 0.29, 0.21))
	_add_visual_box(self, "HomeGardenPlantLeft", Vector3(-2.8, 0.78, -3.95), Vector3(0.82, 0.64, 0.48), Color(0.27, 0.48, 0.3))
	_add_visual_box(self, "HomeGardenPlantRight", Vector3(2.8, 0.78, -3.95), Vector3(0.82, 0.64, 0.48), Color(0.3, 0.52, 0.32))
	_add_interactable_box("LivingRoomSofa", Vector3(-3.4, 0.7, -8.0), Vector3(2.6, 0.85, 1.0), Color(0.32, 0.38, 0.43), "Rilassati sul divano", "Ti concedi una pausa.", "relax")
	_add_visual_box(self, "SofaBackCushion", Vector3(-3.4, 1.13, -8.42), Vector3(2.45, 0.66, 0.28), Color(0.4, 0.47, 0.5))
	_add_visual_box(self, "SofaSeatCushion", Vector3(-3.4, 1.15, -7.86), Vector3(2.3, 0.16, 0.68), Color(0.52, 0.57, 0.58))
	_add_static_box(self, "LivingRoomTable", Vector3(-1.3, 0.55, -9.0), Vector3(1.5, 0.16, 0.9), Color(0.34, 0.22, 0.14))
	for leg_x in [-1.88, -0.72]:
		for leg_z in [-9.34, -8.66]:
			_add_visual_box(self, "CoffeeTableLeg", Vector3(leg_x, 0.3, leg_z), Vector3(0.09, 0.5, 0.09), Color(0.22, 0.16, 0.12))
	_add_interactable_box("KitchenCounter", Vector3(3.8, 0.65, -14.6), Vector3(3.0, 0.8, 0.8), Color(0.49, 0.48, 0.43), "Prepara un pasto · 5 €", "La cucina è pronta.", "meal")
	_add_visual_box(self, "BathroomTileFloor", Vector3(-3.9, 0.27, -14.7), Vector3(3.1, 0.12, 3.4), Color(0.66, 0.71, 0.69))
	_add_interactable_box("BathroomShower", Vector3(-4.55, 0.85, -14.55), Vector3(1.25, 1.65, 1.25), Color(0.52, 0.66, 0.69), "Fai una doccia", "Il bagno è pronto.", "shower")
	_add_visual_box(self, "ShowerGlassPanel", Vector3(-3.82, 1.35, -14.55), Vector3(0.08, 1.35, 1.25), Color(0.62, 0.78, 0.81))
	_add_visual_box(self, "ShowerHead", Vector3(-4.55, 1.72, -14.0), Vector3(0.32, 0.08, 0.24), Color(0.72, 0.76, 0.77))
	_add_visual_box(self, "KitchenUpperCabinet", Vector3(3.8, 2.25, -15.0), Vector3(3.1, 1.0, 0.34), Color(0.57, 0.51, 0.42))
	_add_visual_box(self, "KitchenSink", Vector3(3.8, 1.1, -14.15), Vector3(0.85, 0.08, 0.52), Color(0.68, 0.72, 0.72))
	_add_visual_box(self, "KitchenBacksplash", Vector3(3.8, 1.68, -15.03), Vector3(3.0, 0.42, 0.06), Color(0.63, 0.69, 0.66))
	_add_interactable_box("BedroomBed", Vector3(3.4, 0.4, -8.4), Vector3(2.2, 0.45, 3.0), Color(0.68, 0.68, 0.65), "Dormi e recupera energie", "Ti prepari a riposare.", "sleep")
	_add_visual_box(self, "BedroomHeadboard", Vector3(3.4, 0.95, -9.9), Vector3(2.2, 1.1, 0.18), trim)
	_add_visual_box(self, "BedroomPillow", Vector3(3.4, 0.72, -9.55), Vector3(1.3, 0.22, 0.7), Color(0.86, 0.83, 0.73))
	_add_visual_box(self, "BedroomBlanket", Vector3(3.4, 0.73, -8.0), Vector3(2.0, 0.16, 1.45), Color(0.3, 0.43, 0.51))

func _create_door() -> void:
	door = StaticBody3D.new()
	door.name = "FrontDoor"
	door.set_script(DOOR_SCRIPT)
	door.position = Vector3(-0.9, 0.25, -5.17)
	door.collision_layer = 1
	door.collision_mask = 1
	door.process_mode = Node.PROCESS_MODE_PAUSABLE
	var collision := CollisionShape3D.new()
	var shape := BoxShape3D.new()
	shape.size = Vector3(1.8, 2.4, 0.16)
	collision.shape = shape
	collision.position = Vector3(0.9, 1.2, 0.0)
	door.add_child(collision)
	var panel := MeshInstance3D.new()
	var mesh := BoxMesh.new()
	mesh.size = shape.size
	panel.mesh = mesh
	panel.position = collision.position
	var material := StandardMaterial3D.new()
	material.albedo_color = Color(0.35, 0.22, 0.14)
	material.roughness = 0.72
	panel.material_override = material
	door.add_child(panel)
	add_child(door)

func _create_npc() -> void:
	_player_route_anchors = {
		"node-residence-a": Vector3(0.0, 0.0, -1.8),
		"node-residence-b": Vector3(-21.0, 0.0, 22.0),
		"node-market": Vector3(-17.0, 0.0, -8.0),
		"node-workshop": Vector3(22.0, 0.0, -13.0)
	}
	npc = _spawn_resident_npc("resident-luca", "Luca", "node-residence-a", Vector3.ZERO)
	_spawn_resident_npc("resident-ada", "Ada", "node-residence-a", Vector3(1.35, 0.0, 0.55))
	_spawn_resident_npc("resident-marta", "Marta", "node-residence-b", Vector3(-1.25, 0.0, -0.45))

func _spawn_resident_npc(person_id: String, display_name: String, location_id: String, visual_offset: Vector3) -> CharacterBody3D:
	var resident := NPC_SCRIPT.new() as CharacterBody3D
	resident.name = display_name + "_NPC"
	resident.set("person_id", person_id)
	resident.set("display_name", display_name)
	resident.set_meta("spawn_location_id", location_id)
	resident.position = _player_route_anchors[location_id] + visual_offset
	resident.collision_layer = 1
	resident.collision_mask = 1
	resident.call("configure_route_anchors", _player_route_anchors, visual_offset)
	add_child(resident)
	_npc_population.append(resident)
	return resident

func _find_resident_npc(person_id: String) -> Node:
	for resident in _npc_population:
		if is_instance_valid(resident) and str(resident.get("person_id")) == person_id:
			return resident
	return null

func _set_npc_population_simulation_client() -> void:
	_npc_roster_discovered = false
	for resident in _npc_population:
		if is_instance_valid(resident):
			resident.call("set_simulation_client", simulation_client)

func _refresh_npc_population_state() -> void:
	if simulation_client == null or not bool(simulation_client.call("is_connected_to_sidecar")):
		return
	if not _npc_roster_discovered:
		var snapshot_response: Dictionary = await simulation_client.call("request", "read_snapshot")
		if not bool(snapshot_response.get("ok", false)):
			return
		var people_value: Variant = snapshot_response.get("result", {}).get("people", {})
		if typeof(people_value) != TYPE_DICTIONARY:
			return
		var people: Dictionary = people_value
		var resident_ids: Array = people.keys()
		resident_ids.sort()
		var residents_per_location: Dictionary = {}
		for resident in _npc_population:
			if not is_instance_valid(resident):
				continue
			var spawn_location: String = str(resident.get_meta("spawn_location_id", ""))
			if spawn_location.is_empty():
				spawn_location = str(resident.call("get_kernel_location_id"))
			if not spawn_location.is_empty():
				residents_per_location[spawn_location] = int(residents_per_location.get(spawn_location, 0)) + 1
		for person_id_value in resident_ids:
			var person_id: String = str(person_id_value)
			if person_id == PLAYER_PERSON_ID:
				continue
			var person_value: Variant = people[person_id_value]
			if typeof(person_value) != TYPE_DICTIONARY:
				continue
			var person_data: Dictionary = person_value
			var location_id: String = str(person_data.get("location_id", ""))
			if not _player_route_anchors.has(location_id):
				continue
			var resident: Node = _find_resident_npc(person_id)
			if resident == null:
				var display_name: String = str(person_data.get("name", person_id))
				var resident_index: int = int(residents_per_location.get(location_id, 0))
				var visual_offset := Vector3(
					float((resident_index % 3) - 1) * 1.25,
					0.0,
					float((floori(float(resident_index) / 3.0)) + 1) * 1.1
				)
				resident = _spawn_resident_npc(person_id, display_name, location_id, visual_offset)
				if resident.name != display_name + "_NPC":
					resident.name = display_name + "_" + person_id + "_NPC"
				resident.call("set_simulation_client", simulation_client)
				residents_per_location[location_id] = resident_index + 1
		_npc_roster_discovered = true
	for resident in _npc_population:
		if resident == npc or not is_instance_valid(resident):
			continue
		await resident.call("refresh_kernel_person_state")

func set_active_social_npc(resident: Node) -> void:
	if resident != null and is_instance_valid(resident) and _npc_population.has(resident):
		_active_social_npc = resident

func sync_player_presence(world_position: Vector3) -> bool:
	if simulation_client == null or not bool(simulation_client.call("is_connected_to_sidecar")):
		return false
	var nearest_location_id: String = ""
	var nearest_distance_squared: float = INF
	for location_value in _player_route_anchors.keys():
		var location_id: String = str(location_value)
		var anchor: Vector3 = _player_route_anchors[location_value]
		var distance_squared: float = Vector2(world_position.x - anchor.x, world_position.z - anchor.z).length_squared()
		if distance_squared < nearest_distance_squared:
			nearest_distance_squared = distance_squared
			nearest_location_id = location_id
	if nearest_location_id.is_empty() or nearest_distance_squared > MAX_PRESENCE_ANCHOR_DISTANCE * MAX_PRESENCE_ANCHOR_DISTANCE:
		return false
	var current_response: Dictionary = await simulation_client.call("request", "read_person", {"person_id": PLAYER_PERSON_ID})
	if not bool(current_response.get("ok", false)):
		return false
	var current_model: Dictionary = current_response.get("result", {})
	if str(current_model.get("location_id", "")) == nearest_location_id:
		return true
	_presence_command_sequence += 1
	var command: Dictionary = {
		"command_id": "godot-player-presence-%d-%d" % [Time.get_ticks_usec(), _presence_command_sequence],
		"actor_id": PLAYER_PERSON_ID,
		"action": "register_presence",
		"target_id": nearest_location_id,
		"arguments": {}
	}
	var response: Dictionary = await simulation_client.call("request", "dispatch_command", command)
	if not bool(response.get("ok", false)):
		return false
	var receipt: Dictionary = response.get("result", {})
	var presence_updated: bool = str(receipt.get("status", "")) == "completed" and bool(receipt.get("success", false))
	if presence_updated:
		await refresh_player_status_from_kernel()
	return presence_updated


func _create_player() -> void:
	player = PLAYER_SCRIPT.new() as CharacterBody3D
	player.name = "Player"
	player.position = Vector3(0.0, 0.25, 0.5)
	player.collision_layer = 1
	player.collision_mask = 1
	add_child(player)

func _create_hud() -> void:
	hud = HUD_SCRIPT.new() as Node
	hud.name = "GameHUD"
	add_child(hud)
	player.set("hud", hud)
	hud.connect("resume_requested", Callable(self, "_resume_game"))
	hud.connect("save_requested", Callable(self, "_save_selected_slot"))
	hud.connect("load_requested", Callable(self, "_load_selected_slot"))
	hud.connect("pause_requested", Callable(self, "_pause_game"))
	hud.connect("shop_requested", Callable(self, "_open_shop"))
	hud.connect("shop_purchase_requested", Callable(self, "_purchase_shop_product"))
	hud.connect("shop_consume_requested", Callable(self, "_consume_shop_product"))
	hud.connect("inventory_consume_requested", Callable(self, "_consume_shop_product"))
	hud.connect("pantry_requested", Callable(self, "_refresh_accessible_storage_containers"))
	hud.connect("storage_container_selected", Callable(self, "_select_storage_container"))
	hud.connect("storage_store_requested", Callable(self, "_store_storage_product"))
	hud.connect("storage_take_requested", Callable(self, "_take_storage_product"))
	hud.connect("shop_job_requested", Callable(self, "_accept_market_job"))
	hud.connect("shop_work_requested", Callable(self, "_start_or_advance_market_work"))
	hud.connect("shop_work_toggle_requested", Callable(self, "_toggle_market_work"))
	hud.connect("shop_work_submit_requested", Callable(self, "_submit_market_work"))
	hud.connect("social_action_requested", Callable(self, "_dispatch_luca_social_action"))
	hud.connect("player_activity_requested", Callable(self, "_start_recommended_player_activity"))
	hud.connect("social_dialogue_opened", Callable(self, "_pause_for_social_dialogue"))
	hud.connect("social_dialogue_closed", Callable(self, "_close_social_dialogue"))
	_refresh_player_status()

func _refresh_player_activity_plan(force: bool = false) -> bool:
	if simulation_client == null or not bool(simulation_client.call("is_connected_to_sidecar")) or hud == null or not is_instance_valid(hud):
		return false
	if _activity_plan_request_in_flight:
		return false
	var bucket: String = ""
	if _last_kernel_clock_text.length() >= 16:
		var minute: int = int(_last_kernel_clock_text.substr(14, 2))
		bucket = _last_kernel_clock_text.substr(0, 14) + str(int(minute / 15))
		if not force and (minute % 15 != 0 or bucket == _last_activity_plan_bucket):
			return true
	elif not force:
		return false
	_activity_plan_request_in_flight = true
	var response: Dictionary = await simulation_client.call("request", "read_activity_plan", {"person_id": PLAYER_PERSON_ID})
	_activity_plan_request_in_flight = false
	if not bool(response.get("ok", false)):
		return false
	var plan_value: Variant = response.get("result", {})
	if typeof(plan_value) != TYPE_DICTIONARY:
		return false
	_last_activity_plan = plan_value.duplicate(true)
	hud.call("set_player_activity_plan", _last_activity_plan)
	if not _last_player_person_model.is_empty():
		hud.call("set_day_guidance", _build_day_guidance(_last_player_person_model, _last_activity_plan))
	if not bucket.is_empty():
		_last_activity_plan_bucket = bucket
	return true

func _build_day_guidance(person_model: Dictionary, activity_plan: Dictionary) -> String:
	var location_id: String = str(person_model.get("location_id", ""))
	var current_activity_value: Variant = person_model.get("current_activity")
	var current_activity: Dictionary = current_activity_value if typeof(current_activity_value) == TYPE_DICTIONARY else {}
	if not current_activity.is_empty():
		var current_activity_id: String = str(current_activity.get("activity_id", current_activity.get("kind", "attività"))).replace("_", " ")
		return "Attività in corso: %s. Puoi decidere liberamente cosa fare dopo." % current_activity_id

	var work_task: Dictionary = {}
	var work_priority: int = 0
	var work_tasks_value: Variant = person_model.get("active_work_tasks", [])
	if typeof(work_tasks_value) == TYPE_ARRAY:
		for task_value in work_tasks_value:
			if typeof(task_value) != TYPE_DICTIONARY:
				continue
			var task: Dictionary = task_value
			var task_status: String = str(task.get("status", ""))
			var task_priority: int = 0
			match task_status:
				"in_progress":
					task_priority = 3
				"paused":
					task_priority = 2
				"offered":
					task_priority = 1
			if task_priority > work_priority:
				work_priority = task_priority
				work_task = task
	if not work_task.is_empty():
		var task_status: String = str(work_task.get("status", ""))
		var remaining_minutes: int = maxi(0, int(work_task.get("planned_minutes", 60)) - int(work_task.get("elapsed_minutes", 0)))
		if task_status == "in_progress":
			if location_id == "node-market":
				return "Turno al Market in corso: continua dal pannello Market. Restano %d minuti; il saldo viene aggiornato dal kernel al completamento." % remaining_minutes
			return "Hai un turno al Market in corso: puoi raggiungerlo per riprendere il lavoro. Restano %d minuti." % remaining_minutes
		if location_id == "node-market":
			return "Il tuo turno è pronto: apri il pannello Market per avviarlo o riprenderlo. Puoi anche dedicarti ad altro."
		return "Hai un'opportunità di lavoro al Market: raggiungilo per avviare o riprendere il turno, quando ti va."

	var selected_value: Variant = activity_plan.get("selected")
	var selected: Dictionary = selected_value if typeof(selected_value) == TYPE_DICTIONARY else {}
	if not selected.is_empty() and bool(selected.get("available", false)):
		var action_id: String = str(selected.get("activity_id", ""))
		var action_names := {
			"eat": "mangiare", "drink": "bere", "shower": "fare la doccia",
			"sleep": "riposare", "socialize": "incontrare qualcuno", "rest": "fare una pausa"
		}
		var action_name: String = str(action_names.get(action_id, "svolgere un'attività"))
		var duration: int = maxi(0, int(selected.get("duration_minutes", 0)))
		return "Spunto facoltativo: %s (%d min). Puoi usare il consiglio qui sopra oppure ignorarlo e continuare a esplorare." % [action_name, duration]

	var needs_value: Variant = person_model.get("needs", {})
	var needs: Dictionary = needs_value if typeof(needs_value) == TYPE_DICTIONARY else {}
	if int(needs.get("social", 0)) >= 65:
		return "La socialità merita attenzione: incontra un residente e scegli come conversare. Le risposte dipendono dal rapporto e dalla presenza."
	var hour: int = -1
	if _last_kernel_clock_text.length() >= 13 and _last_kernel_clock_text.substr(10, 1) == "T":
		hour = int(_last_kernel_clock_text.substr(11, 2))
	if hour >= 20 or (hour >= 0 and hour < 6):
		if location_id == "node-residence-a":
			return "È sera: sei a casa. Puoi sistemare le provviste o riposare, senza fretta."
		return "È sera: puoi rientrare a casa e prepararti al riposo, oppure restare a esplorare."
	if location_id == "node-residence-a":
		return "Sei a casa: controlla la dispensa, prepara un pasto o organizza la prossima uscita. La giornata resta tua."
	if location_id == "node-market":
		return "Sei al Market: puoi fare acquisti, rifornire lo zaino o valutare un contratto di lavoro."
	if hour >= 8 and hour < 19:
		return "Il quartiere è attivo: esplora, incontra i residenti o raggiungi il Market per un lavoro facoltativo."
	return "Giornata libera: esplora il quartiere, incontra i residenti o torna a casa quando preferisci."


func _start_recommended_player_activity() -> void:
	_last_player_activity_result = "started"
	if _world_time_action_in_progress or simulation_client == null or not bool(simulation_client.call("is_connected_to_sidecar")):
		_last_player_activity_result = "busy_or_offline"
		return
	_last_completed_player_activity_id = ""
	var plan_response: Dictionary = await simulation_client.call("request", "read_activity_plan", {"person_id": PLAYER_PERSON_ID})
	if not bool(plan_response.get("ok", false)):
		_last_player_activity_result = "plan_unavailable"
		_show_message("Piano attività non disponibile: riprova tra poco.")
		return
	var selected_value: Variant = plan_response.get("result", {}).get("selected")
	var selected: Dictionary = selected_value if typeof(selected_value) == TYPE_DICTIONARY else {}
	if selected.is_empty() or not bool(selected.get("available", false)):
		_last_player_activity_result = "no_available_activity"
		await _refresh_player_activity_plan(true)
		_show_message("Nessuna attività è più disponibile: il kernel ha aggiornato il piano.")
		return
	var activity_id: String = str(selected.get("activity_id", ""))
	var duration_minutes: int = int(selected.get("duration_minutes", 0))
	if activity_id.is_empty() or duration_minutes <= 0:
		_last_player_activity_result = "invalid_activity"
		_show_message("Il kernel ha restituito un'attività non valida.")
		return
	var need_relief: Dictionary = {}
	var relief_value: Variant = selected.get("need_relief", {})
	if typeof(relief_value) == TYPE_DICTIONARY:
		for need_name in relief_value:
			need_relief[str(need_name)] = int(relief_value[need_name])
	var arguments: Dictionary = {
		"activity_id": activity_id,
		"duration_minutes": duration_minutes,
		"need_relief": need_relief
	}
	var product_value: Variant = selected.get("product_id")
	if typeof(product_value) == TYPE_STRING and not str(product_value).is_empty():
		arguments["product_id"] = str(product_value)
	var target_person_value: Variant = selected.get("target_person_id")
	if typeof(target_person_value) == TYPE_STRING and not str(target_person_value).is_empty():
		arguments["target_person_id"] = str(target_person_value)
	var receipt: Dictionary = await _dispatch_player_work_command("start_activity", "", arguments)
	if receipt.is_empty():
		_last_player_activity_result = "dispatch_rejected"
		await _refresh_player_activity_plan(true)
		return
	if not await _advance_world_time_for_player_action(duration_minutes):
		_last_player_activity_result = "time_advance_failed"
		_show_message("Attività interrotta: il tempo o la sincronizzazione non sono stati completati.")
		return
	await _refresh_player_activity_plan(true)
	_last_completed_player_activity_id = activity_id
	_last_player_activity_result = "completed"
	var action_names := {"eat": "Pasto", "drink": "Bevanda", "shower": "Doccia", "sleep": "Riposo", "socialize": "Socialità", "rest": "Pausa"}
	_show_message("%s completato: %d minuti simulati. Bisogni e conseguenze aggiornati dal kernel." % [str(action_names.get(activity_id, "Attività")), duration_minutes])


func _dispatch_luca_social_action(action_id: String) -> void:
	var target: Node = _active_social_npc if _active_social_npc != null and is_instance_valid(_active_social_npc) else npc
	if target == null or not is_instance_valid(target):
		return
	await target.call("dispatch_social_interaction", action_id, player)


func _pause_for_social_dialogue() -> void:
	get_tree().paused = true
	if not OS.has_feature("android") and not OS.has_feature("ios"):
		Input.mouse_mode = Input.MOUSE_MODE_VISIBLE


func _close_social_dialogue() -> void:
	_active_social_npc = null
	get_tree().paused = false
	if not OS.has_feature("android") and not OS.has_feature("ios"):
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED


func refresh_player_status_from_kernel() -> bool:
	if simulation_client == null or not bool(simulation_client.call("is_connected_to_sidecar")):
		return false
	var response: Dictionary = await simulation_client.call(
		"request", "read_person", {"person_id": PLAYER_PERSON_ID}
	)
	if not bool(response.get("ok", false)):
		return false
	var person_model: Dictionary = response.get("result", {})
	_last_player_person_model = person_model.duplicate(true)
	var needs: Dictionary = person_model.get("needs", {})
	if hud != null and is_instance_valid(hud):
		hud.call("set_shop_available", str(person_model.get("location_id", "")) == "node-market")
		var accessible_response: Dictionary = await simulation_client.call(
			"request", "read_accessible_storage_containers", {"actor_id": PLAYER_PERSON_ID}
		)
		var accessible_containers: Array = accessible_response.get("result", {}).get("containers", []) if bool(accessible_response.get("ok", false)) else []
		var selected_container_id: String = str(hud.call("set_accessible_storage_containers", accessible_containers))
		hud.call("set_pantry_available", not accessible_containers.is_empty())
		if not selected_container_id.is_empty():
			await _select_storage_container(selected_container_id)

	var money_euros: float = float(person_model.get("money_cents", 0)) / 100.0
	var status: String = "€%.2f  ·  Fame %d  Sete %d  Igiene %d  Energia %d  Stress %d  Sociale %d" % [
		money_euros,
		int(needs.get("hunger", 0)),
		int(needs.get("thirst", 0)),
		int(needs.get("hygiene", 0)),
		int(person_model.get("energy", 0)),
		int(needs.get("stress", 0)),
		int(needs.get("social", 0))
	]
	if hud != null and is_instance_valid(hud):
		hud.call("set_player_status", status)
		hud.call(
			"set_player_inventory",
			person_model.get("inventory_items", []),
			int(person_model.get("carried_weight_grams", 0)),
			int(person_model.get("carry_capacity_grams", 20000))
		)
	await _refresh_player_activity_plan(false)
	if hud != null and is_instance_valid(hud):
		hud.call("set_day_guidance", _build_day_guidance(_last_player_person_model, _last_activity_plan))
	return true


func _open_pantry() -> void:
	if simulation_client == null or not bool(simulation_client.call("is_connected_to_sidecar")):
		_show_message("I contenitori richiedono la connessione alla simulazione.")
		return
	if hud != null:
		hud.call("set_pantry_panel_visible", true)


func _refresh_accessible_storage_containers() -> void:
	if simulation_client == null or not bool(simulation_client.call("is_connected_to_sidecar")) or hud == null:
		return
	var response: Dictionary = await simulation_client.call(
		"request", "read_accessible_storage_containers", {"actor_id": PLAYER_PERSON_ID}
	)
	if not bool(response.get("ok", false)):
		hud.call("set_accessible_storage_containers", [])
		hud.call("set_pantry_available", false)
		return
	var containers: Array = response.get("result", {}).get("containers", [])
	var selected_id: String = str(hud.call("set_accessible_storage_containers", containers))
	hud.call("set_pantry_available", not containers.is_empty())
	if not selected_id.is_empty():
		await _select_storage_container(selected_id)


func _storage_transfer_failure_message(action: String, error_message: String) -> String:
	var error_code: String = error_message.strip_edges().to_lower()
	match error_code:
		"storage container capacity would be exceeded":
			return "Contenitore pieno: preleva qualcosa oppure scegli un altro deposito."
		"person carry capacity would be exceeded":
			return "Zaino al limite di peso: riponi alcuni oggetti prima di prelevare."
		"person does not own enough of this product":
			return "Nello zaino non c'è la quantità richiesta. Aggiorna l'inventario e riprova."
		"container does not hold enough of this product":
			return "Nel contenitore non è disponibile la quantità richiesta. Aggiorna il contenuto e riprova."
		"person does not have access to this container":
			return "Non hai i permessi necessari per usare questo contenitore."
		"person must be at the container building":
			return "Devi raggiungere l'edificio del contenitore per usarlo."
		"storage quantity must be positive":
			return "Seleziona una quantità maggiore di zero."
		"unknown product":
			return "Il prodotto non è più disponibile. Aggiorna l'inventario e riprova."
		"unknown container", "unknown storage container":
			return "Il contenitore non è più disponibile. Aggiorna l'elenco dei depositi."
		_:
			if action == "read_storage_container":
				return "Non è possibile aprire questo deposito. Controlla posizione e permessi."
			return "Trasferimento non riuscito. Controlla posizione, permessi, quantità e spazio disponibile, poi riprova."


func _select_storage_container(container_id: String) -> void:
	if container_id.is_empty() or simulation_client == null or not bool(simulation_client.call("is_connected_to_sidecar")):
		return
	var response: Dictionary = await simulation_client.call(
		"request", "read_storage_container",
		{"actor_id": PLAYER_PERSON_ID, "container_id": container_id}
	)
	if not bool(response.get("ok", false)):
		var read_error: String = str(response.get("error", {}).get("message", ""))
		_show_message(_storage_transfer_failure_message("read_storage_container", read_error))
		return
	if hud != null and is_instance_valid(hud):
		hud.call("set_storage_container_contents", response.get("result", {}))


func _storage_transfer_fingerprint(action: String, container_id: String, product_id: String, quantity: int) -> String:
	return JSON.stringify([action, container_id, product_id, quantity])


func _prepare_storage_transfer_command(action: String, container_id: String, product_id: String, quantity: int) -> Dictionary:
	var fingerprint: String = _storage_transfer_fingerprint(action, container_id, product_id, quantity)
	if not _pending_storage_transfer.is_empty():
		if str(_pending_storage_transfer.get("fingerprint", "")) != fingerprint:
			return {}
		var existing_command: Variant = _pending_storage_transfer.get("command", {})
		if typeof(existing_command) != TYPE_DICTIONARY:
			return {}
		var existing_command_dictionary: Dictionary = existing_command
		return existing_command_dictionary.duplicate(true)
	_shop_command_sequence += 1
	var command := {
		"command_id": "godot-storage-%s-%s-%d-%d" % [action, container_id, Time.get_ticks_usec(), _shop_command_sequence],
		"actor_id": PLAYER_PERSON_ID,
		"action": action,
		"target_id": container_id,
		"arguments": {"product_id": product_id, "quantity": quantity}
	}
	_pending_storage_transfer = {
		"fingerprint": fingerprint,
		"command": command.duplicate(true)
	}
	return command


func _clear_pending_storage_transfer(command_id: String) -> void:
	if _pending_storage_transfer.is_empty():
		return
	var pending_command: Variant = _pending_storage_transfer.get("command", {})
	if typeof(pending_command) == TYPE_DICTIONARY and str(pending_command.get("command_id", "")) == command_id:
		_pending_storage_transfer.clear()


func _storage_transfer_outcome_unconfirmed() -> void:
	_show_message("Esito del trasferimento non confermato. Riprova la stessa operazione con lo stesso contenitore, prodotto e quantità: il comando verrà riconosciuto senza duplicare il movimento.")


func _transfer_storage_product(action: String, container_id: String, product_id: String, quantity: int = 1) -> bool:
	if quantity <= 0 or container_id.is_empty() or product_id.is_empty():
		_show_message("Seleziona un contenitore e una quantità valida.")
		return false
	if simulation_client == null or not bool(simulation_client.call("is_connected_to_sidecar")):
		_show_message("La simulazione non è connessa.")
		return false
	if _storage_transfer_in_flight:
		_show_message("Un trasferimento è già in verifica. Attendi il risultato prima di avviare un'altra operazione.")
		return false
	var command: Dictionary = _prepare_storage_transfer_command(action, container_id, product_id, quantity)
	if command.is_empty():
		_storage_transfer_outcome_unconfirmed()
		return false
	var command_id: String = str(command.get("command_id", ""))
	if command_id.is_empty():
		_storage_transfer_outcome_unconfirmed()
		return false
	_storage_transfer_in_flight = true
	var response: Dictionary = await simulation_client.call("request", "dispatch_command", command)
	_storage_transfer_in_flight = false
	if not bool(response.get("ok", false)):
		_storage_transfer_outcome_unconfirmed()
		return false
	var receipt_value: Variant = response.get("result", {})
	if typeof(receipt_value) != TYPE_DICTIONARY:
		_storage_transfer_outcome_unconfirmed()
		return false
	var receipt: Dictionary = receipt_value
	if str(receipt.get("command_id", "")) != command_id:
		_storage_transfer_outcome_unconfirmed()
		return false
	var receipt_status: String = str(receipt.get("status", ""))
	if receipt_status != "completed" and receipt_status != "rejected":
		_storage_transfer_outcome_unconfirmed()
		return false
	if receipt_status == "rejected":
		_clear_pending_storage_transfer(command_id)
		var receipt_error: String = str(receipt.get("error_message", ""))
		_show_message(_storage_transfer_failure_message(action, receipt_error))
		return false
	if not bool(receipt.get("success", false)):
		_storage_transfer_outcome_unconfirmed()
		return false
	_clear_pending_storage_transfer(command_id)
	await refresh_player_status_from_kernel()
	await _select_storage_container(container_id)
	_show_message("%d unità %s." % [quantity, "riposte" if action == "store_product" else "prelevate"])
	return true


func _store_storage_product(container_id: String, product_id: String, quantity: int = 1) -> void:
	await _transfer_storage_product("store_product", container_id, product_id, quantity)


func _take_storage_product(container_id: String, product_id: String, quantity: int = 1) -> void:
	await _transfer_storage_product("take_product", container_id, product_id, quantity)


func _store_pantry_product(product_id: String, quantity: int = 1) -> void:
	await _store_storage_product("container-player-pantry", product_id, quantity)


func _take_pantry_product(product_id: String, quantity: int = 1) -> void:
	await _take_storage_product("container-player-pantry", product_id, quantity)


func _open_shop() -> void:
	if simulation_client == null or not bool(simulation_client.call("is_connected_to_sidecar")):
		_show_message("Il negozio richiede la connessione alla simulazione.")
		return
	var player_response: Dictionary = await simulation_client.call("request", "read_person", {"person_id": PLAYER_PERSON_ID})
	if not bool(player_response.get("ok", false)):
		_show_message("Impossibile leggere la posizione del protagonista.")
		return
	var person_model: Dictionary = player_response.get("result", {})
	if str(person_model.get("location_id", "")) != "node-market":
		_show_message("Raggiungi il Market per fare acquisti.")
		return
	var catalog_response: Dictionary = await simulation_client.call(
		"request", "read_shop_catalog",
		{"actor_id": PLAYER_PERSON_ID, "business_id": "business-market"}
	)
	if not bool(catalog_response.get("ok", false)):
		_show_message("Catalogo non disponibile: " + str(catalog_response.get("error", {}).get("message", "errore kernel")))
		return
	_shop_catalog = catalog_response.get("result", {})
	_update_shop_panel(person_model)
	hud.call("set_shop_panel_visible", true)

func _update_shop_panel(person_model: Dictionary = {}) -> void:
	if _shop_catalog.is_empty() or hud == null or not is_instance_valid(hud):
		return
	var products: Array = _shop_catalog.get("products", [])
	var groceries: Dictionary = {}
	for product_value in products:
		var product: Dictionary = product_value
		if str(product.get("product_id", "")) == "product-groceries":
			groceries = product
			break
	var inventory: Dictionary = person_model.get("inventory", {})
	var owned: int = int(inventory.get("product-groceries", 0))
	hud.call("set_shop_employment", str(person_model.get("job_id", "")), person_model.get("active_work_tasks", []))
	hud.call(
		"set_shop_catalog",
		bool(_shop_catalog.get("is_open", false)),
		str(groceries.get("name", "Generi alimentari")),
		int(groceries.get("unit_price_cents", 0)),
		int(groceries.get("stock_quantity", 0)),
		owned
	)
	hud.call("set_shop_products", products, inventory, bool(_shop_catalog.get("is_open", false)))

func _purchase_shop_product(product_id: String) -> void:
	if simulation_client == null or not bool(simulation_client.call("is_connected_to_sidecar")):
		return
	_shop_command_sequence += 1
	var command := {
		"command_id": "godot-shop-buy-%d-%d" % [Time.get_ticks_usec(), _shop_command_sequence],
		"actor_id": PLAYER_PERSON_ID,
		"action": "purchase_product",
		"target_id": "business-market",
		"arguments": {"product_id": product_id, "quantity": 1}
	}
	var response: Dictionary = await simulation_client.call("request", "dispatch_command", command)
	if not bool(response.get("ok", false)):
		_show_message("Acquisto non riuscito: " + str(response.get("error", {}).get("message", "errore kernel")))
		return
	var receipt: Dictionary = response.get("result", {})
	if str(receipt.get("status", "")) != "completed" or not bool(receipt.get("success", false)):
		_show_message("Acquisto rifiutato dal negozio.")
		return
	await refresh_player_status_from_kernel()
	await _refresh_shop_panel()
	_show_message("Acquisto registrato dal kernel.")

func _consume_shop_product(product_id: String) -> void:
	if simulation_client == null or not bool(simulation_client.call("is_connected_to_sidecar")):
		return
	var activity: Dictionary = await _dispatch_player_work_command("start_activity", "", {
		"activity_id": "consume", "duration_minutes": 20, "product_id": product_id
	})
	if activity.is_empty():
		return
	if not await _advance_world_time_for_player_action(20):
		return
	await _refresh_shop_panel()
	_show_message("Prodotto consumato: 20 minuti trascorsi; bisogni e inventario aggiornati dal kernel.")

func _dispatch_player_work_command(action: String, target_id: String = "", arguments: Dictionary = {}) -> Dictionary:
	if simulation_client == null or not bool(simulation_client.call("is_connected_to_sidecar")):
		return {}
	_shop_command_sequence += 1
	var command := {
		"command_id": "godot-player-work-%s-%d-%d" % [action, Time.get_ticks_usec(), _shop_command_sequence],
		"actor_id": PLAYER_PERSON_ID,
		"action": action,
		"arguments": arguments
	}
	if not target_id.is_empty():
		command["target_id"] = target_id
	var response: Dictionary = await simulation_client.call("request", "dispatch_command", command)
	if not bool(response.get("ok", false)):
		_show_message("Azione lavoro non riuscita: " + str(response.get("error", {}).get("message", "errore kernel")))
		return {}
	var receipt: Dictionary = response.get("result", {})
	if str(receipt.get("status", "")) != "completed" or not bool(receipt.get("success", false)):
		_show_message("Il kernel ha rifiutato l'azione di lavoro: " + str(receipt.get("error_message", "precondizione non soddisfatta")))
		return {}
	return receipt

func _accept_market_job() -> void:
	var receipt: Dictionary = await _dispatch_player_work_command("accept_job", "job-market-clerk")
	if receipt.is_empty():
		return
	await refresh_player_status_from_kernel()
	await _refresh_shop_panel()
	_show_message("Contratto Market accettato: paga e progressi sono registrati dal kernel.")

func _start_or_advance_market_work() -> void:
	var person_response: Dictionary = await simulation_client.call("request", "read_person", {"person_id": PLAYER_PERSON_ID})
	if not bool(person_response.get("ok", false)):
		return
	var tasks: Array = person_response.get("result", {}).get("active_work_tasks", [])
	var selected_task: Dictionary = {}
	for task in tasks:
		if str(task.get("status", "")) == "in_progress":
			selected_task = task
			break
	if selected_task.is_empty():
		for task in tasks:
			if str(task.get("status", "")) == "offered":
				selected_task = task
				break
	if selected_task.is_empty():
		for task in tasks:
			if str(task.get("status", "")) == "paused":
				selected_task = task
				break
	var receipt: Dictionary = {}
	if selected_task.is_empty():
		var created: Dictionary = await _dispatch_player_work_command("create_work_task", "job-market-clerk", {"planned_minutes": 60})
		if created.is_empty():
			return
		var created_task: Dictionary = created.get("result", {}).get("task", {})
		receipt = await _dispatch_player_work_command("start_work_task", str(created_task.get("task_id", "")))
	else:
		var task_id: String = str(selected_task.get("task_id", ""))
		var status: String = str(selected_task.get("status", ""))
		if status == "offered":
			receipt = await _dispatch_player_work_command("start_work_task", task_id)
		elif status == "paused":
			receipt = await _dispatch_player_work_command("resume_work_task", task_id)
		elif status == "in_progress":
			var remaining: int = int(selected_task.get("planned_minutes", 60)) - int(selected_task.get("elapsed_minutes", 0))
			if remaining > 0:
				var work_minutes: int = mini(15, remaining)
				receipt = await _dispatch_timed_work_progress(task_id, work_minutes)
	if receipt.is_empty():
		return
	await refresh_player_status_from_kernel()
	await _refresh_shop_panel()

func _dispatch_timed_work_progress(task_id: String, minutes: int) -> Dictionary:
	_world_time_action_in_progress = true
	while _world_clock_tick_in_progress and not _closing:
		await get_tree().process_frame
	if _closing:
		_world_time_action_in_progress = false
		return {}
	var receipt: Dictionary = await _dispatch_player_work_command(
		"advance_work_task", task_id, {"minutes": minutes}
	)
	_world_time_action_in_progress = false
	if not receipt.is_empty():
		await _refresh_kernel_clock_display()
	return receipt


func _toggle_market_work() -> void:
	var response: Dictionary = await simulation_client.call("request", "read_person", {"person_id": PLAYER_PERSON_ID})
	if not bool(response.get("ok", false)):
		return
	var tasks: Array = response.get("result", {}).get("active_work_tasks", [])
	if tasks.is_empty():
		return
	var task: Dictionary = tasks[0]
	var action := "resume_work_task" if str(task.get("status", "")) == "paused" else "pause_work_task"
	var receipt: Dictionary = await _dispatch_player_work_command(action, str(task.get("task_id", "")))
	if receipt.is_empty():
		return
	await refresh_player_status_from_kernel()
	await _refresh_shop_panel()

func _submit_market_work() -> void:
	var response: Dictionary = await simulation_client.call("request", "read_person", {"person_id": PLAYER_PERSON_ID})
	if not bool(response.get("ok", false)):
		return
	var tasks: Array = response.get("result", {}).get("active_work_tasks", [])
	if tasks.is_empty():
		return
	var task: Dictionary = tasks[0]
	var task_id := str(task.get("task_id", ""))
	if str(task.get("status", "")) == "in_progress":
		var submitted: Dictionary = await _dispatch_player_work_command("submit_work_task", task_id)
		if submitted.is_empty():
			return
	var paid: Dictionary = await _dispatch_player_work_command("complete_work_task", task_id)
	if paid.is_empty():
		return
	var transaction: Dictionary = paid.get("result", {}).get("transaction", {})
	await refresh_player_status_from_kernel()
	await _refresh_shop_panel()
	_show_message("Turno completato: pagamento kernel di €%.2f." % (float(transaction.get("amount_cents", 0)) / 100.0))

func _refresh_shop_panel() -> void:
	if simulation_client == null or not bool(simulation_client.call("is_connected_to_sidecar")):
		return
	var person_response: Dictionary = await simulation_client.call("request", "read_person", {"person_id": PLAYER_PERSON_ID})
	var catalog_response: Dictionary = await simulation_client.call(
		"request", "read_shop_catalog",
		{"actor_id": PLAYER_PERSON_ID, "business_id": "business-market"}
	)
	if not bool(person_response.get("ok", false)) or not bool(catalog_response.get("ok", false)):
		return
	_shop_catalog = catalog_response.get("result", {})
	_update_shop_panel(person_response.get("result", {}))

func dispatch_kernel_player_activity(action: String) -> bool:
	if simulation_client == null or not bool(simulation_client.call("is_connected_to_sidecar")):
		return false
	var duration_minutes: int = 0
	var need_relief: Dictionary = {}
	var feedback: String = ""
	match action:
		"sleep":
			duration_minutes = 480
			need_relief = {"energy": 48}
			feedback = "Hai riposato per 8 ore; bisogni e orologio sono stati aggiornati dal kernel."
		"shower":
			duration_minutes = 15
			need_relief = {"hygiene": 52}
			feedback = "Doccia completata: 15 minuti trascorsi."
		"relax":
			duration_minutes = 30
			need_relief = {"stress": 24, "social": 8}
			feedback = "Pausa completata: 30 minuti trascorsi."
		_:
			return false
	var receipt: Dictionary = await _dispatch_player_work_command("start_activity", "", {
		"activity_id": action, "duration_minutes": duration_minutes, "need_relief": need_relief
	})
	if receipt.is_empty():
		return false
	if not await _advance_world_time_for_player_action(duration_minutes):
		return false
	_show_message(feedback)
	return true


func _consume_player_meal() -> void:
	if simulation_client == null or not bool(simulation_client.call("is_connected_to_sidecar")):
		_show_message("Il pasto richiede la connessione alla simulazione.")
		return
	var response: Dictionary = await simulation_client.call("request", "read_person", {"person_id": PLAYER_PERSON_ID})
	if not bool(response.get("ok", false)):
		_show_message("Impossibile leggere l'inventario per preparare il pasto.")
		return
	var items: Array = response.get("result", {}).get("inventory_items", [])
	var selected_product_id := ""
	for item_value in items:
		if typeof(item_value) != TYPE_DICTIONARY:
			continue
		var item: Dictionary = item_value
		var relief: Dictionary = item.get("need_relief", {})
		if str(item.get("category", "")) == "food" and int(item.get("quantity", 0)) > 0 and int(relief.get("hunger", 0)) > 0:
			selected_product_id = str(item.get("product_id", ""))
			break
	if selected_product_id.is_empty():
		var person_model: Dictionary = response.get("result", {})
		if str(person_model.get("location_id", "")) == "node-residence-a":
			var pantry_response: Dictionary = await simulation_client.call("request", "read_storage_container", {
				"actor_id": PLAYER_PERSON_ID, "container_id": "container-player-pantry"
			})
			if bool(pantry_response.get("ok", false)):
				for pantry_item_value in pantry_response.get("result", {}).get("items", []):
					if typeof(pantry_item_value) != TYPE_DICTIONARY:
						continue
					var pantry_item: Dictionary = pantry_item_value
					var pantry_product_id := str(pantry_item.get("product_id", ""))
					if str(pantry_item.get("category", "")) == "food" and int(pantry_item.get("quantity", 0)) > 0:
						selected_product_id = pantry_product_id
						break
			if not selected_product_id.is_empty():
				if await _transfer_storage_product("take_product", "container-player-pantry", selected_product_id, 1):
					await _consume_shop_product(selected_product_id)
				return
		_show_message("Non hai alimenti disponibili. Acquista al Market o riponi cibo nella dispensa.")
		return
	await _consume_shop_product(selected_product_id)

func apply_world_activity(action: String) -> String:
	if simulation_client != null and bool(simulation_client.call("is_connected_to_sidecar")):
		match action:
			"sleep", "shower", "relax":
				call_deferred("dispatch_kernel_player_activity", action)
				return "Attività inviata alla simulazione autorevole."
			"meal":
				call_deferred("_consume_player_meal")
				return "Pasto in preparazione: verrà usato un alimento dal tuo zaino."
			"work_shift":
				return "Turno sospeso: l'impiego e il pagamento non sono ancora collegati a Job/WorkTask kernel."
	match action:
		"meal":
			if player_money < 5:
				return "Non hai abbastanza denaro per preparare un pasto (5 €)."
			player_money -= 5
			player_needs["hunger"] = minf(100.0, float(player_needs["hunger"]) + 38.0)
			_refresh_player_status()
			return "Hai preparato un pasto. Fame ridotta · −5 €."
		"sleep":
			player_needs["energy"] = minf(100.0, float(player_needs["energy"]) + 48.0)
			player_needs["hunger"] = maxf(0.0, float(player_needs["hunger"]) - 3.0)
			player_needs["hygiene"] = maxf(0.0, float(player_needs["hygiene"]) - 2.0)
			_refresh_player_status()
			return "Hai dormito. Energia recuperata."
		"shower":
			player_needs["hygiene"] = minf(100.0, float(player_needs["hygiene"]) + 52.0)
			player_needs["energy"] = maxf(0.0, float(player_needs["energy"]) - 2.0)
			_refresh_player_status()
			return "Doccia completata. Igiene ripristinata."
		"relax":
			player_needs["fun"] = minf(100.0, float(player_needs["fun"]) + 24.0)
			player_needs["social"] = minf(100.0, float(player_needs["social"]) + 8.0)
			_refresh_player_status()
			return "Ti sei rilassato. Divertimento e umore migliorati."
		"work_shift":
			if work_shift_active:
				return "Hai già un turno in corso: %d/30 minuti." % work_shift_minutes
			if float(player_needs["energy"]) < 15.0 or float(player_needs["hunger"]) < 10.0:
				return "Sei troppo stanco o affamato per iniziare il turno."
			work_shift_active = true
			work_shift_minutes = 0
			_refresh_player_status()
			return "Turno iniziato: completa 30 minuti per ricevere 40 €."
		_:
			return "Non puoi svolgere questa attività."

func _advance_player_needs(minutes: float) -> void:
	var elapsed: float = maxf(0.0, minutes)
	player_needs["hunger"] = maxf(0.0, float(player_needs["hunger"]) - elapsed * 0.035)
	player_needs["energy"] = maxf(0.0, float(player_needs["energy"]) - elapsed * 0.022)
	player_needs["hygiene"] = maxf(0.0, float(player_needs["hygiene"]) - elapsed * 0.009)
	player_needs["fun"] = maxf(0.0, float(player_needs["fun"]) - elapsed * 0.006)
	player_needs["social"] = maxf(0.0, float(player_needs["social"]) - elapsed * 0.004)
	if work_shift_active:
		work_shift_minutes = mini(30, work_shift_minutes + maxi(0, floori(elapsed)))
		player_needs["energy"] = maxf(0.0, float(player_needs["energy"]) - elapsed * 0.028)
		player_needs["hunger"] = maxf(0.0, float(player_needs["hunger"]) - elapsed * 0.025)
		if work_shift_minutes >= 30:
			work_shift_active = false
			work_shift_minutes = 0
			completed_shifts += 1
			player_money += 40
			_show_message("Turno completato · stipendio +40 €.")
	_refresh_player_status()

func _refresh_player_status() -> void:
	if hud == null or not is_instance_valid(hud):
		return
	var shift_status: String = "Turno %d/30" % work_shift_minutes if work_shift_active else ("Turni %d" % completed_shifts)
	var status := "€%d  ·  F %d  E %d  I %d  Sv %d  Soc %d  ·  %s" % [
		player_money,
		roundi(float(player_needs["hunger"])),
		roundi(float(player_needs["energy"])),
		roundi(float(player_needs["hygiene"])),
		roundi(float(player_needs["fun"])),
		roundi(float(player_needs["social"])),
		shift_status
	]
	hud.call("set_player_status", status)

func _restore_player_needs(saved_needs: Variant, saved_money: Variant, saved_work_active: Variant = false, saved_work_minutes: Variant = 0, saved_completed_shifts: Variant = 0) -> void:
	if typeof(saved_needs) == TYPE_DICTIONARY:
		for need_name in ["hunger", "energy", "hygiene", "fun", "social"]:
			var value: Variant = saved_needs.get(need_name, player_needs[need_name])
			if (typeof(value) == TYPE_FLOAT or typeof(value) == TYPE_INT) and is_finite(float(value)):
				player_needs[need_name] = clampf(float(value), 0.0, 100.0)
	if (typeof(saved_money) == TYPE_INT or typeof(saved_money) == TYPE_FLOAT) and is_finite(float(saved_money)) and floorf(float(saved_money)) == float(saved_money):
		player_money = clampi(int(saved_money), 0, 999999)
	if typeof(saved_work_active) == TYPE_BOOL:
		work_shift_active = saved_work_active
	if (typeof(saved_work_minutes) == TYPE_INT or typeof(saved_work_minutes) == TYPE_FLOAT) and is_finite(float(saved_work_minutes)) and floorf(float(saved_work_minutes)) == float(saved_work_minutes):
		work_shift_minutes = clampi(int(saved_work_minutes), 0, 29) if work_shift_active else 0
	if (typeof(saved_completed_shifts) == TYPE_INT or typeof(saved_completed_shifts) == TYPE_FLOAT) and is_finite(float(saved_completed_shifts)) and floorf(float(saved_completed_shifts)) == float(saved_completed_shifts):
		completed_shifts = clampi(int(saved_completed_shifts), 0, 999999)
	_refresh_player_status()

func _pause_game() -> void:
	get_tree().paused = true
	if hud != null:
		hud.call("set_paused", true)
	if not OS.has_feature("android") and not OS.has_feature("ios"):
		Input.mouse_mode = Input.MOUSE_MODE_VISIBLE

func _resume_game() -> void:
	get_tree().paused = false
	if hud != null:
		hud.call("set_paused", false)
	if not OS.has_feature("android") and not OS.has_feature("ios"):
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED

func save_game(slot_id: String = "slot-1") -> bool:
	if player == null or door == null or npc == null:
		return false
	if _simulation_is_connected():
		var response: Dictionary = await simulation_client.call("request", "save_slot", {
			"slot_id": slot_id, "presentation_state": _capture_presentation_state()
		})
		if not bool(response.get("ok", false)):
			_show_message("Salvataggio non riuscito: " + str(response.get("error", {}).get("message", "errore kernel")))
			return false
		_remove_legacy_host_save(slot_id)
		_show_message("Partita salvata.")
		return true
	var save_path: String = _host_save_path(slot_id)
	if save_path.is_empty():
		_show_message("Slot di salvataggio non valido.")
		return false
	var position := player.global_position
	var data := {
		"schema_version": SAVE_SCHEMA_VERSION,
		"player_position": [position.x, position.y, position.z],
		"player_yaw": player.rotation.y,
		"door_open": bool(door.get("is_open")),
		"player_needs": player_needs.duplicate(true),
		"player_money": player_money,
		"work_shift_active": work_shift_active,
		"work_shift_minutes": work_shift_minutes,
		"completed_shifts": completed_shifts
	}
	var temporary_path: String = save_path + ".pending"
	var temporary_file := FileAccess.open(temporary_path, FileAccess.WRITE)
	if temporary_file == null:
		_show_message("Salvataggio non riuscito: " + error_string(FileAccess.get_open_error()))
		return false
	temporary_file.store_string(JSON.stringify(data))
	temporary_file.flush()
	var write_error: Error = temporary_file.get_error()
	temporary_file.close()
	if write_error != OK:
		DirAccess.remove_absolute(ProjectSettings.globalize_path(temporary_path))
		return false
	var rename_error: Error = DirAccess.rename_absolute(ProjectSettings.globalize_path(temporary_path), ProjectSettings.globalize_path(save_path))
	if rename_error != OK:
		DirAccess.remove_absolute(ProjectSettings.globalize_path(temporary_path))
		_show_message("Salvataggio incompleto: " + error_string(rename_error))
		return false
	_show_message("Partita salvata offline.")
	return true


func load_game(slot_id: String = "slot-1") -> bool:
	if _host_save_path(slot_id).is_empty():
		return false
	if _simulation_is_connected():
		var response: Dictionary = await simulation_client.call("request", "load_slot", {"slot_id": slot_id})
		if bool(response.get("ok", false)):
			var state: Variant = response.get("result", {}).get("presentation_state", {})
			if not _validate_presentation_state(state):
				var legacy: Dictionary = _read_legacy_host_save(slot_id)
				if not bool(legacy.get("valid", false)):
					_show_message("Salvataggio kernel privo di stato visivo migrabile.")
					return false
				state = legacy["presentation_state"]
				var migrated: Dictionary = await simulation_client.call("request", "save_slot", {"slot_id": slot_id, "presentation_state": state})
				if not bool(migrated.get("ok", false)):
					return false
			_apply_presentation_state(state)
			_remove_legacy_host_save(slot_id)
			_set_npc_population_simulation_client()
			await npc.call("refresh_kernel_status")
			await _refresh_npc_population_state()
			await refresh_player_status_from_kernel()
			return true
		if str(response.get("error", {}).get("code", "")) != "not_found":
			_show_message("Caricamento kernel non riuscito: " + str(response.get("error", {}).get("message", "errore")))
			return false
		var missing_kernel_legacy: Dictionary = _read_legacy_host_save(slot_id)
		if not bool(missing_kernel_legacy.get("valid", false)):
			_show_message("Nessun salvataggio valido trovato.")
			return false
		var import_state: Dictionary = missing_kernel_legacy["presentation_state"]
		var import_response: Dictionary = await simulation_client.call("request", "save_slot", {
			"slot_id": slot_id, "presentation_state": import_state
		})
		if not bool(import_response.get("ok", false)):
			_show_message("Migrazione legacy non completata: " + str(import_response.get("error", {}).get("message", "errore")))
			return false
		_apply_presentation_state(import_state)
		_remove_legacy_host_save(slot_id)
		await refresh_player_status_from_kernel()
		_show_message("Salvataggio legacy migrato nel record kernel atomico.")
		return true
	var legacy_slot: Dictionary = _read_legacy_host_save(slot_id)
	if not bool(legacy_slot.get("valid", false)):
		_show_message("Nessun salvataggio valido trovato.")
		return false
	_apply_presentation_state(legacy_slot["presentation_state"])
	var data: Dictionary = legacy_slot["data"]
	_restore_player_needs(data.get("player_needs", {}), data.get("player_money", 50), data.get("work_shift_active", false), data.get("work_shift_minutes", 0), data.get("completed_shifts", 0))
	return true


func _capture_presentation_state() -> Dictionary:
	var position: Vector3 = player.global_position
	return {"schema_version": 1, "player": {"person_id": PLAYER_PERSON_ID, "position": [position.x, position.y, position.z], "yaw": player.rotation.y}, "world_objects": {"main-door": {"is_open": bool(door.get("is_open"))}}}


func _validate_presentation_state(value: Variant) -> bool:
	if typeof(value) != TYPE_DICTIONARY:
		return false
	var state: Dictionary = value
	var schema_version: Variant = state.get("schema_version")
	if not _is_json_integer(schema_version) or int(schema_version) != 1:
		return false
	var person: Variant = state.get("player")
	if typeof(person) != TYPE_DICTIONARY or str(person.get("person_id", "")) != PLAYER_PERSON_ID:
		return false
	var position: Variant = person.get("position")
	if typeof(position) != TYPE_ARRAY or position.size() != 3:
		return false
	for component in position:
		if not _is_finite_json_number(component):
			return false
	if not _is_finite_json_number(person.get("yaw")):
		return false
	var objects: Variant = state.get("world_objects")
	return typeof(objects) == TYPE_DICTIONARY and typeof(objects.get("main-door")) == TYPE_DICTIONARY and typeof(objects["main-door"].get("is_open")) == TYPE_BOOL


func _apply_presentation_state(value: Variant) -> bool:
	if not _validate_presentation_state(value):
		return false
	var state: Dictionary = value
	var person: Dictionary = state["player"]
	var position: Array = person["position"]
	player.global_position = Vector3(float(position[0]), float(position[1]), float(position[2]))
	player.rotation.y = float(person["yaw"])
	door.call("set_open", bool(state["world_objects"]["main-door"]["is_open"]), false)
	return true


func _read_legacy_host_save(slot_id: String) -> Dictionary:
	var path: String = _host_save_path(slot_id)
	if path.is_empty() or not FileAccess.file_exists(path):
		return {"found": false, "valid": false}
	var file := FileAccess.open(path, FileAccess.READ)
	if file == null:
		return {"found": true, "valid": false}
	var parsed: Variant = JSON.parse_string(file.get_as_text())
	file.close()
	if typeof(parsed) != TYPE_DICTIONARY:
		return {"found": true, "valid": false}
	var data: Dictionary = parsed
	var position: Variant = data.get("player_position")
	if not _is_json_integer(data.get("schema_version")) or int(data["schema_version"]) != SAVE_SCHEMA_VERSION or typeof(position) != TYPE_ARRAY or position.size() != 3 or not _is_finite_json_number(data.get("player_yaw")) or typeof(data.get("door_open")) != TYPE_BOOL:
		return {"found": true, "valid": false}
	for component in position:
		if not _is_finite_json_number(component):
			return {"found": true, "valid": false}
	var presentation := {"schema_version": 1, "player": {"person_id": PLAYER_PERSON_ID, "position": position.duplicate(true), "yaw": float(data["player_yaw"])}, "world_objects": {"main-door": {"is_open": bool(data["door_open"])}}}
	return {"found": true, "valid": _validate_presentation_state(presentation), "data": data, "presentation_state": presentation}


func _simulation_is_connected() -> bool:
	return simulation_client != null and is_instance_valid(simulation_client) and bool(simulation_client.call("is_connected_to_sidecar"))


func _is_finite_json_number(value: Variant) -> bool:
	return (typeof(value) == TYPE_INT or typeof(value) == TYPE_FLOAT) and is_finite(float(value))


func _remove_legacy_host_save(slot_id: String) -> void:
	var path: String = _host_save_path(slot_id)
	if path.is_empty():
		return
	for candidate in [path, path + ".pending"]:
		if FileAccess.file_exists(candidate):
			DirAccess.remove_absolute(ProjectSettings.globalize_path(candidate))


func _host_save_path(slot_id: String) -> String:
	if slot_id not in ["slot-1", "slot-2", "slot-3"]:
		return ""
	return SAVE_PATH_PREFIX + slot_id + ".json"


func _save_selected_slot(slot_id: String) -> void:
	await save_game(slot_id)


func _load_selected_slot(slot_id: String) -> void:
	await load_game(slot_id)


func _save_kernel_slot(slot_id: String = "slot-1") -> bool:
	if simulation_client == null or not bool(simulation_client.call("is_connected_to_sidecar")):
		return false
	var response: Dictionary = await simulation_client.call(
		"request", "save_slot",
		{"slot_id": slot_id, "presentation_state": _capture_presentation_state()}
	)
	if not bool(response.get("ok", false)):
		_show_message("Salvataggio simulazione non riuscito: " + str(response.get("error", {}).get("message", "errore sconosciuto")))
		return false
	_show_message("Mondo simulato salvato.")
	return true


func _load_kernel_slot(slot_id: String = "slot-1") -> bool:
	if simulation_client == null or not bool(simulation_client.call("is_connected_to_sidecar")):
		return false
	var response: Dictionary = await simulation_client.call(
		"request", "load_slot", {"slot_id": slot_id}
	)
	if not bool(response.get("ok", false)):
		_show_message("Caricamento mondo non riuscito: " + str(response.get("error", {}).get("message", "errore sconosciuto")))
		return false
	var presentation_state: Variant = response.get("result", {}).get("presentation_state", {})
	if not _apply_presentation_state(presentation_state):
		_show_message("Il record kernel non contiene uno stato di presentazione compatibile.")
		return false
	_set_npc_population_simulation_client()
	if npc != null:
		await npc.call("refresh_kernel_status")
	await _refresh_npc_population_state()
	await refresh_player_status_from_kernel()
	var recovery: String = str(response.get("result", {}).get("recovery", ""))
	if recovery == "backup":
		_show_message("Mondo ripristinato dal backup.")
	else:
		_show_message("Mondo simulato caricato.")
	return true


func _is_json_integer(value: Variant) -> bool:
	if typeof(value) != TYPE_INT and typeof(value) != TYPE_FLOAT:
		return false
	var number: float = float(value)
	return is_finite(number) and floorf(number) == number


func _show_message(value: String) -> void:
	if hud != null and is_instance_valid(hud):
		hud.call("show_message", value)

func _add_static_box(parent: Node, label: String, world_position: Vector3, box_size: Vector3, color: Color) -> StaticBody3D:
	var body := StaticBody3D.new()
	body.name = label
	body.position = world_position
	body.collision_layer = 1
	body.collision_mask = 1
	var mesh_instance := MeshInstance3D.new()
	var box_mesh := BoxMesh.new()
	box_mesh.size = box_size
	mesh_instance.mesh = box_mesh
	mesh_instance.material_override = _make_material(color)
	body.add_child(mesh_instance, true)
	var collision := CollisionShape3D.new()
	var shape := BoxShape3D.new()
	shape.size = box_size
	collision.shape = shape
	body.add_child(collision, true)
	parent.add_child(body, true)
	return body

func _add_interactable_box(label: String, world_position: Vector3, box_size: Vector3, color: Color, action_label: String, feedback: String, action: String = "") -> StaticBody3D:
	var body := _add_static_box(self, label, world_position, box_size, color)
	body.set_script(INTERACTABLE_SCRIPT)
	body.set("interaction_label", action_label)
	body.set("interaction_feedback", feedback)
	body.set("interaction_action", action)
	return body


func _make_material(color: Color) -> StandardMaterial3D:
	var material := StandardMaterial3D.new()
	material.albedo_color = color
	material.roughness = 0.84
	return material

func _add_tree(tree_position: Vector3) -> void:
	_add_static_box(self, "TreeTrunk", tree_position + Vector3(0.0, 1.1, 0.0), Vector3(0.42, 2.2, 0.42), Color(0.29, 0.2, 0.13))
	var crown := MeshInstance3D.new()
	var sphere := SphereMesh.new()
	sphere.radius = 1.55
	sphere.height = 3.1
	crown.mesh = sphere
	crown.position = tree_position + Vector3(0.0, 3.1, 0.0)
	crown.material_override = _make_material(Color(0.22, 0.39, 0.25))
	add_child(crown, true)

func _add_bench(bench_position: Vector3) -> void:
	_add_static_box(self, "BenchSeat", bench_position, Vector3(2.2, 0.18, 0.55), Color(0.37, 0.25, 0.16))
	_add_static_box(self, "BenchBack", bench_position + Vector3(0.0, 0.62, -0.22), Vector3(2.2, 1.0, 0.16), Color(0.37, 0.25, 0.16))
	_add_static_box(self, "BenchLegA", bench_position + Vector3(-0.82, -0.28, 0.0), Vector3(0.15, 0.55, 0.4), Color(0.22, 0.24, 0.26))
	_add_static_box(self, "BenchLegB", bench_position + Vector3(0.82, -0.28, 0.0), Vector3(0.15, 0.55, 0.4), Color(0.22, 0.24, 0.26))

func _add_lamp(lamp_position: Vector3) -> void:
	_add_static_box(self, "StreetLampPost", lamp_position + Vector3(0.0, 2.2, 0.0), Vector3(0.12, 4.4, 0.12), Color(0.18, 0.2, 0.22))
	_add_static_box(self, "StreetLampHead", lamp_position + Vector3(0.0, 4.45, 0.0), Vector3(0.65, 0.18, 0.35), Color(0.85, 0.78, 0.56))
	var lamp_light := OmniLight3D.new()
	lamp_light.name = "StreetLampGlow"
	lamp_light.position = lamp_position + Vector3(0.0, 4.15, 0.0)
	lamp_light.light_color = Color(1.0, 0.76, 0.48)
	lamp_light.light_energy = 0.0
	lamp_light.omni_range = 9.0
	lamp_light.shadow_enabled = false
	lamp_light.visible = false
	add_child(lamp_light, true)
	_street_lights.append(lamp_light)
