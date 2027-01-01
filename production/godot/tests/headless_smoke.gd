extends SceneTree

const BRIDGE_CLIENT_SCRIPT = preload("res://scripts/simulation_bridge_client.gd")
const PLAYER_PERSON_ID: String = "player-protagonist"

func _initialize() -> void:
	call_deferred("_run")

func _run() -> void:
	var packed_scene := load("res://scenes/main.tscn") as PackedScene
	if packed_scene == null:
		_fail("Impossibile caricare scenes/main.tscn.")
		return
	var game := packed_scene.instantiate()
	root.add_child(game)
	await process_frame
	await physics_frame
	var player := game.get("player") as CharacterBody3D
	var npc := game.get("npc") as CharacterBody3D
	var door := game.get("door") as StaticBody3D
	var hud := game.get("hud") as Node
	if player == null or npc == null or door == null or hud == null:
		_fail("Bootstrap gameplay incompleto: player, NPC, porta o HUD assente.")
		return
	var humanoid := player.get_node_or_null("Humanoid") as Node3D
	var animation_player := player.get_node_or_null("Humanoid/CharacterAnimationPlayer") as AnimationPlayer
	if humanoid == null or animation_player == null:
		_fail("Player: personaggio umanoide o AnimationPlayer mancante.")
		return
	var character_animations := animation_player.get_animation_library("")
	for animation_name in ["idle", "walk", "run", "jump"]:
		if not character_animations.has_animation(animation_name):
			_fail("Player: animazione " + animation_name + " mancante.")
			return
		var character_animation := character_animations.get_animation(animation_name)
		if character_animation.get_track_count() < 4:
			_fail("Player: animazione " + animation_name + " senza movimento arti.")
			return
	if humanoid.get_node_or_null("Torso") == null or humanoid.get_node_or_null("Head") == null:
		_fail("Player: silhouette umanoide incompleta.")
		return
	var luca_model := npc.get_node_or_null("Humanoid") as Node3D
	var luca_animation_player := npc.get_node_or_null("Humanoid/CharacterAnimationPlayer") as AnimationPlayer
	if luca_model == null or luca_animation_player == null:
		_fail("Luca: modello umanoide o AnimationPlayer mancante.")
		return
	for animation_name in ["idle", "walk", "run"]:
		if not luca_animation_player.get_animation_library("").has_animation(animation_name):
			_fail("Luca: animazione " + animation_name + " mancante.")
			return
		if luca_animation_player.get_animation_library("").get_animation(animation_name).get_track_count() < 4:
			_fail("Luca: animazione " + animation_name + " senza movimento arti.")
			return
	if luca_model.get_node_or_null("Torso") == null or luca_model.get_node_or_null("Head") == null or luca_model.get_node_or_null("WorkBadge") == null:
		_fail("Luca: silhouette umana o badge identificativo incompleto.")
		return
	var facade_window_count: int = _count_named_prefix(game, "FacadeWindowGlass", "MeshInstance3D")
	var plaza_landmark := game.get_node_or_null("PlazaLandmarkColumn") as MeshInstance3D
	var park_sign := game.get_node_or_null("ParkSign") as MeshInstance3D
	if facade_window_count < 20 or plaza_landmark == null or park_sign == null:
		_fail("Distretto: facciate modulari, landmark o segnaletica mancanti (finestre=%d, landmark=%s, segnale=%s)." % [facade_window_count, str(plaza_landmark != null), str(park_sign != null)])
		return
	if _count_named_prefix(game, "ParkShrubLeaf", "MeshInstance3D") < 9:
		_fail("Distretto: vegetazione bassa e arbusti del parco mancanti.")
		return
	if _count_named_prefix(game, "FlowerBloom", "MeshInstance3D") < 10:
		_fail("Distretto: aiuole fiorite non presenti.")
		return
	if _count_named_prefix(game, "StreetLampGlow", "OmniLight3D") != 4:
		_fail("Illuminazione distretto: le quattro luci stradali non sono state create.")
		return
	game.call("set_world_time", "2026-05-04T22:00:00+00:00")
	var sun_light := game.get("_sun_light") as DirectionalLight3D
	var street_lights: Array = game.get("_street_lights")
	if sun_light == null or sun_light.light_energy > 0.1 or street_lights.is_empty() or (street_lights[0] as OmniLight3D).light_energy < 1.0:
		_fail("Illuminazione notte: il sole non cala o i lampioni non si accendono.")
		return
	game.call("set_world_time", "2026-05-04T12:00:00+00:00")
	if sun_light.light_energy < 1.0 or (street_lights[0] as OmniLight3D).light_energy > 0.1:
		_fail("Illuminazione giorno: il sole non si riattiva o i lampioni restano accesi.")
		return
	var home_roof := game.get_node_or_null("HomeRoof") as StaticBody3D
	var home_window := game.get_node_or_null("HomeWindowGlass") as MeshInstance3D
	var home_porch := game.get_node_or_null("HomePorchCanopy") as MeshInstance3D
	var bedroom_blanket := game.get_node_or_null("BedroomBlanket") as MeshInstance3D
	if home_roof == null or home_window == null or home_porch == null or bedroom_blanket == null:
		_fail("Casa giocabile: copertura, facciata, portico o dettagli interni mancanti.")
		return
	var hud_root: Control = hud.get_node("HUDRoot") as Control
	hud.call("_build_touch_controls", hud_root)
	var sprint_button: Button = hud.get_node_or_null("HUDRoot/TouchActions/TouchSprint") as Button
	var movement_pad: GridContainer = hud.get_node_or_null("HUDRoot/TouchMovementPad") as GridContainer
	if sprint_button == null or movement_pad == null or movement_pad.columns != 3:
		_fail("Layout mobile: pad direzionale o pulsante corsa mancante.")
		return
	var move_forward_button := hud.get_node_or_null("HUDRoot/TouchMovementPad/TouchMoveForward") as Button
	var move_left_button := hud.get_node_or_null("HUDRoot/TouchMovementPad/TouchMoveLeft") as Button
	var move_back_button := hud.get_node_or_null("HUDRoot/TouchMovementPad/TouchMoveBack") as Button
	var move_right_button := hud.get_node_or_null("HUDRoot/TouchMovementPad/TouchMoveRight") as Button
	if move_forward_button == null or move_left_button == null or move_back_button == null or move_right_button == null:
		_fail("Layout mobile: uno o più comandi direzionali non sono stati creati.")
		return
	if movement_pad.mouse_filter != Control.MOUSE_FILTER_STOP or sprint_button.mouse_filter != Control.MOUSE_FILTER_STOP:
		_fail("Layout mobile: i controlli touch non ricevono gli eventi di input.")
		return
	var status_panel := hud.get_node_or_null("HUDRoot/StatusPanel") as PanelContainer
	if status_panel == null:
		_fail("HUD: pannello stato assente.")
		return
	var status_style := status_panel.get_theme_stylebox("panel") as StyleBoxFlat
	if status_style == null or status_style.bg_color.a < 0.8:
		_fail("HUD: pannello informativo ad alto contrasto mancante o troppo trasparente.")
		return
	if status_panel.anchor_left != 0.0 or status_panel.anchor_top != 0.0 or status_panel.anchor_right != 0.0 or status_panel.anchor_bottom != 0.0:
		_fail("HUD: il pannello stato deve avere ancoraggi top-left espliciti.")
		return
	if status_panel.size.y > 200.0:
		_fail("HUD: altezza=%.1f, minimo=%.1f, parent=%.1f, viewport=%s, anchors=(%.2f,%.2f), offsets=(%.1f,%.1f)." % [status_panel.size.y, status_panel.get_combined_minimum_size().y, status_panel.get_parent_control().size.y, str(hud.get_viewport().get_visible_rect().size), status_panel.anchor_top, status_panel.anchor_bottom, status_panel.offset_top, status_panel.offset_bottom])
		return
	var sprint_style := sprint_button.get_theme_stylebox("normal") as StyleBoxFlat
	if sprint_style == null or sprint_style.bg_color.a < 0.8:
		_fail("HUD: pulsante touch privo di fondo ad alto contrasto.")
		return
	var prompt_panel := hud.get_node_or_null("HUDRoot/InteractionPromptPanel") as PanelContainer
	if prompt_panel == null or prompt_panel.anchor_bottom < 0.99:
		_fail("HUD: prompt di interazione non ancorato alla fascia inferiore.")
		return
	hud.call("set_prompt", "E · Parla con Luca")
	if not prompt_panel.visible:
		_fail("HUD: prompt di interazione non si mostra quando valorizzato.")
		return
	hud.call("set_prompt", "")
	var safe_insets: Vector4 = hud.call(
		"_map_safe_area_to_viewport",
		Rect2i(30, 48, 1020, 2256),
		Vector2i(1080, 2400),
		Vector2(360.0, 800.0)
	)
	if absf(safe_insets.x - 10.0) > 0.01 or absf(safe_insets.y - 16.0) > 0.01 or absf(safe_insets.z - 10.0) > 0.01 or absf(safe_insets.w - 32.0) > 0.01:
		_fail("HUD: conversione dei margini safe-area non corretta.")
		return
	hud.call("_layout_interface")
	await process_frame
	var viewport_size: Vector2 = hud.get_viewport().get_visible_rect().size
	var movement_rect: Rect2 = movement_pad.get_global_rect()
	if movement_rect.position.y < 0.0 or movement_rect.end.y > viewport_size.y + 1.0:
		_fail("Layout mobile: rect=%s viewport=%s root=%s anchors=(%.2f,%.2f)." % [str(movement_rect), str(viewport_size), str(hud_root.size), movement_pad.anchor_top, movement_pad.anchor_bottom])
		return
	if status_panel.global_position.y + status_panel.size.y >= viewport_size.y * 0.45:
		_fail("HUD: il pannello informativo invade la zona di gioco.")
		return
	hud.call("_press_action", &"move_forward")
	if not Input.is_action_pressed("move_forward"):
		_fail("Layout mobile: il pad non attiva il movimento in avanti.")
		return
	var movement_origin: Vector3 = player.global_position
	for frame_index in range(8):
		await physics_frame
	if player.global_position.distance_to(movement_origin) < 0.08:
		_fail("Gameplay mobile: il comando direzionale non sposta il personaggio.")
		return
	hud.call("_release_all_touch_actions")
	if Input.is_action_pressed("move_forward"):
		_fail("Layout mobile: il rilascio del pad non interrompe il movimento.")
		return
	hud.call("_press_action", &"sprint")
	if not Input.is_action_pressed("sprint"):
		_fail("Layout mobile: il pulsante CORRI non attiva l'azione sprint.")
		return
	hud.call("_release_all_touch_actions")
	if Input.is_action_pressed("sprint"):
		_fail("Layout mobile: focus-loss did not release sprint.")
		return
	if sprint_button.custom_minimum_size.x < 70.0 or sprint_button.custom_minimum_size.y < 38.0:
		_fail("Layout mobile: sprint touch target is too small.")
		return
	door.call("interact", player)
	if not bool(door.get("is_open")):
		_fail("Interazione porta non ha cambiato lo stato.")
		return
	var sofa := game.get_node_or_null("LivingRoomSofa") as StaticBody3D
	var bed := game.get_node_or_null("BedroomBed") as StaticBody3D
	var kitchen := game.get_node_or_null("KitchenCounter") as StaticBody3D
	var shower := game.get_node_or_null("BathroomShower") as StaticBody3D
	var job_board := game.get_node_or_null("DistrictJobBoard") as StaticBody3D
	if sofa == null or bed == null or kitchen == null or shower == null or job_board == null:
		_fail("Oggetti domestici interattivi mancanti.")
		return
	if str(sofa.call("get_interaction_label")) != "Rilassati sul divano":
		_fail("Etichetta interazione divano errata.")
		return
	var offline_hunger_before: float = float(game.get("player_needs").get("hunger", 0.0))
	game.call("_process", 2.0)
	if float(game.get("player_needs").get("hunger", 0.0)) >= offline_hunger_before:
		_fail("Modalità offline: il clock locale non fa avanzare i bisogni.")
		return
	var initial_money: int = int(game.get("player_money"))
	var initial_hunger: float = float(game.get("player_needs").get("hunger", 0.0))
	var meal_feedback: String = str(kitchen.call("interact", player))
	if not meal_feedback.contains("pasto") or int(game.get("player_money")) != initial_money - 5 or float(game.get("player_needs").get("hunger", 0.0)) <= initial_hunger:
		_fail("Cucina: il pasto non aggiorna fame e denaro.")
		return
	var initial_energy: float = float(game.get("player_needs").get("energy", 0.0))
	bed.call("interact", player)
	if float(game.get("player_needs").get("energy", 0.0)) <= initial_energy:
		_fail("Letto: il riposo non recupera energia.")
		return
	var initial_hygiene: float = float(game.get("player_needs").get("hygiene", 0.0))
	shower.call("interact", player)
	if float(game.get("player_needs").get("hygiene", 0.0)) <= initial_hygiene:
		_fail("Doccia: l'igiene non viene ripristinata.")
		return
	var initial_fun: float = float(game.get("player_needs").get("fun", 0.0))
	sofa.call("interact", player)
	if float(game.get("player_needs").get("fun", 0.0)) <= initial_fun:
		_fail("Divano: il relax non migliora il divertimento.")
		return
	var before_tick: float = float(game.get("player_needs").get("hunger", 0.0))
	game.call("_advance_player_needs", 30.0)
	if float(game.get("player_needs").get("hunger", 0.0)) >= before_tick:
		_fail("Bisogni: il trascorrere del tempo non aumenta la fame.")
		return
	var shift_money_before: int = int(game.get("player_money"))
	var shift_feedback: String = str(job_board.call("interact", player))
	if not shift_feedback.contains("Turno iniziato") or not bool(game.get("work_shift_active")):
		_fail("Bacheca lavoro: impossibile iniziare un turno.")
		return
	game.call("_advance_player_needs", 29.0)
	if int(game.get("player_money")) != shift_money_before or int(game.get("work_shift_minutes")) != 29:
		_fail("Turno lavoro: stipendio o avanzamento prematuro.")
		return
	game.call("_advance_player_needs", 1.0)
	if int(game.get("player_money")) != shift_money_before + 40 or bool(game.get("work_shift_active")) or int(game.get("completed_shifts")) != 1:
		_fail("Turno lavoro: completamento o pagamento dei 40 € non riuscito.")
		return
	var status_text: String = str(hud.call("get_player_status"))
	if not status_text.contains("€") or not status_text.contains("F ") or not status_text.contains("Turni 1"):
		_fail("HUD: stato economico, bisogni e turni del giocatore non sono visibili.")
		return
	var slot_one_position := Vector3(3.0, 0.25, 2.0)
	player.global_position = slot_one_position
	player.rotation.y = 0.65
	var slot_one_money: int = int(game.get("player_money"))
	var slot_one_needs: Dictionary = game.get("player_needs").duplicate(true)
	var slot_one_completed_shifts: int = int(game.get("completed_shifts"))
	door.call("set_open", true, false)
	if not bool(game.call("save_game", "slot-1")):
		_fail("Save round-trip: scrittura slot 1 non riuscita.")
		return

	var slot_two_position := Vector3(-4.0, 0.25, 7.0)
	player.global_position = slot_two_position
	player.rotation.y = -1.15
	game.set("player_money", 7)
	game.set("player_needs", {"hunger": 11.0, "energy": 12.0, "hygiene": 13.0, "fun": 14.0, "social": 15.0})
	game.set("work_shift_active", true)
	game.set("work_shift_minutes", 17)
	game.set("completed_shifts", 0)
	door.call("set_open", false, false)
	npc.global_position = Vector3(5.0, 0.0, 5.0)
	if not bool(game.call("save_game", "slot-2")):
		_fail("Save round-trip: scrittura slot 2 non riuscita.")
		return

	player.global_position = Vector3(12.0, 0.25, -3.0)
	player.rotation.y = 2.4
	door.call("set_open", true, false)
	npc.global_position = Vector3(12.0, 0.0, 12.0)
	if not bool(game.call("load_game", "slot-1")):
		var message_label := hud.get("_message_label") as Label
		var diagnostic := message_label.text if message_label != null else "messaggio HUD non disponibile"
		_fail("Save round-trip: caricamento slot 1 non riuscito. " + diagnostic)
		return
	if player.global_position.distance_to(slot_one_position) > 0.001 or absf(player.rotation.y - 0.65) > 0.001:
		_fail("Save round-trip: slot 1 non ha ripristinato posizione e rotazione indipendenti.")
		return
	if not bool(door.get("is_open")) or npc.global_position.distance_to(Vector3(12.0, 0.0, 12.0)) > 0.001:
		_fail("Save round-trip: lo stato host ha sovrascritto la posizione NPC non autorevole.")
		return
	if int(game.get("player_money")) != slot_one_money:
		_fail("Save round-trip: il denaro dello slot 1 non è stato ripristinato.")
		return
	for need_name in slot_one_needs:
		if absf(float(game.get("player_needs").get(need_name, -1.0)) - float(slot_one_needs[need_name])) > 0.001:
			_fail("Save round-trip: bisogno " + str(need_name) + " dello slot 1 non ripristinato.")
			return
	if bool(game.get("work_shift_active")) or int(game.get("completed_shifts")) != slot_one_completed_shifts:
		_fail("Save round-trip: storico turni slot 1 non ripristinato.")
		return

	if not bool(game.call("load_game", "slot-2")):
		_fail("Save round-trip: caricamento slot 2 non riuscito.")
		return
	if player.global_position.distance_to(slot_two_position) > 0.001 or absf(player.rotation.y + 1.15) > 0.001:
		_fail("Save round-trip: slot 2 non ha ripristinato posizione e rotazione indipendenti.")
		return
	if bool(door.get("is_open")) or npc.global_position.distance_to(Vector3(12.0, 0.0, 12.0)) > 0.001:
		_fail("Save round-trip: slot 2 ha sovrascritto la posizione NPC non autorevole.")
		return
	if int(game.get("player_money")) != 7 or absf(float(game.get("player_needs").get("hunger", 0.0)) - 11.0) > 0.001:
		_fail("Save round-trip: slot 2 non ha ripristinato il proprio stato economico e i bisogni.")
		return
	if not bool(game.get("work_shift_active")) or int(game.get("work_shift_minutes")) != 17 or int(game.get("completed_shifts")) != 0:
		_fail("Save round-trip: turno in corso slot 2 non ripristinato.")
		return
	if bool(game.call("save_game", "../outside")) or not str(game.call("_host_save_path", "../outside")).is_empty():
		_fail("SaveStore host: un ID slot non consentito è stato accettato.")
		return

	for slot_id in ["slot-1", "slot-2"]:
		var host_save_path: String = game.call("_host_save_path", slot_id)
		if FileAccess.file_exists(host_save_path):
			DirAccess.remove_absolute(ProjectSettings.globalize_path(host_save_path))
		if FileAccess.file_exists(host_save_path):
			_fail("Il test non ha ripulito il file di salvataggio host " + slot_id + ".")
			return
	var sidecar_smoke_ok: bool = await _run_sidecar_smoke()
	if not sidecar_smoke_ok:
		return
	game.queue_free()
	await process_frame
	print("GAMEPLAY SMOKE PASS: scene bootstrap, door/furniture interaction, local save/load and SimulationBridge sidecar round-trip.")
	quit(0)


func _run_sidecar_smoke() -> bool:
	var token: String = OS.get_environment("LIFE_SIM_SIDECAR_TOKEN")
	var port_text: String = OS.get_environment("LIFE_SIM_SIDECAR_PORT")
	if token.is_empty() and port_text.is_empty():
		print("SIMULATION SIDECAR SMOKE SKIPPED: no sidecar environment configured.")
		return true
	if token.is_empty() or port_text.is_empty():
		_fail("Configurazione sidecar incompleta nell'ambiente.")
		return false
	var port: int = int(port_text)
	var client = BRIDGE_CLIENT_SCRIPT.new()
	root.add_child(client)
	var connected: Dictionary = await client.connect_to_sidecar("127.0.0.1", port, token)
	if not bool(connected.get("ok", false)):
		_fail("Handshake SimulationBridge non riuscito: " + str(connected.get("error", {})))
		client.queue_free()
		return false

	var player_before: Dictionary = await client.request("read_person", {"person_id": PLAYER_PERSON_ID})
	if not bool(player_before.get("ok", false)):
		_fail("Il protagonista non esiste come Person kernel-authoritative.")
		client.queue_free()
		return false
	var player_model: Dictionary = player_before.get("result", {})
	if not player_model.has("inventory_items") or int(player_model.get("carried_weight_grams", -1)) != 0:
		_fail("Read model inventario kernel: elenco o peso trasportato iniziale mancante.")
		client.queue_free()
		return false
	if str(player_model.get("person_id", "")) != PLAYER_PERSON_ID or str(player_model.get("location_id", "")) != "node-residence-a":
		_fail("Identità o posizione iniziale del protagonista non coerente nel kernel.")
		client.queue_free()
		return false

	var game_scene: Node = root.get_child(0)
	var storage_error_cases := [
		{"action": "store_product", "error": "storage container capacity would be exceeded", "expected": "contenitore pieno"},
		{"action": "take_product", "error": "person carry capacity would be exceeded", "expected": "zaino al limite"},
		{"action": "store_product", "error": "person does not own enough of this product", "expected": "quantità richiesta"},
		{"action": "take_product", "error": "container does not hold enough of this product", "expected": "quantità richiesta"},
		{"action": "store_product", "error": "person does not have access to this container", "expected": "permessi"},
		{"action": "take_product", "error": "person must be at the container building", "expected": "edificio"},
	]
	for error_case in storage_error_cases:
		var translated_error: String = str(game_scene.call(
			"_storage_transfer_failure_message",
			str(error_case.get("action", "")),
			str(error_case.get("error", ""))
		))
		if not translated_error.to_lower().contains(str(error_case.get("expected", ""))) or translated_error.to_lower().contains("capacity") or translated_error.to_lower().contains("person does not"):
			_fail("La HUD non traduce correttamente un rifiuto kernel del trasferimento storage: " + translated_error)
			client.queue_free()
			return false
	var unknown_storage_error: String = str(game_scene.call(
		"_storage_transfer_failure_message", "store_product", "unmapped kernel error"
	))
	if not unknown_storage_error.to_lower().contains("controlla posizione") or unknown_storage_error.to_lower().contains("unmapped kernel"):
		_fail("Un errore storage non riconosciuto è stato esposto come testo tecnico.")
		client.queue_free()
		return false
	var storage_guidance_hud: Node = game_scene.get("hud") as Node
	storage_guidance_hud.call("set_player_inventory", [], 1250, 5000)
	var storage_bag_capacity_label: Label = game_scene.get_node_or_null("GameHUD/HUDRoot/InventoryPanel/InventoryStack/InventorySummary") as Label
	if storage_bag_capacity_label == null or not storage_bag_capacity_label.text.contains("liberi 3.75 kg"):
		_fail("Il riepilogo dello zaino non espone correttamente il peso residuo.")
		client.queue_free()
		return false
	storage_guidance_hud.call("set_storage_container_contents", {
		"name": "Deposito di prova", "stored_weight_grams": 500, "capacity_grams": 2000,
		"access_level": "private", "items": []
	})
	var storage_container_capacity_label: Label = game_scene.get_node_or_null("GameHUD/HUDRoot/InventoryPanel/InventoryStack/StorageSummary") as Label
	if storage_container_capacity_label == null or not storage_container_capacity_label.text.contains("liberi 1.50 kg") or not storage_container_capacity_label.text.contains("privato"):
		_fail("Il riepilogo del contenitore non espone spazio residuo e permessi in italiano.")
		client.queue_free()
		return false
	var storage_quantity_control: SpinBox = game_scene.get_node_or_null("GameHUD/HUDRoot/InventoryPanel/InventoryStack/StorageControls/StorageQuantity") as SpinBox
	if storage_quantity_control == null:
		_fail("Il selettore Qtà per i trasferimenti storage non è disponibile nella HUD.")
		client.queue_free()
		return false
	storage_quantity_control.value = 4
	var clamped_storage_quantity: int = int(game_scene.get("hud").call("_selected_transfer_quantity", 2))
	storage_quantity_control.value = 1
	var single_storage_quantity: int = int(game_scene.get("hud").call("_selected_transfer_quantity", 2))
	if clamped_storage_quantity != 2 or single_storage_quantity != 1:
		_fail("La quantità storage selezionata non viene limitata agli esemplari disponibili.")
		client.queue_free()
		return false
	var previous_storage_client: Node = client
	var fake_storage_transport: Node = preload("res://tests/fake_storage_transport.gd").new() as Node
	game_scene.add_child(fake_storage_transport)
	game_scene.set("simulation_client", fake_storage_transport)
	var first_storage_retry: bool = await game_scene.call(
		"_transfer_storage_product", "store_product", "container-player-pantry", "product-apples", 2
	)
	var first_storage_attempts: Array = fake_storage_transport.get("dispatch_attempts")
	if first_storage_retry or first_storage_attempts.size() != 1:
		_fail("Il primo trasferimento storage non ha conservato correttamente un esito di trasporto incerto.")
		client.queue_free()
		return false
	var first_storage_command_id: String = str(first_storage_attempts[0].get("command_id", ""))
	var different_storage_retry: bool = await game_scene.call(
		"_transfer_storage_product", "take_product", "container-player-pantry", "product-apples", 1
	)
	var attempts_after_blocked_operation: Array = fake_storage_transport.get("dispatch_attempts")
	if different_storage_retry or attempts_after_blocked_operation.size() != 1:
		_fail("Un secondo trasferimento diverso è stato consentito mentre il primo ha un esito incerto.")
		client.queue_free()
		return false
	var second_storage_retry: bool = await game_scene.call(
		"_transfer_storage_product", "store_product", "container-player-pantry", "product-apples", 2
	)
	var second_storage_attempts: Array = fake_storage_transport.get("dispatch_attempts")
	if second_storage_retry or second_storage_attempts.size() != 2 or str(second_storage_attempts[1].get("command_id", "")) != first_storage_command_id:
		_fail("Il retry storage dopo una risposta persa ha cambiato command_id e potrebbe duplicare il trasferimento.")
		client.queue_free()
		return false
	if str(second_storage_attempts[1].get("action", "")) != "store_product" or str(second_storage_attempts[1].get("target_id", "")) != "container-player-pantry" or str(second_storage_attempts[1].get("arguments", {}).get("product_id", "")) != "product-apples" or int(second_storage_attempts[1].get("arguments", {}).get("quantity", 0)) != 2:
		_fail("Il retry ha alterato il payload originale del trasferimento pendente.")
		client.queue_free()
		return false
	var third_storage_retry: bool = await game_scene.call(
		"_transfer_storage_product", "store_product", "container-player-pantry", "product-apples", 2
	)
	var third_storage_attempts: Array = fake_storage_transport.get("dispatch_attempts")
	if third_storage_retry or third_storage_attempts.size() != 3 or str(third_storage_attempts[2].get("command_id", "")) != first_storage_command_id:
		_fail("Il receipt di rifiuto non è stato associato al command_id pendente.")
		client.queue_free()
		return false
	var post_receipt_retry: bool = await game_scene.call(
		"_transfer_storage_product", "store_product", "container-player-pantry", "product-apples", 2
	)
	var final_storage_attempts: Array = fake_storage_transport.get("dispatch_attempts")
	if post_receipt_retry or final_storage_attempts.size() != 4 or str(final_storage_attempts[3].get("command_id", "")) == first_storage_command_id:
		_fail("Dopo un receipt definitivo, il trasferimento successivo non ha ricevuto un nuovo command_id.")
		client.queue_free()
		return false
	game_scene.set("simulation_client", previous_storage_client)
	fake_storage_transport.queue_free()
	game_scene.call("_set_npc_population_simulation_client")
	var clock_read_ok: bool = await game_scene.call("_refresh_kernel_clock_display")
	if not clock_read_ok:
		_fail("La guida della giornata non può usare l'orologio kernel.")
		client.queue_free()
		return false
	await game_scene.call("_refresh_npc_population_state")
	var player_status_ok: bool = await game_scene.call("refresh_player_status_from_kernel")
	var day_guidance_panel: Control = game_scene.get_node_or_null("GameHUD/HUDRoot/DayGuidancePanel") as Control
	var day_guidance_label: Label = game_scene.get_node_or_null("GameHUD/HUDRoot/DayGuidancePanel/DayGuidanceStack/DayGuidanceText") as Label
	if not player_status_ok or day_guidance_panel == null or not day_guidance_panel.visible or day_guidance_label == null or day_guidance_label.text.is_empty():
		_fail("La HUD non mostra uno spunto giornaliero derivato dai read model kernel.")
		client.queue_free()
		return false
	var activity_guidance: String = str(game_scene.call("_build_day_guidance", {
		"location_id": "node-residence-a", "needs": {}, "active_work_tasks": []
	}, {"selected": {"available": true, "activity_id": "shower", "duration_minutes": 15}}))
	if not activity_guidance.to_lower().contains("doccia") or not activity_guidance.to_lower().contains("facoltativo"):
		_fail("La guida giornaliera non presenta l'attività disponibile come suggerimento facoltativo.")
		client.queue_free()
		return false
	var work_guidance: String = str(game_scene.call("_build_day_guidance", {
		"location_id": "node-residence-a", "needs": {},
		"active_work_tasks": [{"status": "in_progress", "planned_minutes": 60, "elapsed_minutes": 15}]
	}, {}))
	if not work_guidance.to_lower().contains("market") or not work_guidance.to_lower().contains("turno"):
		_fail("La guida giornaliera non aiuta a riprendere un turno di lavoro esistente.")
		client.queue_free()
		return false
	var social_guidance: String = str(game_scene.call("_build_day_guidance", {
		"location_id": "node-market", "needs": {"social": 70}, "active_work_tasks": []
	}, {}))
	if not social_guidance.to_lower().contains("socialità") or not social_guidance.to_lower().contains("residente"):
		_fail("La guida giornaliera non offre uno spunto contestuale per la socialità.")
		client.queue_free()
		return false
	var previous_guidance_clock: String = str(game_scene.get("_last_kernel_clock_text"))
	game_scene.set("_last_kernel_clock_text", "2026-05-04T22:00:00+00:00")
	var evening_guidance: String = str(game_scene.call("_build_day_guidance", {
		"location_id": "node-market", "needs": {}, "active_work_tasks": []
	}, {}))
	game_scene.set("_last_kernel_clock_text", previous_guidance_clock)
	if not evening_guidance.to_lower().contains("sera") or not evening_guidance.to_lower().contains("casa"):
		_fail("La guida giornaliera non riconosce il contesto serale.")
		client.queue_free()
		return false
	var kernel_npc: Node = game_scene.get_node_or_null("Luca_NPC")
	var ada_npc: Node = game_scene.get_node_or_null("Ada_NPC")
	var marta_npc: Node = game_scene.get_node_or_null("Marta_NPC")
	if kernel_npc == null or ada_npc == null or marta_npc == null:
		_fail("Il roster 3D non ha scoperto Luca, Ada e Marta dal read model kernel.")
		client.queue_free()
		return false
	var roster_snapshot: Dictionary = await client.request("read_snapshot")
	var roster_people: Dictionary = roster_snapshot.get("result", {}).get("people", {})
	var expected_resident_ids: Array[String] = []
	for resident_id_value in roster_people.keys():
		var resident_id: String = str(resident_id_value)
		if resident_id != PLAYER_PERSON_ID and str(roster_people[resident_id_value].get("location_id", "")) in [ "node-residence-a", "node-residence-b", "node-market", "node-workshop" ]:
			expected_resident_ids.append(resident_id)
	expected_resident_ids.sort()
	var discovered_resident_ids: Array[String] = []
	for resident_value in game_scene.get("_npc_population"):
		discovered_resident_ids.append(str(resident_value.get("person_id")))
	discovered_resident_ids.sort()
	if discovered_resident_ids != expected_resident_ids:
		_fail("Il roster Godot non corrisponde alle Person kernel nelle route node visualizzate: expected=%s actual=%s" % [str(expected_resident_ids), str(discovered_resident_ids)])
		client.queue_free()
		return false
	await game_scene.call("_refresh_npc_population_state")
	if game_scene.get("_npc_population").size() != expected_resident_ids.size():
		_fail("Il refresh ripetuto del roster crea duplicati o perde residenti.")
		client.queue_free()
		return false
	kernel_npc.call("set_simulation_client", client)
	if not bool(await ada_npc.call("refresh_kernel_person_state")) or not bool(await marta_npc.call("refresh_kernel_person_state")):
		_fail("I read model di Ada e Marta non sono stati applicati ai rispettivi NPC 3D.")
		client.queue_free()
		return false
	var ada_model: Dictionary = await client.request("read_person", {"person_id": "resident-ada"})
	var marta_model: Dictionary = await client.request("read_person", {"person_id": "resident-marta"})
	if not bool(ada_model.get("ok", false)) or not bool(marta_model.get("ok", false)) or str(ada_model.get("result", {}).get("name", "")) != "Ada" or str(marta_model.get("result", {}).get("name", "")) != "Marta":
		_fail("Le identità dei residenti 3D non corrispondono ai read model persistenti.")
		client.queue_free()
		return false
	var player_actor: Node3D = game_scene.get("player") as Node3D
	if player_actor == null:
		_fail("Attore del protagonista non disponibile per il test sociale.")
		client.queue_free()
		return false
	var dialogue_context_before: Dictionary = await client.request("read_social_context", {
		"actor_id": PLAYER_PERSON_ID, "target_id": "resident-luca", "channel": "in_person"
	})
	if not bool(dialogue_context_before.get("ok", false)) or not bool(dialogue_context_before.get("result", {}).get("co_located", false)):
		_fail("Il contesto sociale kernel non riconosce i due personaggi nello stesso luogo.")
		client.queue_free()
		return false
	var initial_social_context: Dictionary = dialogue_context_before.get("result", {})
	var familiarity_before: int = int(initial_social_context.get("actor_to_target", {}).get("familiarity", 0))
	var reciprocal_before: int = int(initial_social_context.get("target_to_actor", {}).get("familiarity", 0))
	var dialogue_opened: bool = await kernel_npc.call("open_social_dialogue", player_actor)
	var social_panel: Control = game_scene.get_node_or_null("GameHUD/HUDRoot/SocialDialoguePanel") as Control
	var social_history_label: Label = game_scene.get_node_or_null("GameHUD/HUDRoot/SocialDialoguePanel/SocialDialogueStack/SocialHistory") as Label
	var greet_button: Button = game_scene.get_node_or_null("GameHUD/HUDRoot/SocialDialoguePanel/SocialDialogueStack/SocialOptionsScroll/SocialOptions/SocialAction_greet") as Button
	if not dialogue_opened or social_panel == null or not social_panel.visible or social_history_label == null or social_history_label.text.is_empty() or greet_button == null or greet_button.disabled or not paused:
		_fail("Il pannello conversazione non espone una scelta saluto valida o non sospende il gameplay.")
		client.queue_free()
		return false
	greet_button.pressed.emit()
	var social_outcome: Label = game_scene.get_node_or_null("GameHUD/HUDRoot/SocialDialoguePanel/SocialDialogueStack/SocialDialogueOutcome") as Label
	if social_outcome == null:
		_fail("Il pannello conversazione non espone il feedback dell'esito.")
		client.queue_free()
		return false
	for wait_index in range(120):
		await process_frame
		if social_outcome.text.contains("Luca ha accolto"):
			break
	if not social_outcome.text.contains("Luca ha accolto"):
		_fail("Il comando sociale non ha prodotto un esito visibile entro il timeout dello smoke: " + social_outcome.text)
		client.queue_free()
		return false
	if not social_history_label.text.contains("Saluto") or not social_history_label.text.contains("esito positivo"):
		_fail("Il pannello sociale non mostra l’interazione registrata con il residente Luca.")
		client.queue_free()
		return false
	var dialogue_context_after: Dictionary = await client.request("read_social_context", {
		"actor_id": PLAYER_PERSON_ID, "target_id": "resident-luca", "channel": "in_person"
	})
	if not bool(dialogue_context_after.get("ok", false)):
		_fail("Il contesto relazionale non è leggibile dopo la scelta del giocatore.")
		client.queue_free()
		return false
	var updated_social_context: Dictionary = dialogue_context_after.get("result", {})
	if int(updated_social_context.get("actor_to_target", {}).get("familiarity", -1)) != familiarity_before + 2 or int(updated_social_context.get("target_to_actor", {}).get("familiarity", -1)) != reciprocal_before + 1:
		_fail("La scelta Saluta non ha prodotto le variazioni relazionali direzionali previste dal kernel.")
		client.queue_free()
		return false
	var relation_summary: Label = game_scene.get_node_or_null("GameHUD/HUDRoot/SocialDialoguePanel/SocialDialogueStack/SocialRelationships") as Label
	if social_outcome == null or not social_outcome.text.contains("Luca ha accolto") or relation_summary == null or not relation_summary.text.contains("Familiarità"):
		_fail("La HUD non mostra l'esito reale e il riepilogo delle relazioni.")
		client.queue_free()
		return false
	var close_dialogue: Button = game_scene.get_node_or_null("GameHUD/HUDRoot/SocialDialoguePanel/SocialDialogueStack/SocialDialogueClose") as Button
	if close_dialogue == null:
		_fail("Il dialogo non espone un'azione per terminarlo.")
		client.queue_free()
		return false
	close_dialogue.pressed.emit()
	if social_panel.visible or paused:
		_fail("La chiusura del dialogo non ripristina il gameplay.")
		client.queue_free()
		return false
	var ada_social_before: Dictionary = await client.request("read_social_context", {
		"actor_id": PLAYER_PERSON_ID, "target_id": "resident-ada", "channel": "in_person"
	})
	if not bool(ada_social_before.get("ok", false)) or not bool(ada_social_before.get("result", {}).get("co_located", false)):
		_fail("Il kernel non riconosce Ada e protagonista nello stesso luogo.")
		client.queue_free()
		return false
	var ada_opened: bool = await ada_npc.call("open_social_dialogue", player_actor)
	var ada_greet: Button = game_scene.get_node_or_null("GameHUD/HUDRoot/SocialDialoguePanel/SocialDialogueStack/SocialOptionsScroll/SocialOptions/SocialAction_greet") as Button
	if not ada_opened or ada_greet == null or ada_greet.disabled:
		_fail("Il dialogo contestuale con Ada non espone un saluto selezionabile.")
		client.queue_free()
		return false
	ada_greet.pressed.emit()
	for ada_frame in range(120):
		await process_frame
		if social_outcome.text.contains("Ada ha accolto"):
			break
	if not social_outcome.text.contains("Ada ha accolto"):
		_fail("Il comando sociale selezionato non è stato instradato verso Ada: " + social_outcome.text)
		client.queue_free()
		return false
	if not social_history_label.text.contains("Saluto") or not social_history_label.text.contains("esito positivo"):
		_fail("Il pannello sociale non mostra l’interazione registrata con la residente Ada.")
		client.queue_free()
		return false
	var ada_social_after: Dictionary = await client.request("read_social_context", {
		"actor_id": PLAYER_PERSON_ID, "target_id": "resident-ada", "channel": "in_person"
	})
	if not bool(ada_social_after.get("ok", false)) or int(ada_social_after.get("result", {}).get("actor_to_target", {}).get("familiarity", -1)) != int(ada_social_before.get("result", {}).get("actor_to_target", {}).get("familiarity", 0)) + 2:
		_fail("La relazione con Ada non riflette l'esito kernel della scelta del giocatore.")
		client.queue_free()
		return false
	close_dialogue.pressed.emit()
	if social_panel.visible or paused:
		_fail("La chiusura del dialogo con Ada non ripristina il gameplay.")
		client.queue_free()
		return false
	var marta_location_id: String = str(marta_model.get("result", {}).get("location_id", ""))
	if marta_location_id.is_empty() or str(marta_npc.call("get_kernel_location_id")) != marta_location_id:
		_fail("Il personaggio 3D di Marta non riflette la posizione corrente del read model kernel.")
		client.queue_free()
		return false
	var route_anchors: Dictionary = game_scene.get("_player_route_anchors")
	var marta_anchor_value: Variant = route_anchors.get(marta_location_id, marta_npc.global_position)
	var marta_anchor: Vector3 = marta_anchor_value
	player_actor.global_position = marta_anchor + Vector3(0.0, 0.25, 0.0)
	if not bool(await game_scene.call("sync_player_presence", player_actor.global_position)):
		_fail("Impossibile raggiungere il nodo di residenza di Marta per il dialogo contestuale.")
		client.queue_free()
		return false
	var marta_social_before: Dictionary = await client.request("read_social_context", {
		"actor_id": PLAYER_PERSON_ID, "target_id": "resident-marta", "channel": "in_person"
	})
	if not bool(marta_social_before.get("ok", false)) or not bool(marta_social_before.get("result", {}).get("co_located", false)):
		_fail("Il kernel non riconosce Marta e protagonista nello stesso luogo.")
		client.queue_free()
		return false
	var marta_opened: bool = await marta_npc.call("open_social_dialogue", player_actor)
	var marta_greet: Button = game_scene.get_node_or_null("GameHUD/HUDRoot/SocialDialoguePanel/SocialDialogueStack/SocialOptionsScroll/SocialOptions/SocialAction_greet") as Button
	if not marta_opened or marta_greet == null or marta_greet.disabled:
		_fail("Il dialogo contestuale con Marta non espone un saluto selezionabile.")
		client.queue_free()
		return false
	marta_greet.pressed.emit()
	for marta_frame in range(120):
		await process_frame
		if social_outcome.text.contains("Marta ha accolto"):
			break
	if not social_outcome.text.contains("Marta ha accolto"):
		_fail("Il comando sociale selezionato non è stato instradato verso Marta: " + social_outcome.text)
		client.queue_free()
		return false
	if not social_history_label.text.contains("Saluto") or not social_history_label.text.contains("esito positivo"):
		_fail("Il pannello sociale non mostra l’interazione registrata con la residente Marta.")
		client.queue_free()
		return false
	var marta_social_after: Dictionary = await client.request("read_social_context", {
		"actor_id": PLAYER_PERSON_ID, "target_id": "resident-marta", "channel": "in_person"
	})
	if not bool(marta_social_after.get("ok", false)) or int(marta_social_after.get("result", {}).get("actor_to_target", {}).get("familiarity", -1)) != int(marta_social_before.get("result", {}).get("actor_to_target", {}).get("familiarity", 0)) + 2:
		_fail("La relazione con Marta non riflette l'esito kernel della scelta del giocatore.")
		client.queue_free()
		return false
	close_dialogue.pressed.emit()
	if social_panel.visible or paused:
		_fail("La chiusura del dialogo con Marta non ripristina il gameplay.")
		client.queue_free()
		return false
	player_actor.global_position = Vector3(0.0, 0.25, 0.5)
	if not bool(await game_scene.call("sync_player_presence", player_actor.global_position)):
		_fail("Impossibile ripristinare la presenza del protagonista a casa dopo il test sociale.")
		client.queue_free()
		return false
	var needs_before: Dictionary = player_model.get("needs", {})
	var hygiene_before: int = int(needs_before.get("hygiene", 0))
	var energy_need_before: int = int(needs_before.get("energy", 0))
	var shower_clock_before: Dictionary = await client.request("read_clock")
	var shower_start_time: String = str(shower_clock_before.get("result", ""))
	var shower_ok: bool = await game_scene.call("dispatch_kernel_player_activity", "shower")
	if not shower_ok:
		_fail("L'attività doccia non ha prodotto una ricevuta kernel completata.")
		client.queue_free()
		return false
	var needs_after_response: Dictionary = await client.request("read_person", {"person_id": PLAYER_PERSON_ID})
	if not bool(needs_after_response.get("ok", false)):
		_fail("Lettura dei bisogni del protagonista dopo la doccia non riuscita.")
		client.queue_free()
		return false
	var player_after_shower: Dictionary = needs_after_response.get("result", {})
	var needs_after: Dictionary = player_after_shower.get("needs", {})
	var shower_clock_after: Dictionary = await client.request("read_clock")
	if _clock_delta_minutes(shower_start_time, str(shower_clock_after.get("result", ""))) != 15:
		_fail("La doccia non consuma i 15 minuti previsti sul clock autorevole.")
		client.queue_free()
		return false
	if int(needs_after.get("hygiene", -1)) != maxi(0, hygiene_before - 52):
		_fail("La doccia non ha aggiornato il bisogno hygiene nel kernel.")
		client.queue_free()
		return false
	if int(needs_after.get("energy", -1)) != energy_need_before:
		_fail("La doccia ha modificato in modo inatteso il bisogno energy.")
		client.queue_free()
		return false
	if int(player_after_shower.get("energy", -1)) != 100 - int(needs_after.get("energy", 0)):
		_fail("Il read model energia residua non corrisponde al bisogno energy.")
		client.queue_free()
		return false
	var sleep_clock_before: Dictionary = await client.request("read_clock")
	var sleep_start_time: String = str(sleep_clock_before.get("result", ""))
	var sleep_ok: bool = await game_scene.call("dispatch_kernel_player_activity", "sleep")
	if not sleep_ok:
		_fail("Il riposo non ha prodotto una ricevuta kernel completata.")
		client.queue_free()
		return false
	var after_sleep_response: Dictionary = await client.request("read_person", {"person_id": PLAYER_PERSON_ID})
	if not bool(after_sleep_response.get("ok", false)):
		_fail("Lettura dei bisogni dopo il riposo non riuscita.")
		client.queue_free()
		return false
	var after_sleep_needs: Dictionary = after_sleep_response.get("result", {}).get("needs", {})
	var sleep_clock_after: Dictionary = await client.request("read_clock")
	if _clock_delta_minutes(sleep_start_time, str(sleep_clock_after.get("result", ""))) != 480:
		_fail("Il riposo non avanza il clock autorevole di otto ore.")
		client.queue_free()
		return false
	if int(after_sleep_needs.get("energy", -1)) >= int(needs_after.get("energy", 0)) or int(after_sleep_needs.get("hunger", -1)) <= int(needs_after.get("hunger", 0)) or int(after_sleep_needs.get("hygiene", -1)) <= int(needs_after.get("hygiene", 0)):
		_fail("Il riposo non applica recupero energia e costi di fame/igiene durante il tempo trascorso.")
		client.queue_free()
		return false
	var relax_clock_before: Dictionary = await client.request("read_clock")
	var relax_start_time: String = str(relax_clock_before.get("result", ""))
	var relax_ok: bool = await game_scene.call("dispatch_kernel_player_activity", "relax")
	if not relax_ok:
		_fail("Il relax non ha prodotto una ricevuta kernel completata.")
		client.queue_free()
		return false
	var after_relax_response: Dictionary = await client.request("read_person", {"person_id": PLAYER_PERSON_ID})
	if not bool(after_relax_response.get("ok", false)):
		_fail("Lettura dei bisogni dopo il relax non riuscita.")
		client.queue_free()
		return false
	var after_relax_needs: Dictionary = after_relax_response.get("result", {}).get("needs", {})
	var relax_clock_after: Dictionary = await client.request("read_clock")
	if _clock_delta_minutes(relax_start_time, str(relax_clock_after.get("result", ""))) != 30:
		_fail("La pausa relax non consuma i 30 minuti previsti sul clock autorevole.")
		client.queue_free()
		return false
	if int(after_relax_needs.get("stress", -1)) != maxi(0, int(after_sleep_needs.get("stress", 0)) - 24) or int(after_relax_needs.get("social", -1)) != maxi(0, int(after_sleep_needs.get("social", 0)) - 8):
		_fail("Il relax non riduce stress e bisogno sociale considerando il tick orario.")
		client.queue_free()
		return false
		client.queue_free()
		return false
	var status_ok: bool = await game_scene.call("refresh_player_status_from_kernel")
	var player_status_label: Label = game_scene.get_node_or_null("GameHUD/HUDRoot/StatusPanel/StatusStack/PlayerStatus") as Label
	if not status_ok or player_status_label == null or not player_status_label.text.contains("Energia"):
		_fail("L'HUD non mostra il read model del protagonista letto dal kernel.")
		client.queue_free()
		return false
	var moved_to_market: bool = await game_scene.call("sync_player_presence", Vector3(-17.0, 0.25, -8.0))
	var market_presence: Dictionary = await client.request("read_person", {"person_id": PLAYER_PERSON_ID})
	if not moved_to_market or str(market_presence.get("result", {}).get("location_id", "")) != "node-market":
		_fail("La presenza del protagonista non segue il nodo di quartiere più vicino.")
		client.queue_free()
		return false
	await game_scene.call("refresh_player_status_from_kernel")
	var market_button: Button = game_scene.get_node_or_null("GameHUD/HUDRoot/ShopButton") as Button
	var market_panel: Control = game_scene.get_node_or_null("GameHUD/HUDRoot/ShopPanel") as Control
	if market_button == null or not market_button.visible or market_panel == null or market_panel.visible:
		_fail("Il pulsante Market non è disponibile contestualmente alla presenza al mercato.")
		client.queue_free()
		return false
	await game_scene.call("_open_shop")
	var market_status: Label = game_scene.get_node_or_null("GameHUD/HUDRoot/ShopPanel/ShopStack/ShopStatus") as Label
	var market_hud: Node = game_scene.get("hud") as Node
	var market_message_label: Label = market_hud.get("_message_label") as Label
	if not market_panel.visible or market_status == null or not market_status.text.contains("Groceries"):
		_fail("Market panel visible=%s status_exists=%s status=%s message=%s." % [str(market_panel.visible), str(market_status != null), market_status.text if market_status != null else "missing", str(market_message_label.text if market_message_label != null else "no message")])
		client.queue_free()
		return false
	var water_buy_button: Button = game_scene.get_node_or_null("GameHUD/HUDRoot/ShopPanel/ShopStack/ShopProductList/ShopProduct_product_water/ShopBuy_product_water") as Button
	if water_buy_button == null or water_buy_button.disabled:
		_fail("Il catalogo Market multi-prodotto non espone l'acquisto dell'acqua disponibile.")
		client.queue_free()
		return false
	var water_before: Dictionary = await client.request("read_person", {"person_id": PLAYER_PERSON_ID})
	var water_money_before: int = int(water_before.get("result", {}).get("money_cents", 0))
	await game_scene.call("_purchase_shop_product", "product-water")
	var water_after_buy: Dictionary = await client.request("read_person", {"person_id": PLAYER_PERSON_ID})
	var water_bought_person: Dictionary = water_after_buy.get("result", {})
	var inventory_hud: Node = game_scene.get_node_or_null("GameHUD")
	var inventory_button: Button = game_scene.get_node_or_null("GameHUD/HUDRoot/InventoryButton") as Button
	if inventory_hud == null or inventory_button == null or not inventory_button.visible:
		_fail("Inventario personale non accessibile dal HUD dopo la connessione kernel.")
		client.queue_free()
		return false
	inventory_hud.call("set_inventory_panel_visible", true)
	var water_inventory_row: Control = game_scene.get_node_or_null("GameHUD/HUDRoot/InventoryPanel/InventoryStack/InventoryScroll/InventoryItems/InventoryItem_product_water") as Control
	var water_inventory_use: Button = game_scene.get_node_or_null("GameHUD/HUDRoot/InventoryPanel/InventoryStack/InventoryScroll/InventoryItems/InventoryItem_product_water/InventoryUse_product_water") as Button
	var inventory_summary: Label = game_scene.get_node_or_null("GameHUD/HUDRoot/InventoryPanel/InventoryStack/InventorySummary") as Label
	if not bool(inventory_hud.get_node("HUDRoot/InventoryPanel").visible) or water_inventory_row == null or water_inventory_use == null or water_inventory_use.disabled or inventory_summary == null or not inventory_summary.text.contains("0.50 / 20.00 kg"):
		_fail("Inventario UI non mostra il prodotto e il peso kernel-authoritative dopo l'acquisto.")
		client.queue_free()
		return false
	if int(water_bought_person.get("money_cents", -1)) != water_money_before - 150 or int(water_bought_person.get("inventory", {}).get("product-water", 0)) != 1:
		_fail("Acquisto acqua non aggiorna saldo e inventario tramite il flusso gameplay.")
		client.queue_free()
		return false
	var water_consume_button: Button = game_scene.get_node_or_null("GameHUD/HUDRoot/ShopPanel/ShopStack/ShopProductList/ShopProduct_product_water/ShopConsume_product_water") as Button
	if water_consume_button == null or water_consume_button.disabled:
		_fail("L'azione di consumo acqua non si abilita dopo l'acquisto.")
		client.queue_free()
		return false
	var thirst_before_water: int = int(water_bought_person.get("needs", {}).get("thirst", 0))
	await game_scene.call("_consume_shop_product", "product-water")
	var water_after_consume: Dictionary = await client.request("read_person", {"person_id": PLAYER_PERSON_ID})
	var water_fed_person: Dictionary = water_after_consume.get("result", {})
	if int(water_fed_person.get("needs", {}).get("thirst", 100)) != maxi(0, thirst_before_water + 3 - 30) or int(water_fed_person.get("inventory", {}).get("product-water", -1)) != 0:
		_fail("Consumo acqua non aggiorna sete e inventario una sola volta.")
		client.queue_free()
		return false
	var apple_buy_button: Button = game_scene.get_node_or_null("GameHUD/HUDRoot/ShopPanel/ShopStack/ShopProductList/ShopProduct_product_apple/ShopBuy_product_apple") as Button
	if apple_buy_button == null or apple_buy_button.disabled:
		_fail("Il catalogo Market non espone l'acquisto della mela disponibile.")
		client.queue_free()
		return false
	var apple_before: Dictionary = await client.request("read_person", {"person_id": PLAYER_PERSON_ID})
	var apple_money_before: int = int(apple_before.get("result", {}).get("money_cents", 0))
	await game_scene.call("_purchase_shop_product", "product-apple")
	var apple_after_buy: Dictionary = await client.request("read_person", {"person_id": PLAYER_PERSON_ID})
	var apple_bought_person: Dictionary = apple_after_buy.get("result", {})
	if int(apple_bought_person.get("money_cents", -1)) != apple_money_before - 180 or int(apple_bought_person.get("inventory", {}).get("product-apple", 0)) != 1:
		_fail("Acquisto mela non aggiorna saldo e inventario tramite il flusso gameplay.")
		client.queue_free()
		return false
	var apple_consume_button: Button = game_scene.get_node_or_null("GameHUD/HUDRoot/ShopPanel/ShopStack/ShopProductList/ShopProduct_product_apple/ShopConsume_product_apple") as Button
	if apple_consume_button == null or apple_consume_button.disabled:
		_fail("L'azione di consumo mela non si abilita dopo l'acquisto.")
		client.queue_free()
		return false
	var hunger_before_apple: int = int(apple_bought_person.get("needs", {}).get("hunger", 0))
	await game_scene.call("_consume_player_meal")
	var apple_after_consume: Dictionary = await client.request("read_person", {"person_id": PLAYER_PERSON_ID})
	var apple_fed_person: Dictionary = apple_after_consume.get("result", {})
	if int(apple_fed_person.get("needs", {}).get("hunger", 100)) != maxi(0, hunger_before_apple - 12) or int(apple_fed_person.get("inventory", {}).get("product-apple", -1)) != 0:
		_fail("Consumo mela non aggiorna fame e inventario una sola volta.")
		client.queue_free()
		return false
	var pantry_seed_purchase: Dictionary = await client.request("dispatch_command", {
		"command_id": "smoke-player-buy-pantry-seed", "actor_id": PLAYER_PERSON_ID,
		"action": "purchase_product", "target_id": "business-market",
		"arguments": {"product_id": "product-apple", "quantity": 3}
	})
	if not bool(pantry_seed_purchase.get("ok", false)) or not bool(pantry_seed_purchase.get("result", {}).get("success", false)):
		_fail("Impossibile preparare un prodotto di prova per il round-trip dispensa.")
		client.queue_free()
		return false
	var catalog_response: Dictionary = await client.request("read_shop_catalog", {
		"actor_id": PLAYER_PERSON_ID, "business_id": "business-market"
	})
	if not bool(catalog_response.get("ok", false)):
		_fail("Il catalogo Market non è disponibile tramite SimulationBridge.")
		client.queue_free()
		return false
	var catalog: Dictionary = catalog_response.get("result", {})
	if not bool(catalog.get("is_open", false)):
		_fail("Il Market dovrebbe essere aperto alle 07:00 del tempo iniziale.")
		client.queue_free()
		return false
	var groceries: Dictionary = {}
	for product_value in catalog.get("products", []):
		var product: Dictionary = product_value
		if str(product.get("product_id", "")) == "product-groceries":
			groceries = product
			break
	if int(groceries.get("unit_price_cents", 0)) != 300 or int(groceries.get("stock_quantity", 0)) != 80:
		_fail("Prezzo o stock del Market non corrispondono al catalogo kernel.")
		client.queue_free()
		return false
	var before_purchase_response: Dictionary = await client.request("read_person", {"person_id": PLAYER_PERSON_ID})
	var money_before_purchase: int = int(before_purchase_response.get("result", {}).get("money_cents", 0))
	var buy_receipt: Dictionary = await client.request("dispatch_command", {
		"command_id": "smoke-player-buy-groceries",
		"actor_id": PLAYER_PERSON_ID,
		"action": "purchase_product",
		"target_id": "business-market",
		"arguments": {"product_id": "product-groceries", "quantity": 1}
	})
	if not bool(buy_receipt.get("ok", false)) or str(buy_receipt.get("result", {}).get("status", "")) != "completed":
		_fail("Acquisto generi alimentari non completato dal kernel.")
		client.queue_free()
		return false
	var after_buy: Dictionary = await client.request("read_person", {"person_id": PLAYER_PERSON_ID})
	var bought_person: Dictionary = after_buy.get("result", {})
	if int(bought_person.get("money_cents", -1)) != money_before_purchase - 300 or int(bought_person.get("inventory", {}).get("product-groceries", 0)) != 1:
		_fail("Acquisto generi alimentari: before=%d after=%s receipt=%s" % [money_before_purchase, str(bought_person), str(buy_receipt)])
		client.queue_free()
		return false
	var hunger_before_meal: int = int(bought_person.get("needs", {}).get("hunger", 0))
	var consume_receipt: Dictionary = await client.request("dispatch_command", {
		"command_id": "smoke-player-consume-groceries",
		"actor_id": PLAYER_PERSON_ID,
		"action": "consume_product",
		"target_id": "product-groceries",
		"arguments": {"quantity": 1}
	})
	if not bool(consume_receipt.get("ok", false)) or str(consume_receipt.get("result", {}).get("status", "")) != "completed":
		_fail("Consumo generi alimentari non completato dal kernel.")
		client.queue_free()
		return false
	var after_meal: Dictionary = await client.request("read_person", {"person_id": PLAYER_PERSON_ID})
	var fed_person: Dictionary = after_meal.get("result", {})
	if int(fed_person.get("needs", {}).get("hunger", 100)) != maxi(0, hunger_before_meal - 20) or int(fed_person.get("inventory", {}).get("product-groceries", -1)) != 0:
		_fail("Consumo non ha aggiornato bisogno fame e inventario una sola volta.")
		client.queue_free()
		return false
	var clear_legacy_slot: Dictionary = await client.request("delete_slot", {"slot_id": "slot-2"})
	if not bool(clear_legacy_slot.get("ok", false)):
		_fail("Migrazione legacy: impossibile azzerare lo slot kernel del fixture.")
		client.queue_free()
		return false
	var legacy_player_position := Vector3(6.0, 0.25, 3.0)
	var legacy_player_yaw: float = -0.55
	var legacy_host_path: String = str(game_scene.call("_host_save_path", "slot-2"))
	var legacy_host_file := FileAccess.open(legacy_host_path, FileAccess.WRITE)
	if legacy_host_file == null:
		_fail("Migrazione legacy: impossibile creare il fixture host v1.")
		client.queue_free()
		return false
	legacy_host_file.store_string(JSON.stringify({
		"schema_version": 1,
		"player_position": [legacy_player_position.x, legacy_player_position.y, legacy_player_position.z],
		"player_yaw": legacy_player_yaw,
		"door_open": true,
		"player_needs": {"hunger": 23.0, "energy": 75.0, "hygiene": 31.0, "fun": 40.0, "social": 50.0},
		"player_money": 50,
		"work_shift_active": false,
		"work_shift_minutes": 0,
		"completed_shifts": 0
	}))
	legacy_host_file.flush()
	var legacy_write_error: Error = legacy_host_file.get_error()
	legacy_host_file.close()
	if legacy_write_error != OK:
		_fail("Migrazione legacy: fixture host v1 scritto solo parzialmente.")
		client.queue_free()
		return false
	var legacy_door: Node = game_scene.get("door") as Node
	if legacy_door == null:
		_fail("Migrazione legacy: porta principale non disponibile.")
		client.queue_free()
		return false
	player_actor.global_position = Vector3(-3.0, 0.25, -6.0)
	legacy_door.call("set_open", false, false)
	player_actor.velocity = Vector3.ZERO
	player_actor.set_physics_process(false)
	var legacy_migrated: bool = await game_scene.call("load_game", "slot-2")
	player_actor.set_physics_process(true)
	var migrated_record: Dictionary = await client.request("load_slot", {"slot_id": "slot-2"})
	var migrated_presentation: Dictionary = migrated_record.get("result", {}).get("presentation_state", {})
	if not legacy_migrated or player_actor.global_position.distance_to(legacy_player_position) > 0.01 or absf(player_actor.rotation.y - legacy_player_yaw) > 0.001 or not bool(legacy_door.get("is_open")) or FileAccess.file_exists(legacy_host_path) or not bool(migrated_record.get("ok", false)) or int(migrated_presentation.get("schema_version", 0)) != 1:
		_fail("Migrazione host v1 non pubblica un record unico: loaded=%s position=%s yaw=%s door=%s legacy_file=%s record=%s presentation=%s" % [str(legacy_migrated), str(player_actor.global_position), str(player_actor.rotation.y), str(legacy_door.get("is_open")), str(FileAccess.file_exists(legacy_host_path)), str(migrated_record), str(migrated_presentation)])
		client.queue_free()
		return false

	var job_acceptance: Dictionary = await client.request("dispatch_command", {
		"command_id": "smoke-player-accept-market-job",
		"actor_id": PLAYER_PERSON_ID,
		"action": "accept_job",
		"target_id": "job-market-clerk",
		"arguments": {}
	})
	if not bool(job_acceptance.get("ok", false)) or not bool(job_acceptance.get("result", {}).get("success", false)):
		_fail("Il protagonista non riesce ad accettare il contratto Market dal kernel.")
		client.queue_free()
		return false
	var job_money_before: int = int((await client.request("read_person", {"person_id": PLAYER_PERSON_ID})).get("result", {}).get("money_cents", 0))
	var task_create: Dictionary = await client.request("dispatch_command", {
		"command_id": "smoke-player-create-market-task",
		"actor_id": PLAYER_PERSON_ID,
		"action": "create_work_task",
		"target_id": "job-market-clerk",
		"arguments": {"planned_minutes": 60}
	})
	var work_task_id: String = str(task_create.get("result", {}).get("result", {}).get("task", {}).get("task_id", ""))
	if not bool(task_create.get("ok", false)) or work_task_id.is_empty():
		_fail("Il kernel non crea il WorkTask del protagonista.")
		client.queue_free()
		return false
	var task_start: Dictionary = await client.request("dispatch_command", {
		"command_id": "smoke-player-start-market-task", "actor_id": PLAYER_PERSON_ID,
		"action": "start_work_task", "target_id": work_task_id, "arguments": {}
	})
	if not bool(task_start.get("ok", false)) or not bool(task_start.get("result", {}).get("success", false)):
		_fail("Il WorkTask non entra nello stato in_progress.")
		client.queue_free()
		return false
	var work_clock_before: Dictionary = await client.request("read_clock")
	var work_start_time: String = str(work_clock_before.get("result", ""))
	await game_scene.call("_start_or_advance_market_work")
	var work_clock_after: Dictionary = await client.request("read_clock")
	var work_player_after: Dictionary = await client.request("read_person", {"person_id": PLAYER_PERSON_ID})
	var work_tasks_after: Array = work_player_after.get("result", {}).get("active_work_tasks", [])
	var work_task_after: Dictionary = {}
	for work_task in work_tasks_after:
		if str(work_task.get("task_id", "")) == work_task_id:
			work_task_after = work_task
			break
	var work_clock_delta: int = _clock_delta_minutes(work_start_time, str(work_clock_after.get("result", "")))
	var work_elapsed_minutes: int = int(work_task_after.get("elapsed_minutes", -1))
	if work_clock_delta != 15 or work_elapsed_minutes != 15:
		_fail("L'avanzamento lavoro UI non consuma 15 minuti o non aggiorna il WorkTask (clock=%d, task=%d)." % [work_clock_delta, work_elapsed_minutes])
		client.queue_free()
		return false
	var task_progress_one: Dictionary = await client.request("dispatch_command", {
		"command_id": "smoke-player-progress-market-task-1", "actor_id": PLAYER_PERSON_ID,
		"action": "advance_work_task", "target_id": work_task_id, "arguments": {"minutes": 15}
	})
	var task_save_ok: bool = await game_scene.call("save_game", "slot-3")
	var task_progress_before_restore: Dictionary = await client.request("dispatch_command", {
		"command_id": "smoke-player-progress-before-restore", "actor_id": PLAYER_PERSON_ID,
		"action": "advance_work_task", "target_id": work_task_id, "arguments": {"minutes": 15}
	})
	var task_load_ok: bool = await game_scene.call("load_game", "slot-3")
	var restored_player_response: Dictionary = await client.request("read_person", {"person_id": PLAYER_PERSON_ID})
	var restored_player: Dictionary = restored_player_response.get("result", {})
	var restored_tasks: Array = restored_player.get("active_work_tasks", [])
	var restored_task: Dictionary = restored_tasks[0] if not restored_tasks.is_empty() else {}
	if not task_save_ok or not bool(task_progress_before_restore.get("result", {}).get("success", false)) or not task_load_ok or not bool(restored_player_response.get("ok", false)) or str(restored_task.get("status", "")) != "in_progress" or int(restored_task.get("elapsed_minutes", -1)) != 30 or int(restored_player.get("money_cents", -1)) != job_money_before:
		_fail("Save/load kernel durante WorkTask attivo non ripristina progressi e saldo senza avanzamento spurio.")
		client.queue_free()
		return false
	var task_pause: Dictionary = await client.request("dispatch_command", {
		"command_id": "smoke-player-pause-market-task", "actor_id": PLAYER_PERSON_ID,
		"action": "pause_work_task", "target_id": work_task_id, "arguments": {}
	})
	var task_resume: Dictionary = await client.request("dispatch_command", {
		"command_id": "smoke-player-resume-market-task", "actor_id": PLAYER_PERSON_ID,
		"action": "resume_work_task", "target_id": work_task_id, "arguments": {}
	})
	var task_progress_two: Dictionary = await client.request("dispatch_command", {
		"command_id": "smoke-player-progress-market-task-2", "actor_id": PLAYER_PERSON_ID,
		"action": "advance_work_task", "target_id": work_task_id, "arguments": {"minutes": 30}
	})
	if not bool(task_progress_one.get("result", {}).get("success", false)) or not bool(task_pause.get("result", {}).get("success", false)) or not bool(task_resume.get("result", {}).get("success", false)) or not bool(task_progress_two.get("result", {}).get("success", false)):
		_fail("Il WorkTask non rispetta progressione, pausa e ripresa.")
		client.queue_free()
		return false
	var task_submit: Dictionary = await client.request("dispatch_command", {
		"command_id": "smoke-player-submit-market-task", "actor_id": PLAYER_PERSON_ID,
		"action": "submit_work_task", "target_id": work_task_id, "arguments": {}
	})
	var task_pay: Dictionary = await client.request("dispatch_command", {
		"command_id": "smoke-player-pay-market-task", "actor_id": PLAYER_PERSON_ID,
		"action": "complete_work_task", "target_id": work_task_id, "arguments": {}
	})
	var task_replay: Dictionary = await client.request("dispatch_command", {
		"command_id": "smoke-player-pay-market-task", "actor_id": PLAYER_PERSON_ID,
		"action": "complete_work_task", "target_id": work_task_id, "arguments": {}
	})
	var player_after_pay: Dictionary = await client.request("read_person", {"person_id": PLAYER_PERSON_ID})
	var paid_cents: int = int(task_pay.get("result", {}).get("result", {}).get("transaction", {}).get("amount_cents", 0))
	if not bool(task_submit.get("result", {}).get("success", false)) or not bool(task_pay.get("result", {}).get("success", false)) or not bool(task_replay.get("result", {}).get("replayed", false)) or paid_cents != 1250 or int(player_after_pay.get("result", {}).get("money_cents", 0)) != job_money_before + 1250:
		_fail("Payroll WorkTask non è exactly-once o non aggiorna il saldo kernel.")
		client.queue_free()
		return false
	var returned_home: bool = await game_scene.call("sync_player_presence", Vector3(0.0, 0.25, 0.5))
	if returned_home:
		var pantry_button: Button = game_scene.get_node_or_null("GameHUD/HUDRoot/PantryButton") as Button
		if pantry_button == null or not pantry_button.visible:
			_fail("Il pulsante contenitori non compare quando il protagonista rientra a casa.")
			client.queue_free()
			return false
		var storage_hud: Node = game_scene.get("hud") as Node
		storage_hud.call("set_pantry_panel_visible", true)
		await game_scene.call("_refresh_accessible_storage_containers")
		var storage_panel: Control = game_scene.get_node_or_null("GameHUD/HUDRoot/InventoryPanel") as Control
		var storage_selector: OptionButton = game_scene.get_node_or_null("GameHUD/HUDRoot/InventoryPanel/InventoryStack/StorageControls/StorageContainerSelector") as OptionButton
		if storage_panel == null or not storage_panel.visible or storage_selector == null:
			_fail("Il pannello unificato zaino/contenitori non è disponibile.")
			client.queue_free()
			return false
		var home_storage_list: Dictionary = await client.request("read_accessible_storage_containers", {"actor_id": PLAYER_PERSON_ID})
		if not bool(home_storage_list.get("ok", false)):
			_fail("Il kernel non espone l'elenco dei contenitori accessibili in casa.")
			client.queue_free()
			return false
		var home_container_ids: Array[String] = []
		for home_container_value in home_storage_list.get("result", {}).get("containers", []):
			home_container_ids.append(str(home_container_value.get("container_id", "")))
		if not home_container_ids.has("container-player-pantry") or not home_container_ids.has("container-player-cupboard") or home_container_ids.has("container-player-market-locker"):
			_fail("L'elenco dei contenitori domestici non rispetta building e permessi: " + str(home_container_ids))
			client.queue_free()
			return false

		if not bool(storage_hud.call("set_selected_storage_container", "container-player-pantry")):
			_fail("La dispensa non compare nel selettore dei contenitori domestici.")
			client.queue_free()
			return false
		await game_scene.call("_select_storage_container", "container-player-pantry")
		var pantry_store_button: Button = game_scene.get_node_or_null("GameHUD/HUDRoot/InventoryPanel/InventoryStack/InventoryScroll/InventoryItems/InventoryItem_product_apple/InventoryStore_product_apple") as Button
		var pantry_store_all_button: Button = game_scene.find_child("InventoryStoreAll_product_apple", true, false) as Button
		if pantry_store_button == null or pantry_store_button.disabled or pantry_store_all_button == null or pantry_store_all_button.disabled:
			_fail("La riga inventario non espone i controlli di deposito singolo e multiplo.")
			client.queue_free()
			return false

		pantry_store_all_button.pressed.emit()
		var stored_pantry: Dictionary = {}
		for wait_storage in range(120):
			await process_frame
			stored_pantry = await client.request("read_storage_container", {"actor_id": PLAYER_PERSON_ID, "container_id": "container-player-pantry"})
			var stored_rows: Array = stored_pantry.get("result", {}).get("items", [])
			if not stored_rows.is_empty() and int(stored_rows[0].get("quantity", 0)) == 3:
				break
		var stored_player: Dictionary = await client.request("read_person", {"person_id": PLAYER_PERSON_ID})
		var pantry_items: Array = stored_pantry.get("result", {}).get("items", [])
		var stored_apple_quantity: int = 0
		for pantry_item in pantry_items:
			if str(pantry_item.get("product_id", "")) == "product-apple":
				stored_apple_quantity = int(pantry_item.get("quantity", 0))
		if stored_apple_quantity != 3 or int(stored_player.get("result", {}).get("inventory", {}).get("product-apple", -1)) != 0:
			_fail("Il deposito multiplo dalla UI non trasferisce gli oggetti al contenitore kernel.")
			client.queue_free()
			return false
		var pantry_take_all_button: Button = game_scene.find_child("StorageTakeAll_product_apple", true, false) as Button
		if pantry_take_all_button == null:
			_fail("Il contenitore non espone il prelievo multiplo.")
			client.queue_free()
			return false
		pantry_take_all_button.pressed.emit()
		var retrieved_pantry: Dictionary = {}
		var retrieved_player: Dictionary = {}
		for wait_take in range(120):
			await process_frame
			retrieved_pantry = await client.request("read_storage_container", {"actor_id": PLAYER_PERSON_ID, "container_id": "container-player-pantry"})
			retrieved_player = await client.request("read_person", {"person_id": PLAYER_PERSON_ID})
			if retrieved_pantry.get("result", {}).get("items", []).is_empty() and int(retrieved_player.get("result", {}).get("inventory", {}).get("product-apple", 0)) == 3:
				break
		if not retrieved_pantry.get("result", {}).get("items", []).is_empty() or int(retrieved_player.get("result", {}).get("inventory", {}).get("product-apple", 0)) != 3:
			_fail("Il prelievo multiplo UI dalla dispensa non ripristina gli esemplari nello zaino.")
			client.queue_free()
			return false

		var storage_retry_id := "smoke-storage-save-retry"
		var storage_retry_payload := {
			"command_id": storage_retry_id,
			"actor_id": PLAYER_PERSON_ID,
			"action": "store_product",
			"target_id": "container-player-pantry",
			"arguments": {"product_id": "product-apple", "quantity": 1}
		}
		var storage_retry_first: Dictionary = await client.request("dispatch_command", storage_retry_payload)
		if not bool(storage_retry_first.get("ok", false)) or not bool(storage_retry_first.get("result", {}).get("success", false)):
			_fail("Il primo trasferimento con ricevuta storage non è stato accettato dal kernel: " + str(storage_retry_first))
			client.queue_free()
			return false
		var storage_retry_save_ok: bool = await game_scene.call("save_game", "slot-4")
		if not storage_retry_save_ok:
			_fail("Il salvataggio dello stato storage con ricevuta idempotente non è riuscito.")
			client.queue_free()
			return false
		var storage_retry_mutation: Dictionary = await client.request("dispatch_command", {
			"command_id": "smoke-storage-save-retry-mutation",
			"actor_id": PLAYER_PERSON_ID,
			"action": "take_product",
			"target_id": "container-player-pantry",
			"arguments": {"product_id": "product-apple", "quantity": 1}
		})
		if not bool(storage_retry_mutation.get("ok", false)) or not bool(storage_retry_mutation.get("result", {}).get("success", false)):
			_fail("La mutazione di controllo prima del ripristino storage non è riuscita: " + str(storage_retry_mutation))
			client.queue_free()
			return false
		var storage_retry_load_ok: bool = await game_scene.call("load_game", "slot-4")
		if not storage_retry_load_ok:
			_fail("Il ripristino dello slot con ricevuta storage non è riuscito.")
			client.queue_free()
			return false
		var storage_retry_restored_person: Dictionary = await client.request("read_person", {"person_id": PLAYER_PERSON_ID})
		var storage_retry_restored_container: Dictionary = await client.request("read_storage_container", {
			"actor_id": PLAYER_PERSON_ID,
			"container_id": "container-player-pantry"
		})
		var storage_retry_restored_bag_quantity: int = int(storage_retry_restored_person.get("result", {}).get("inventory", {}).get("product-apple", 0))
		var storage_retry_restored_rows: Array = storage_retry_restored_container.get("result", {}).get("items", [])
		var storage_retry_restored_pantry_quantity: int = int(storage_retry_restored_rows[0].get("quantity", 0)) if not storage_retry_restored_rows.is_empty() else 0
		if storage_retry_restored_bag_quantity != 2 or storage_retry_restored_pantry_quantity != 1:
			_fail("Save/load non ha ripristinato zaino e dispensa come un unico stato: bag=%d pantry=%d" % [storage_retry_restored_bag_quantity, storage_retry_restored_pantry_quantity])
			client.queue_free()
			return false
		var storage_retry_duplicate: Dictionary = await client.request("dispatch_command", storage_retry_payload)
		if not bool(storage_retry_duplicate.get("ok", false)) or not bool(storage_retry_duplicate.get("result", {}).get("success", false)):
			_fail("Il retry della ricevuta storage ripristinata non è stato accettato: " + str(storage_retry_duplicate))
			client.queue_free()
			return false
		var storage_retry_after_person: Dictionary = await client.request("read_person", {"person_id": PLAYER_PERSON_ID})
		var storage_retry_after_container: Dictionary = await client.request("read_storage_container", {
			"actor_id": PLAYER_PERSON_ID,
			"container_id": "container-player-pantry"
		})
		var storage_retry_after_bag_quantity: int = int(storage_retry_after_person.get("result", {}).get("inventory", {}).get("product-apple", 0))
		var storage_retry_after_rows: Array = storage_retry_after_container.get("result", {}).get("items", [])
		var storage_retry_after_pantry_quantity: int = int(storage_retry_after_rows[0].get("quantity", 0)) if not storage_retry_after_rows.is_empty() else 0
		if storage_retry_after_bag_quantity != 2 or storage_retry_after_pantry_quantity != 1:
			_fail("Il retry dopo restore ha duplicato il trasferimento storage: bag=%d pantry=%d" % [storage_retry_after_bag_quantity, storage_retry_after_pantry_quantity])
			client.queue_free()
			return false
		var storage_retry_reseed: Dictionary = await client.request("dispatch_command", {
			"command_id": "smoke-storage-save-retry-reset",
			"actor_id": PLAYER_PERSON_ID,
			"action": "take_product",
			"target_id": "container-player-pantry",
			"arguments": {"product_id": "product-apple", "quantity": 1}
		})
		if not bool(storage_retry_reseed.get("ok", false)) or not bool(storage_retry_reseed.get("result", {}).get("success", false)):
			_fail("Il trasferimento di ripristino finale dopo il test idempotente non è riuscito.")
			client.queue_free()
			return false
		var storage_retry_reseeded_person: Dictionary = await client.request("read_person", {"person_id": PLAYER_PERSON_ID})
		var storage_retry_reseeded_container: Dictionary = await client.request("read_storage_container", {
			"actor_id": PLAYER_PERSON_ID,
			"container_id": "container-player-pantry"
		})
		if int(storage_retry_reseeded_person.get("result", {}).get("inventory", {}).get("product-apple", 0)) != 3 or not storage_retry_reseeded_container.get("result", {}).get("items", []).is_empty():
			_fail("Il ripristino del test idempotente non ha restituito i tre frutti allo zaino.")
			client.queue_free()
			return false

		if not bool(storage_hud.call("set_selected_storage_container", "container-player-cupboard")):
			_fail("L'armadio personale non compare tra i contenitori domestici.")
			client.queue_free()
			return false
		await game_scene.call("_select_storage_container", "container-player-cupboard")
		var bag_store_button: Button = game_scene.find_child("InventoryStore_product_apple", true, false) as Button
		if bag_store_button == null or bag_store_button.disabled:
			_fail("Il pulsante dello zaino non si aggiorna quando cambia il contenitore selezionato.")
			client.queue_free()
			return false
		bag_store_button.pressed.emit()
		var cupboard_contents: Dictionary = {}
		for wait_cupboard in range(120):
			await process_frame
			cupboard_contents = await client.request("read_storage_container", {"actor_id": PLAYER_PERSON_ID, "container_id": "container-player-cupboard"})
			if not cupboard_contents.get("result", {}).get("items", []).is_empty():
				break
		var cupboard_items: Array = cupboard_contents.get("result", {}).get("items", [])
		var cupboard_quantity: int = int(cupboard_items[0].get("quantity", 0)) if not cupboard_items.is_empty() else 0
		if cupboard_quantity != 1:
			_fail("Il deposito singolo non trasferisce una sola unità al secondo contenitore.")
			client.queue_free()
			return false
		var cupboard_take_button: Button = game_scene.find_child("StorageTake_product_apple", true, false) as Button
		if cupboard_take_button == null:
			_fail("Il secondo contenitore non espone il prelievo singolo.")
			client.queue_free()
			return false
		cupboard_take_button.pressed.emit()
		var bag_after_cupboard: Dictionary = {}
		for wait_cupboard_take in range(120):
			await process_frame
			bag_after_cupboard = await client.request("read_person", {"person_id": PLAYER_PERSON_ID})
			if int(bag_after_cupboard.get("result", {}).get("inventory", {}).get("product-apple", 0)) == 3:
				break
		if int(bag_after_cupboard.get("result", {}).get("inventory", {}).get("product-apple", 0)) != 3:
			_fail("Il prelievo dal secondo contenitore non ripristina il peso/quantità dello zaino.")
			client.queue_free()
			return false

		if not bool(storage_hud.call("set_selected_storage_container", "container-player-pantry")):
			_fail("Impossibile riselezionare la dispensa dopo il trasferimento tra contenitori.")
			client.queue_free()
			return false
		await game_scene.call("_select_storage_container", "container-player-pantry")
		var pantry_store_all_again: Button = game_scene.find_child("InventoryStoreAll_product_apple", true, false) as Button
		if pantry_store_all_again == null:
			_fail("Lo zaino non espone di nuovo il deposito multiplo dopo aver cambiato contenitore.")
			client.queue_free()
			return false
		pantry_store_all_again.pressed.emit()
		var pantry_full_again: Dictionary = {}
		for wait_full_again in range(120):
			await process_frame
			pantry_full_again = await client.request("read_storage_container", {"actor_id": PLAYER_PERSON_ID, "container_id": "container-player-pantry"})
			if not pantry_full_again.get("result", {}).get("items", []).is_empty():
				break
		var pantry_meal_before: Dictionary = await client.request("read_person", {"person_id": PLAYER_PERSON_ID})
		var pantry_hunger_before: int = int(pantry_meal_before.get("result", {}).get("needs", {}).get("hunger", 0))
		for meal_index in range(3):
			await game_scene.call("_consume_player_meal")
		var pantry_meal_after: Dictionary = await client.request("read_person", {"person_id": PLAYER_PERSON_ID})
		var pantry_meal_contents: Dictionary = await client.request("read_storage_container", {"actor_id": PLAYER_PERSON_ID, "container_id": "container-player-pantry"})
		if int(pantry_meal_after.get("result", {}).get("needs", {}).get("hunger", 100)) != maxi(0, pantry_hunger_before + 2 - 36) or int(pantry_meal_after.get("result", {}).get("inventory", {}).get("product-apple", -1)) != 0 or not pantry_meal_contents.get("result", {}).get("items", []).is_empty():
			_fail("La cucina non preleva e consuma correttamente tutti gli alimenti conservati nella dispensa.")
			client.queue_free()
			return false

		var moved_to_market_for_storage: bool = await game_scene.call("sync_player_presence", Vector3(-17.0, 0.25, -8.0))
		var market_storage: Dictionary = await client.request("read_accessible_storage_containers", {"actor_id": PLAYER_PERSON_ID})
		var market_ids: Array[String] = []
		for market_container in market_storage.get("result", {}).get("containers", []):
			market_ids.append(str(market_container.get("container_id", "")))
		var remote_home_container: Dictionary = await client.request("read_storage_container", {"actor_id": PLAYER_PERSON_ID, "container_id": "container-player-pantry"})
		if not moved_to_market_for_storage or market_ids != ["container-player-market-locker"] or bool(remote_home_container.get("ok", false)):
			_fail("La lista contenitori non segue il luogo corrente o consente accessi remoti: market=%s remote=%s" % [str(market_ids), str(remote_home_container)])
			client.queue_free()
			return false
		returned_home = await game_scene.call("sync_player_presence", Vector3(0.0, 0.25, 0.5))
		if not returned_home:
			_fail("Il protagonista non riesce a rientrare alla residenza dopo il test contenitori.")
			client.queue_free()
			return false
	if not returned_home:
		_fail("Il protagonista non riesce a registrare il rientro alla residenza.")
		client.queue_free()
		return false
	var npc_kernel_ok: bool = await kernel_npc.call("refresh_kernel_status")
	if not npc_kernel_ok:
		_fail("Luca non ha letto person/activity/nearby dal kernel.")
	if str(kernel_npc.call("get_kernel_location_id")) != "node-residence-a":
		_fail("Luca non è stato posizionato sul route node autorevole della residenza.")
	var route_path: Array = kernel_npc.call("get_kernel_route_path", "node-residence-a", "node-workshop", "walk")
	if route_path != ["node-residence-a", "node-market", "node-workshop"]:
		_fail("Il percorso di Luca non segue la rete route-node autorevole del kernel: " + str(route_path))
	if not str(kernel_npc.call("get_next_schedule_summary", "2026-05-04T07:00:00+00:00")).contains("work · 09:00"):
		_fail("Il prossimo impegno di Luca non deriva dallo schedule autorevole del kernel.")
	if (kernel_npc as Node3D).global_position.distance_to(Vector3(0.0, 0.0, -1.8)) > 0.01:
		_fail("L'ancoraggio visivo di Luca non corrisponde al route node residenza.")
	var route_midpoint: Vector3 = kernel_npc.call("get_kernel_route_position", route_path, 0.5)
	if route_midpoint.distance_to(Vector3(0.0, 0.0, -1.8)) < 0.5 or route_midpoint.distance_to(Vector3(22.0, 0.0, -13.0)) < 0.5:
		_fail("La geometria di viaggio NPC non interpola i route node.")
	kernel_npc.call("apply_kernel_person_state", {
		"location_id": "node-residence-a",
		"active_journey": {
			"origin_id": "node-residence-a",
			"destination_id": "node-workshop",
			"mode": "walk",
			"total_minutes": 6,
			"remaining_minutes": 3
		}
	})
	# physics_frame is emitted before node _physics_process callbacks; observe the following tick.
	await physics_frame
	await physics_frame
	if (kernel_npc as CharacterBody3D).velocity.length() < 0.5:
		_fail("Luca non avvia il movimento visivo: velocity=%s position=%s route=%s journey=%s." % [str((kernel_npc as CharacterBody3D).velocity), str((kernel_npc as Node3D).global_position), str(kernel_npc.get("_journey_path")), str(kernel_npc.get("_active_journey"))])
		client.queue_free()
		return false
	var luca_animation_player := kernel_npc.get_node("Humanoid/CharacterAnimationPlayer") as AnimationPlayer
	if luca_animation_player.current_animation != "walk":
		_fail("Luca non attiva l'animazione camminata durante il viaggio kernel.")
		client.queue_free()
		return false
	kernel_npc.call("apply_kernel_person_state", {"location_id": "node-residence-a", "active_journey": null})
	var npc_nameplate: Label3D = kernel_npc.get_node_or_null("Nameplate") as Label3D
	var npc_activity_label: Label3D = kernel_npc.get_node_or_null("ActivityLabel") as Label3D
	if npc_nameplate == null or npc_nameplate.text != "Luca" or npc_activity_label == null or npc_activity_label.text.is_empty():
		_fail("Il cartellino 3D di Luca non mostra nome e attività.")
		client.queue_free()
		return false
	var needs_hud: Node = game_scene.get_node_or_null("GameHUD")
	var needs_label: Label = needs_hud.get_node_or_null("HUDRoot/StatusPanel/StatusStack/NeedsStatus") as Label if needs_hud != null else null
	if needs_label == null or not needs_label.text.begins_with("Bisogni di Luca:"):
		_fail("L'HUD non mostra i bisogni letti dal modello persona del kernel.")
		client.queue_free()
		return false

	player_actor.global_position = Vector3(-17.0, 0.25, -8.0)
	var remote_social_ok: bool = await kernel_npc.call("dispatch_social_interaction", "greet", player_actor)
	if remote_social_ok:
		_fail("Il protagonista non può interagire socialmente con Luca da una zona diversa.")
		client.queue_free()
		return false
	player_actor.global_position = Vector3(0.0, 0.25, 0.5)
	var social_before: Dictionary = await client.request("read_person", {"person_id": PLAYER_PERSON_ID})
	if not bool(social_before.get("ok", false)):
		_fail("Lettura iniziale dello stato di Ada non riuscita.")
		client.queue_free()
		return false
	var social_before_needs: Dictionary = social_before.get("result", {}).get("needs", {})
	var social_before_value: int = int(social_before_needs.get("social", 0))
	var social_ok: bool = await kernel_npc.call("dispatch_social_interaction", "greet", player_actor)
	if not social_ok:
		_fail("Interazione sociale non completata: " + (market_message_label.text if market_message_label != null else "nessun dettaglio HUD"))
		client.queue_free()
		return false
	var social_after: Dictionary = await client.request("read_person", {"person_id": PLAYER_PERSON_ID})
	if not bool(social_after.get("ok", false)):
		_fail("Lettura dello stato di Ada dopo l'interazione non riuscita.")
		client.queue_free()
		return false
	var social_after_needs: Dictionary = social_after.get("result", {}).get("needs", {})
	if int(social_after_needs.get("social", 0)) >= social_before_value:
		_fail("Interazione sociale non ha ridotto il bisogno sociale nel kernel.")
		client.queue_free()
		return false

	var clock_before: Dictionary = await client.request("read_clock")
	if not bool(clock_before.get("ok", false)):
		_fail("Lettura clock SimulationBridge non riuscita.")
		client.queue_free()
		return false
	var advanced: Dictionary = await client.request("advance_world", {"minutes": 5})
	if not bool(advanced.get("ok", false)) or int(advanced.get("result", {}).get("advanced_minutes", 0)) != 5:
		_fail("Avanzamento del clock SimulationBridge non riuscito.")
		client.queue_free()
		return false

	if not await game_scene.call("_refresh_kernel_clock_display"):
		_fail("Il clock HUD non riesce a leggere l'ora autorevole dal kernel.")
		client.queue_free()
		return false
	var displayed_clock: Label = game_scene.get("hud").get("_clock_label") as Label
	var kernel_clock: Dictionary = await client.request("read_clock")
	var expected_clock: String = str(kernel_clock.get("result", ""))
	if displayed_clock == null or displayed_clock.text != "ORA DEL MONDO  ·  " + expected_clock.substr(11, 5):
		_fail("L'HUD non visualizza l'ora del kernel: atteso=%s mostrato=%s." % [expected_clock, str(displayed_clock.text if displayed_clock != null else "<missing>")])
		client.queue_free()
		return false
	var nearby: Dictionary = await client.request("read_nearby", {
		"actor_id": PLAYER_PERSON_ID,
		"location_id": "node-residence-a",
		"limit": 2
	})
	if not bool(nearby.get("ok", false)) or nearby.get("result", {}).get("entities", []).is_empty():
		_fail("Read model nearby SimulationBridge non disponibile.")
		client.queue_free()
		return false

	var saved_clock: Dictionary = await client.request("read_clock")
	var saved_player_one: Dictionary = await client.request("read_person", {"person_id": PLAYER_PERSON_ID})
	if not bool(saved_player_one.get("ok", false)):
		_fail("Impossibile leggere il protagonista prima del salvataggio slot 1.")
		client.queue_free()
		return false
	var saved_slot_one: bool = await game_scene.call("_save_kernel_slot", "slot-1")
	if not saved_slot_one:
		_fail("Salvataggio SaveStore slot 1 tramite funzione di gioco non riuscito.")
		client.queue_free()
		return false
	await client.request("advance_world", {"minutes": 15})
	var slot_two_clock: Dictionary = await client.request("read_clock")
	var saved_player_two: Dictionary = await client.request("read_person", {"person_id": PLAYER_PERSON_ID})
	if not bool(saved_player_two.get("ok", false)):
		_fail("Impossibile leggere il protagonista prima del salvataggio slot 2.")
		client.queue_free()
		return false
	var saved_slot_two: bool = await game_scene.call("_save_kernel_slot", "slot-2")
	if not saved_slot_two:
		_fail("Salvataggio SaveStore slot 2 tramite funzione di gioco non riuscito.")
		client.queue_free()
		return false
	await client.request("advance_world", {"minutes": 15})
	var restored_slot_one: bool = await game_scene.call("_load_kernel_slot", "slot-1")
	if not restored_slot_one:
		_fail("Caricamento SaveStore slot 1 tramite funzione di gioco non riuscito.")
		client.queue_free()
		return false
	var restored_clock_one: Dictionary = await client.request("read_clock")
	if not bool(restored_clock_one.get("ok", false)) or restored_clock_one.get("result") != saved_clock.get("result"):
		_fail("Lo slot 1 non ha ripristinato il proprio clock indipendente.")
		client.queue_free()
		return false
	var restored_player_one: Dictionary = await client.request("read_person", {"person_id": PLAYER_PERSON_ID})
	if not bool(restored_player_one.get("ok", false)) or restored_player_one.get("result") != saved_player_one.get("result"):
		_fail("Lo slot 1 non ha ripristinato integralmente l'identità/proiezione del protagonista.")
		client.queue_free()
		return false
	var restored_slot_two: bool = await game_scene.call("_load_kernel_slot", "slot-2")
	if not restored_slot_two:
		_fail("Caricamento SaveStore slot 2 tramite funzione di gioco non riuscito.")
		client.queue_free()
		return false
	var restored_clock_two: Dictionary = await client.request("read_clock")
	if not bool(restored_clock_two.get("ok", false)) or restored_clock_two.get("result") != slot_two_clock.get("result"):
		_fail("Lo slot 2 non ha ripristinato il proprio clock indipendente.")
		client.queue_free()
		return false
	var restored_player_two: Dictionary = await client.request("read_person", {"person_id": PLAYER_PERSON_ID})
	if not bool(restored_player_two.get("ok", false)) or restored_player_two.get("result") != saved_player_two.get("result"):
		_fail("Lo slot 2 non ha ripristinato integralmente l'identità/proiezione del protagonista.")
		client.queue_free()
		return false
	var listed_slots: Dictionary = await client.request("list_slots")
	if not bool(listed_slots.get("ok", false)):
		_fail("Elenco slot SaveStore non disponibile.")
		client.queue_free()
		return false
	var slot_ids: Array[String] = []
	for slot_info in listed_slots.get("result", []):
		slot_ids.append(str(slot_info.get("slot_id", "")))
	if not slot_ids.has("slot-1") or not slot_ids.has("slot-2"):
		_fail("SaveStore non ha mantenuto entrambi gli slot indipendenti.")
		client.queue_free()
		return false

	var planner_home_ok: bool = await game_scene.call("sync_player_presence", Vector3(0.0, 0.25, 0.5))
	if not planner_home_ok:
		_fail("Impossibile raggiungere casa per verificare il piano attività contestuale.")
		client.queue_free()
		return false
	var planner_need_adjustment: Dictionary = await client.request("dispatch_command", {
		"command_id": "smoke-player-activity-planner-need", "actor_id": PLAYER_PERSON_ID,
		"action": "adjust_needs", "arguments": {"changes": {"hygiene": 100}}
	})
	if not bool(planner_need_adjustment.get("ok", false)) or not bool(planner_need_adjustment.get("result", {}).get("success", false)):
		_fail("Impossibile predisporre un bisogno elevato per il test del piano attività.")
		client.queue_free()
		return false
	# Verify that the HUD explains a real kernel precondition instead of presenting a false "all clear".
	var planner_market_ok: bool = await game_scene.call("sync_player_presence", Vector3(-17.0, 0.25, -8.0))
	if not planner_market_ok:
		_fail("Impossibile raggiungere il Market per verificare i blocchi contestuali del piano attività.")
		client.queue_free()
		return false
	var blocked_plan_response: Dictionary = await client.request("read_activity_plan", {"person_id": PLAYER_PERSON_ID})
	if not bool(blocked_plan_response.get("ok", false)):
		_fail("Il kernel non ha restituito il piano attività nella posizione Market.")
		client.queue_free()
		return false
	var blocked_plan: Dictionary = blocked_plan_response.get("result", {})
	var activity_hud_for_blocker: Node = game_scene.get("hud") as Node
	if activity_hud_for_blocker == null:
		_fail("HUD non disponibile per mostrare i requisiti dell'attività.")
		client.queue_free()
		return false
	activity_hud_for_blocker.call("set_player_activity_plan", blocked_plan)
	var blocker_hint: Label = game_scene.get_node_or_null("GameHUD/HUDRoot/ActivityHintPanel/PlayerActivityHint") as Label
	var shower_candidate_found: bool = false
	for candidate_value in blocked_plan.get("candidates", []):
		if typeof(candidate_value) == TYPE_DICTIONARY and str(candidate_value.get("activity_id", "")) == "shower":
			shower_candidate_found = true
			if bool(candidate_value.get("available", true)) or str(candidate_value.get("reason", "")) != "not_at_home":
				_fail("Il kernel non ha segnalato il requisito di posizione per la doccia.")
				client.queue_free()
				return false
	if not shower_candidate_found or blocker_hint == null or not blocker_hint.text.contains("Torna a casa"):
		_fail("La HUD non spiega il requisito di posizione del piano attività: %s" % str(blocker_hint.text if blocker_hint != null else "<missing>"))
		client.queue_free()
		return false
	var planner_home_return_ok: bool = await game_scene.call("sync_player_presence", Vector3(0.0, 0.25, 0.5))
	if not planner_home_return_ok:
		_fail("Impossibile tornare a casa dopo il test dei requisiti contestuali.")
		client.queue_free()
		return false
	await game_scene.call("_refresh_player_activity_plan", true)
	var activity_button: Button = game_scene.get_node_or_null("GameHUD/HUDRoot/StatusPanel/StatusStack/PlayerActivityButton") as Button
	if activity_button == null or activity_button.disabled or not activity_button.text.to_lower().contains("doccia"):
		_fail("Il piano attività non espone il suggerimento kernel-backed per la doccia: text=%s disabled=%s" % [str(activity_button.text if activity_button != null else "<missing>"), str(activity_button.disabled if activity_button != null else true)])
		client.queue_free()
		return false
	var planner_clock_before: Dictionary = await client.request("read_clock")
	var planner_player_before: Dictionary = await client.request("read_person", {"person_id": PLAYER_PERSON_ID})
	var planner_hygiene_before: int = int(planner_player_before.get("result", {}).get("needs", {}).get("hygiene", 100))
	var activity_hud: Node = game_scene.get("hud") as Node
	if activity_hud == null or not activity_hud.is_connected("player_activity_requested", Callable(game_scene, "_start_recommended_player_activity")):
		_fail("Il segnale del suggerimento attività non è collegato al controller di gioco.")
		client.queue_free()
		return false
	activity_button.emit_signal("pressed")
	var planner_activity_finished: bool = false
	for planner_frame in range(1200):
		await process_frame
		if str(game_scene.get("_last_player_activity_result")) == "completed":
			planner_activity_finished = true
			break
	if not planner_activity_finished:
		var planner_feedback_label: Label = activity_hud.get("_message_label") as Label
		var planner_feedback_text: String = planner_feedback_label.text if planner_feedback_label != null else "<missing>"
		_fail("Il pulsante attività non ha completato la doccia: result=%s, feedback=%s, busy=%s." % [str(game_scene.get("_last_player_activity_result")), planner_feedback_text, str(game_scene.get("_world_time_action_in_progress"))])
		client.queue_free()
		return false
	var planner_clock_after: Dictionary = await client.request("read_clock")
	var planner_player_after: Dictionary = await client.request("read_person", {"person_id": PLAYER_PERSON_ID})
	var planner_hygiene_after: int = int(planner_player_after.get("result", {}).get("needs", {}).get("hygiene", 100))
	if _clock_delta_minutes(str(planner_clock_before.get("result", "")), str(planner_clock_after.get("result", ""))) != 10 or planner_hygiene_after >= planner_hygiene_before - 48 or planner_player_after.get("result", {}).get("current_activity") != null:
		_fail("La doccia suggerita non ha consumato 10 minuti e ridotto il bisogno hygiene una sola volta.")
		client.queue_free()
		return false
	await game_scene.call("_refresh_player_activity_plan", true)

	var command: Dictionary = {
		"command_id": "godot-sidecar-smoke-command",
		"actor_id": PLAYER_PERSON_ID,
		"action": "unsupported_action",
		"target_id": null,
		"arguments": {}
	}
	var first_receipt: Dictionary = await client.request("dispatch_command", command)
	var replay_receipt: Dictionary = await client.request("dispatch_command", command)
	if not bool(first_receipt.get("ok", false)) or not bool(replay_receipt.get("ok", false)):
		_fail("Command receipt SimulationBridge non disponibile.")
		client.queue_free()
		return false
	if str(first_receipt.get("result", {}).get("status", "")) != "rejected" or bool(first_receipt.get("result", {}).get("replayed", true)) or not bool(replay_receipt.get("result", {}).get("replayed", false)):
		_fail("Idempotenza del command receipt SimulationBridge non rispettata.")
		client.queue_free()
		return false
	await client.request("delete_slot", {"slot_id": "slot-1"})
	await client.request("delete_slot", {"slot_id": "slot-2"})
	var stopped: Dictionary = await client.request("shutdown")
	if not bool(stopped.get("ok", false)) or not bool(stopped.get("result", {}).get("stopping", false)):
		_fail("Arresto graceful del sidecar non riuscito.")
		client.queue_free()
		return false
	client.disconnect_from_sidecar()
	client.queue_free()
	await process_frame
	print("SIMULATION SIDECAR SMOKE PASS: player-authored Luca, Ada and Marta social interactions, three persistent resident read models, player Person bootstrap and multi-slot identity round-trip, NPC read models, clock and graceful shutdown.")
	return true

func _count_named_prefix(root_node: Node, prefix: String, type_name: String) -> int:
	var count: int = 0
	for candidate in root_node.get_children():
		if candidate.is_class(type_name) and str(candidate.name).begins_with(prefix):
			count += 1
		count += _count_named_prefix(candidate, prefix, type_name)
	return count



func _clock_delta_minutes(start_time: String, end_time: String) -> int:
	if start_time.is_empty() or end_time.is_empty():
		return -1
	var start_unix: int = Time.get_unix_time_from_datetime_string(start_time)
	var end_unix: int = Time.get_unix_time_from_datetime_string(end_time)
	return int((end_unix - start_unix) / 60)

func _fail(reason: String) -> void:
	push_error("GAMEPLAY SMOKE FAIL: " + reason)
	quit(1)
