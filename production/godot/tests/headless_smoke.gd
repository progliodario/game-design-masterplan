extends SceneTree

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
	door.call("interact", player)
	if not bool(door.get("is_open")):
		_fail("Interazione porta non ha cambiato lo stato.")
		return
	var sofa := game.get_node_or_null("LivingRoomSofa") as StaticBody3D
	var bed := game.get_node_or_null("BedroomBed") as StaticBody3D
	var kitchen := game.get_node_or_null("KitchenCounter") as StaticBody3D
	if sofa == null or bed == null or kitchen == null:
		_fail("Oggetti domestici interattivi mancanti.")
		return
	if str(sofa.call("get_interaction_label")) != "Riposa sul divano":
		_fail("Etichetta interazione divano errata.")
		return
	if not str(sofa.call("interact", player)).contains("divano"):
		_fail("Interazione divano non disponibile.")
		return
	if not str(bed.call("interact", player)).contains("letto"):
		_fail("Interazione letto non disponibile.")
		return
	if not str(kitchen.call("interact", player)).contains("cucina"):
		_fail("Interazione cucina non disponibile.")
		return
	var expected_position := Vector3(3.0, 0.25, 2.0)
	player.global_position = expected_position
	player.rotation.y = 0.65
	npc.call("set_waypoint_index", 2)
	if not bool(game.call("save_game")):
		_fail("Save round-trip: scrittura non riuscita.")
		return
	player.global_position = Vector3(-4.0, 0.25, 7.0)
	door.call("set_open", false, false)
	npc.call("set_waypoint_index", 0)
	if not bool(game.call("load_game")):
		var message_label := hud.get("_message_label") as Label
		var diagnostic := message_label.text if message_label != null else "messaggio HUD non disponibile"
		_fail("Save round-trip: caricamento non riuscito. " + diagnostic)
		return
	if player.global_position.distance_to(expected_position) > 0.001:
		_fail("Save round-trip: la posizione del giocatore non è stata ripristinata.")
		return
	if absf(player.rotation.y - 0.65) > 0.001:
		_fail("Save round-trip: la rotazione del giocatore non è stata ripristinata.")
		return
	if not bool(door.get("is_open")):
		_fail("Save round-trip: lo stato della porta non è stato ripristinato.")
		return
	if int(npc.call("get_waypoint_index")) != 2:
		_fail("Save round-trip: il waypoint NPC non è stato ripristinato.")
		return
	if FileAccess.file_exists("user://life_sim_save_v1.json"):
		DirAccess.remove_absolute(ProjectSettings.globalize_path("user://life_sim_save_v1.json"))
	game.queue_free()
	await process_frame
	print("GAMEPLAY SMOKE PASS: scene bootstrap, door interaction, HUD, save/load round-trip.")
	quit(0)

func _fail(reason: String) -> void:
	push_error("GAMEPLAY SMOKE FAIL: " + reason)
	quit(1)
