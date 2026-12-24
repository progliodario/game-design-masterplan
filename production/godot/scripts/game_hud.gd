extends CanvasLayer
signal resume_requested
signal save_requested(slot_id: String)
signal load_requested(slot_id: String)
var _slot_selector: OptionButton
signal pause_requested
var _prompt_label: Label
var _message_label: Label
var _clock_label: Label
var _npc_status_label: Label
var _needs_label: Label
var _pause_overlay: ColorRect
var _held_touch_actions: Array[StringName] = []

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	_build_interface()

func _build_interface() -> void:
	var root := Control.new()
	root.name = "HUDRoot"
	root.set_anchors_preset(Control.PRESET_FULL_RECT)
	root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(root)
	var title := Label.new()
	title.text = "LIFE SIMULATION WORLD  ·  DISTRETTO 01"
	title.position = Vector2(22.0, 18.0)
	title.size = Vector2(520.0, 28.0)
	title.add_theme_color_override("font_color", Color(0.95, 0.97, 1.0))
	title.add_theme_font_size_override("font_size", 17)
	root.add_child(title)
	var help := Label.new()
	var mobile_ui: bool = OS.has_feature("android") or OS.has_feature("ios")
	var viewport_size: Vector2 = get_viewport().get_visible_rect().size
	if mobile_ui:
		help.text = "Trascina sul lato destro per guardarti intorno · usa i comandi touch"
	else:
		help.text = "WASD: muovi   SHIFT: corri   SPAZIO: salta   E: interagisci   ESC: pausa   F5/F9: salva/carica"
	help.position = Vector2(22.0, 48.0)
	help.size = Vector2(maxf(280.0, viewport_size.x - 44.0), 48.0 if mobile_ui else 28.0)
	help.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	help.add_theme_color_override("font_color", Color(0.9, 0.94, 0.97, 0.88))
	help.add_theme_font_size_override("font_size", 13)
	root.add_child(help)
	var crosshair := Label.new()
	crosshair.text = "·"
	crosshair.set_anchors_preset(Control.PRESET_CENTER)
	crosshair.position = Vector2(-9.0, -22.0)
	crosshair.size = Vector2(18.0, 32.0)
	crosshair.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	crosshair.add_theme_color_override("font_color", Color(1.0, 1.0, 1.0, 0.9))
	crosshair.add_theme_font_size_override("font_size", 30)
	root.add_child(crosshair)
	_clock_label = Label.new()
	_clock_label.position = Vector2(22.0, 76.0)
	_clock_label.size = Vector2(300.0, 24.0)
	_clock_label.add_theme_color_override("font_color", Color(0.94, 0.96, 0.86))
	_clock_label.add_theme_font_size_override("font_size", 14)
	_clock_label.text = "Ora del mondo: --:--"
	root.add_child(_clock_label)
	_npc_status_label = Label.new()
	_npc_status_label.position = Vector2(22.0, 100.0)
	_npc_status_label.size = Vector2(maxf(280.0, viewport_size.x - 44.0), 42.0 if mobile_ui else 24.0)
	_npc_status_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_npc_status_label.add_theme_color_override("font_color", Color(0.82, 0.9, 0.96))
	_npc_status_label.add_theme_font_size_override("font_size", 13)
	_npc_status_label.text = "Luca · kernel non collegato"
	root.add_child(_npc_status_label)
	_needs_label = Label.new()
	_needs_label.name = "NeedsStatus"
	_needs_label.position = Vector2(22.0, 100.0 + (42.0 if mobile_ui else 24.0))
	_needs_label.size = Vector2(maxf(280.0, viewport_size.x - 44.0), 24.0)
	_needs_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_needs_label.add_theme_color_override("font_color", Color(0.94, 0.84, 0.67))
	_needs_label.add_theme_font_size_override("font_size", 12)
	_needs_label.text = "Bisogni di Luca: in attesa del kernel"
	root.add_child(_needs_label)
	_prompt_label = Label.new()
	_prompt_label.set_anchors_preset(Control.PRESET_CENTER_BOTTOM)
	_prompt_label.position = Vector2(-230.0, -270.0 if mobile_ui else -90.0)
	_prompt_label.size = Vector2(460.0, 42.0)
	_prompt_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_prompt_label.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_prompt_label.add_theme_color_override("font_color", Color(1.0, 0.95, 0.75))
	_prompt_label.add_theme_font_size_override("font_size", 19)
	root.add_child(_prompt_label)
	_message_label = Label.new()
	_message_label.set_anchors_preset(Control.PRESET_CENTER_BOTTOM)
	_message_label.position = Vector2(-340.0, -310.0 if mobile_ui else -142.0)
	_message_label.size = Vector2(680.0, 36.0)
	_message_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_message_label.add_theme_color_override("font_color", Color(0.94, 0.98, 1.0))
	_message_label.add_theme_font_size_override("font_size", 16)
	root.add_child(_message_label)
	_build_pause_menu(root)
	if OS.has_feature("android") or OS.has_feature("ios"):
		_build_touch_controls(root)

func _build_pause_menu(root: Control) -> void:
	_pause_overlay = ColorRect.new()
	_pause_overlay.name = "PauseOverlay"
	_pause_overlay.color = Color(0.025, 0.04, 0.07, 0.76)
	_pause_overlay.set_anchors_preset(Control.PRESET_FULL_RECT)
	_pause_overlay.visible = false
	_pause_overlay.mouse_filter = Control.MOUSE_FILTER_STOP
	root.add_child(_pause_overlay)
	var panel := PanelContainer.new()
	panel.set_anchors_preset(Control.PRESET_CENTER)
	panel.position = Vector2(-185.0, -190.0)
	panel.custom_minimum_size = Vector2(370.0, 380.0)
	_pause_overlay.add_child(panel)
	var stack := VBoxContainer.new()
	stack.add_theme_constant_override("separation", 13)
	panel.add_child(stack)
	var heading := Label.new()
	heading.text = "PAUSA"
	heading.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	heading.add_theme_font_size_override("font_size", 26)
	stack.add_child(heading)
	var resume := _menu_button("Riprendi")
	resume.pressed.connect(func() -> void: resume_requested.emit())
	stack.add_child(resume)
	var slot_label := Label.new()
	slot_label.text = "Slot di salvataggio"
	stack.add_child(slot_label)
	_slot_selector = OptionButton.new()
	_slot_selector.custom_minimum_size = Vector2(300.0, 38.0)
	for slot_index in range(1, 4):
		_slot_selector.add_item("Slot %d" % slot_index)
		_slot_selector.set_item_metadata(slot_index - 1, "slot-%d" % slot_index)
	stack.add_child(_slot_selector)
	var save := _menu_button("Salva partita")
	save.pressed.connect(func() -> void: save_requested.emit(_selected_slot_id()))
	stack.add_child(save)
	var load := _menu_button("Carica partita")
	load.pressed.connect(func() -> void: load_requested.emit(_selected_slot_id()))
	stack.add_child(load)
	var quit := _menu_button("Torna al desktop")
	quit.pressed.connect(func() -> void: quit_requested())
	stack.add_child(quit)
	var hint := Label.new()
	hint.text = "Il salvataggio del prototipo conserva posizione, porta e giro dell'NPC."
	hint.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	hint.add_theme_font_size_override("font_size", 12)
	stack.add_child(hint)

func quit_requested() -> void:
	get_tree().quit()

func _menu_button(caption: String) -> Button:
	var button := Button.new()
	button.text = caption
	button.custom_minimum_size = Vector2(300.0, 42.0)
	button.focus_mode = Control.FOCUS_NONE
	return button

func _build_touch_controls(root: Control) -> void:
	var viewport_size: Vector2 = get_viewport().get_visible_rect().size
	var touch_scale: float = clampf(minf(viewport_size.x / 390.0, viewport_size.y / 720.0), 0.85, 1.15)
	var direction_size: Vector2 = Vector2(62.0, 62.0) * touch_scale
	var action_size: Vector2 = Vector2(88.0, 48.0) * touch_scale
	var controls_bottom_offset: float = 234.0 * touch_scale
	var pad := GridContainer.new()
	pad.name = "TouchMovementPad"
	pad.columns = 3
	pad.set_anchors_preset(Control.PRESET_BOTTOM_LEFT)
	pad.position = Vector2(20.0 * touch_scale, -controls_bottom_offset)
	pad.add_theme_constant_override("h_separation", int(6.0 * touch_scale))
	pad.add_theme_constant_override("v_separation", int(6.0 * touch_scale))
	root.add_child(pad)
	pad.add_child(_touch_spacer(direction_size))
	var forward := _touch_button("↑", "move_forward", direction_size)
	forward.name = "TouchMoveForward"
	pad.add_child(forward)
	pad.add_child(_touch_spacer(direction_size))
	var left := _touch_button("←", "move_left", direction_size)
	left.name = "TouchMoveLeft"
	pad.add_child(left)
	var back := _touch_button("↓", "move_back", direction_size)
	back.name = "TouchMoveBack"
	pad.add_child(back)
	var right := _touch_button("→", "move_right", direction_size)
	right.name = "TouchMoveRight"
	pad.add_child(right)
	var actions := VBoxContainer.new()
	actions.name = "TouchActions"
	actions.set_anchors_preset(Control.PRESET_BOTTOM_RIGHT)
	actions.position = Vector2(-action_size.x - 20.0 * touch_scale, -controls_bottom_offset)
	actions.add_theme_constant_override("separation", int(8.0 * touch_scale))
	root.add_child(actions)
	actions.add_child(_touch_button("SALTA", "jump", action_size))
	var sprint := _touch_button("CORRI", "sprint", action_size)
	sprint.name = "TouchSprint"
	actions.add_child(sprint)
	actions.add_child(_touch_button("USA", "interact", action_size))
	var pause := _menu_button("Ⅱ")
	pause.name = "TouchPause"
	pause.custom_minimum_size = action_size
	pause.pressed.connect(func() -> void: pause_requested.emit())
	actions.add_child(pause)


func _touch_spacer(size: Vector2 = Vector2(62.0, 62.0)) -> Control:
	var spacer := Control.new()
	spacer.custom_minimum_size = size
	return spacer


func _touch_button(caption: String, action: StringName, size: Vector2 = Vector2(62.0, 62.0)) -> Button:
	var button := Button.new()
	button.text = caption
	button.custom_minimum_size = size
	button.focus_mode = Control.FOCUS_NONE
	button.button_down.connect(_press_action.bind(action))
	button.button_up.connect(_release_action.bind(action))
	return button


func _press_action(action: StringName) -> void:
	if not _held_touch_actions.has(action):
		_held_touch_actions.append(action)
	Input.action_press(action)


func _release_action(action: StringName) -> void:
	_held_touch_actions.erase(action)
	Input.action_release(action)


func _release_all_touch_actions() -> void:
	for action in _held_touch_actions:
		Input.action_release(action)
	_held_touch_actions.clear()


func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_FOCUS_OUT:
		_release_all_touch_actions()


func set_prompt(value: String) -> void:
	if _prompt_label != null:
		_prompt_label.text = value

func show_message(value: String) -> void:
	if _message_label != null:
		_message_label.text = value

func set_paused(value: bool) -> void:
	if _pause_overlay != null:
		_pause_overlay.visible = value


func set_world_clock(value: String) -> void:
	if _clock_label != null:
		_clock_label.text = "Ora del mondo: " + value


func _selected_slot_id() -> String:
	if _slot_selector == null or _slot_selector.item_count == 0:
		return "slot-1"
	return str(_slot_selector.get_item_metadata(_slot_selector.selected))


func set_npc_status(value: String) -> void:
	if _npc_status_label != null:
		_npc_status_label.text = value


func get_npc_status() -> String:
	return _npc_status_label.text if _npc_status_label != null else ""


func set_needs_status(value: String) -> void:
	if _needs_label != null:
		_needs_label.text = value


func get_needs_status() -> String:
	return _needs_label.text if _needs_label != null else ""
