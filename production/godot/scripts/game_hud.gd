extends CanvasLayer
signal resume_requested
signal save_requested(slot_id: String)
signal load_requested(slot_id: String)
signal pause_requested
signal shop_requested
signal shop_purchase_requested(product_id: String)
signal shop_consume_requested(product_id: String)
signal inventory_consume_requested(product_id: String)
signal pantry_requested
signal pantry_store_requested(product_id: String, quantity: int)
signal pantry_take_requested(product_id: String, quantity: int)
signal shop_job_requested
signal shop_work_requested
signal shop_work_progress_requested
signal shop_work_toggle_requested
signal shop_work_submit_requested
signal social_dialogue_opened
signal social_dialogue_closed
signal social_action_requested(action_id: String)

var _slot_selector: OptionButton
var _hud_root: Control
var _hud_panel: PanelContainer
var _prompt_panel: PanelContainer
var _message_panel: PanelContainer
var _title_label: Label
var _help_label: Label
var _prompt_label: Label
var _message_label: Label
var _clock_label: Label
var _npc_status_label: Label
var _needs_label: Label
var _player_status_label: Label
var _pause_overlay: ColorRect
var _shop_button: Button
var _shop_panel: PanelContainer
var _inventory_button: Button
var _inventory_panel: PanelContainer
var _inventory_summary_label: Label
var _inventory_list: VBoxContainer
var _pantry_button: Button
var _pantry_panel: PanelContainer
var _pantry_summary_label: Label
var _pantry_list: VBoxContainer
var _shop_status_label: Label
var _shop_product_list: VBoxContainer
var _shop_buy_button: Button
var _shop_consume_button: Button
var _shop_job_status_label: Label
var _shop_job_button: Button
var _shop_work_button: Button
var _shop_work_toggle_button: Button
var _shop_work_submit_button: Button
var _social_dialogue_panel: PanelContainer
var _social_dialogue_heading: Label
var _social_relationship_label: Label
var _social_options: VBoxContainer
var _social_outcome_label: Label
var _social_action_buttons: Array[Button] = []
var _social_dialogue_context: Dictionary = {}
var _touch_pad: GridContainer
var _touch_actions: VBoxContainer
var _mobile_ui: bool = false
var _touch_scale: float = 1.0
var _controls_bottom_offset: float = 24.0
var _safe_insets: Vector4 = Vector4.ZERO
var _held_touch_actions: Array[StringName] = []

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	_mobile_ui = OS.has_feature("android") or OS.has_feature("ios")
	_build_interface()

func _build_interface() -> void:
	_hud_root = Control.new()
	_hud_root.name = "HUDRoot"
	_hud_root.set_anchors_preset(Control.PRESET_FULL_RECT)
	_hud_root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_hud_root)

	_hud_panel = PanelContainer.new()
	_hud_panel.name = "StatusPanel"
	_hud_panel.set_anchors_preset(Control.PRESET_TOP_LEFT)
	_hud_panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_hud_panel.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	_hud_panel.add_theme_stylebox_override(
		"panel",
		_make_panel_style(Color(0.018, 0.035, 0.052, 0.92), Color(0.22, 0.72, 0.78, 0.82), 15, 10)
	)
	_hud_root.add_child(_hud_panel)

	var status_stack := VBoxContainer.new()
	status_stack.name = "StatusStack"
	status_stack.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	status_stack.add_theme_constant_override("separation", 3)
	_hud_panel.add_child(status_stack)

	_title_label = Label.new()
	_title_label.name = "GameTitle"
	_title_label.text = "LIFE SIMULATION WORLD"
	_title_label.add_theme_color_override("font_color", Color(0.94, 0.98, 1.0))
	_title_label.add_theme_font_size_override("font_size", 16)
	status_stack.add_child(_title_label)

	_help_label = Label.new()
	_help_label.name = "ControlsHint"
	if _mobile_ui:
		_help_label.text = "Trascina a destra per guardarti intorno · Pad a sinistra · Azioni a destra"
	else:
		_help_label.text = "WASD: muovi · SHIFT: corri · SPAZIO: salta · E: interagisci · B: Market · I: zaino · P: dispensa · ESC: pausa"
	_help_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_help_label.add_theme_color_override("font_color", Color(0.76, 0.86, 0.91))
	_help_label.add_theme_font_size_override("font_size", 12)
	status_stack.add_child(_help_label)

	var separator := HSeparator.new()
	separator.add_theme_color_override("separator", Color(0.35, 0.59, 0.64, 0.65))
	status_stack.add_child(separator)

	_clock_label = Label.new()
	_clock_label.name = "ClockStatus"
	_clock_label.text = "ORA DEL MONDO  ·  --:--"
	_clock_label.add_theme_color_override("font_color", Color(1.0, 0.88, 0.62))
	_clock_label.add_theme_font_size_override("font_size", 13)
	status_stack.add_child(_clock_label)

	_npc_status_label = Label.new()
	_npc_status_label.name = "NPCStatus"
	_npc_status_label.text = "Luca · kernel non collegato"
	_npc_status_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_npc_status_label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_npc_status_label.add_theme_color_override("font_color", Color(0.91, 0.96, 1.0))
	_npc_status_label.add_theme_font_size_override("font_size", 13)
	status_stack.add_child(_npc_status_label)

	_needs_label = Label.new()
	_needs_label.name = "NeedsStatus"
	_needs_label.text = "Bisogni di Luca: in attesa del kernel"
	_needs_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_needs_label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_needs_label.add_theme_color_override("font_color", Color(0.76, 0.91, 0.82))
	_needs_label.add_theme_font_size_override("font_size", 12)
	status_stack.add_child(_needs_label)

	_player_status_label = Label.new()
	_player_status_label.name = "PlayerStatus"
	_player_status_label.text = "Tu · €50  ·  F 76  E 82  I 68  Sv 62  Soc 54"
	_player_status_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_player_status_label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_player_status_label.add_theme_color_override("font_color", Color(1.0, 0.86, 0.62))
	_player_status_label.add_theme_font_size_override("font_size", 12)
	status_stack.add_child(_player_status_label)

	var crosshair := Label.new()
	crosshair.name = "Crosshair"
	crosshair.text = "·"
	crosshair.set_anchors_preset(Control.PRESET_CENTER)
	crosshair.position = Vector2(-9.0, -22.0)
	crosshair.size = Vector2(18.0, 32.0)
	crosshair.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	crosshair.add_theme_color_override("font_color", Color(1.0, 1.0, 1.0, 0.95))
	crosshair.add_theme_font_size_override("font_size", 30)
	_hud_root.add_child(crosshair)

	_prompt_panel = PanelContainer.new()
	_prompt_panel.name = "InteractionPromptPanel"
	_prompt_panel.set_anchors_preset(Control.PRESET_CENTER_BOTTOM)
	_prompt_panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_prompt_panel.visible = false
	_prompt_panel.add_theme_stylebox_override(
		"panel",
		_make_panel_style(Color(0.018, 0.035, 0.052, 0.94), Color(0.93, 0.72, 0.36, 0.9), 13, 10)
	)
	_hud_root.add_child(_prompt_panel)
	_prompt_label = Label.new()
	_prompt_label.name = "InteractionPrompt"
	_prompt_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_prompt_label.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_prompt_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_prompt_label.add_theme_color_override("font_color", Color(1.0, 0.94, 0.76))
	_prompt_label.add_theme_font_size_override("font_size", 16)
	_prompt_panel.add_child(_prompt_label)

	_message_panel = PanelContainer.new()
	_message_panel.name = "FeedbackPanel"
	_message_panel.set_anchors_preset(Control.PRESET_CENTER_BOTTOM)
	_message_panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_message_panel.visible = false
	_message_panel.add_theme_stylebox_override(
		"panel",
		_make_panel_style(Color(0.018, 0.035, 0.052, 0.9), Color(0.3, 0.64, 0.71, 0.7), 12, 9)
	)
	_hud_root.add_child(_message_panel)
	_message_label = Label.new()
	_message_label.name = "FeedbackMessage"
	_message_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_message_label.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_message_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_message_label.add_theme_color_override("font_color", Color(0.94, 0.98, 1.0))
	_message_label.add_theme_font_size_override("font_size", 14)
	_message_panel.add_child(_message_label)

	_build_pause_menu(_hud_root)
	_build_social_dialogue_panel(_hud_root)
	_build_shop_panel(_hud_root)
	_build_inventory_panel(_hud_root)
	_build_pantry_panel(_hud_root)
	if _mobile_ui:
		_build_touch_controls(_hud_root)

	_hud_root.resized.connect(_layout_interface)
	_layout_interface()
	call_deferred("_layout_interface")

func _make_panel_style(background: Color, outline: Color, radius: int, margin: float) -> StyleBoxFlat:
	var style := StyleBoxFlat.new()
	style.bg_color = background
	style.border_color = outline
	style.set_border_width_all(1)
	style.set_corner_radius_all(radius)
	style.content_margin_left = margin
	style.content_margin_top = margin
	style.content_margin_right = margin
	style.content_margin_bottom = margin
	style.shadow_color = Color(0.0, 0.0, 0.0, 0.28)
	style.shadow_size = 8
	style.shadow_offset = Vector2(0.0, 3.0)
	return style

func _make_button_style(background: Color, outline: Color, radius: int = 10) -> StyleBoxFlat:
	var style := StyleBoxFlat.new()
	style.bg_color = background
	style.border_color = outline
	style.set_border_width_all(1)
	style.set_corner_radius_all(radius)
	style.content_margin_left = 12.0
	style.content_margin_top = 8.0
	style.content_margin_right = 12.0
	style.content_margin_bottom = 8.0
	return style

func _style_button(button: Button, touch_target: bool = false) -> void:
	var radius: int = 14 if touch_target else 9
	var normal := _make_button_style(Color(0.045, 0.085, 0.11, 0.96), Color(0.29, 0.59, 0.65, 0.92), radius)
	var hover := _make_button_style(Color(0.08, 0.17, 0.2, 0.99), Color(0.48, 0.83, 0.84, 1.0), radius)
	var pressed := _make_button_style(Color(0.12, 0.25, 0.27, 1.0), Color(0.96, 0.75, 0.38, 1.0), radius)
	button.add_theme_stylebox_override("normal", normal)
	button.add_theme_stylebox_override("hover", hover)
	button.add_theme_stylebox_override("pressed", pressed)
	button.add_theme_stylebox_override("focus", hover)
	button.add_theme_color_override("font_color", Color(0.94, 0.98, 1.0))
	button.add_theme_color_override("font_hover_color", Color(1.0, 1.0, 1.0))
	button.add_theme_color_override("font_pressed_color", Color(1.0, 0.91, 0.69))
	button.add_theme_color_override("font_disabled_color", Color(0.62, 0.69, 0.72))
	button.add_theme_font_size_override("font_size", 13 if touch_target else 14)

func _layout_interface() -> void:
	if _hud_root == null:
		return
	var viewport_size: Vector2 = get_viewport().get_visible_rect().size
	if viewport_size.x <= 0.0 or viewport_size.y <= 0.0:
		viewport_size = _hud_root.size
	if viewport_size.x <= 0.0 or viewport_size.y <= 0.0:
		return

	_hud_root.set_anchors_preset(Control.PRESET_FULL_RECT)
	_hud_root.offset_left = 0.0
	_hud_root.offset_top = 0.0
	_hud_root.offset_right = 0.0
	_hud_root.offset_bottom = 0.0
	_safe_insets = _safe_area_insets(viewport_size)
	var compact_mobile: bool = _mobile_ui and viewport_size.y < 520.0
	var usable_width: float = viewport_size.x - _safe_insets.x - _safe_insets.z
	var panel_width: float = minf(620.0, maxf(220.0, usable_width - 32.0))
	var panel_height: float = 136.0 if compact_mobile else 164.0
	_hud_panel.set_anchors_preset(Control.PRESET_TOP_LEFT)
	_hud_panel.position = Vector2(_safe_insets.x + 16.0, _safe_insets.y + 14.0)
	_hud_panel.custom_minimum_size = Vector2.ZERO
	_hud_panel.size = Vector2(panel_width, panel_height)
	_title_label.add_theme_font_size_override("font_size", 14 if compact_mobile else (15 if not _mobile_ui else 14))
	_help_label.visible = not compact_mobile
	_help_label.add_theme_font_size_override("font_size", 11 if _mobile_ui else 12)
	_clock_label.add_theme_font_size_override("font_size", 10 if compact_mobile else 11)
	_npc_status_label.add_theme_font_size_override("font_size", 12 if compact_mobile else 13)
	_needs_label.add_theme_font_size_override("font_size", 11 if compact_mobile else 12)
	_player_status_label.add_theme_font_size_override("font_size", 10 if compact_mobile else 12)
	_npc_status_label.custom_minimum_size = Vector2(0.0, 22.0 if compact_mobile else 28.0)
	_needs_label.custom_minimum_size = Vector2(0.0, 20.0 if compact_mobile else 22.0)
	_player_status_label.custom_minimum_size = Vector2(0.0, 18.0)

	if _touch_pad != null and _touch_actions != null:
		_touch_pad.set_anchors_preset(Control.PRESET_TOP_LEFT)
		_touch_actions.set_anchors_preset(Control.PRESET_TOP_LEFT)
		_touch_pad.mouse_filter = Control.MOUSE_FILTER_STOP
		_touch_actions.mouse_filter = Control.MOUSE_FILTER_STOP
		_touch_pad.z_index = 20
		_touch_actions.z_index = 20
		var usable_height: float = viewport_size.y - _safe_insets.y - _safe_insets.w
		_touch_scale = clampf(minf(usable_width / 390.0, usable_height / 720.0), 0.78, 1.12)
		var direction_size := Vector2(62.0, 62.0) * _touch_scale
		var action_size := Vector2(88.0, 48.0) * _touch_scale
		for child in _touch_pad.get_children():
			var control := child as Control
			if control != null:
				control.custom_minimum_size = direction_size
		for child in _touch_actions.get_children():
			var button := child as Button
			if button != null:
				button.custom_minimum_size = action_size
		_touch_pad.add_theme_constant_override("h_separation", roundi(6.0 * _touch_scale))
		_touch_pad.add_theme_constant_override("v_separation", roundi(6.0 * _touch_scale))
		_touch_actions.add_theme_constant_override("separation", roundi(8.0 * _touch_scale))
		var visible_action_count: int = 0
		for action_child in _touch_actions.get_children():
			var action_control := action_child as Control
			if action_control != null and action_control.visible:
				visible_action_count += 1
		var action_stack_height: float = float(visible_action_count) * action_size.y
		action_stack_height += float(maxi(0, visible_action_count - 1)) * 8.0 * _touch_scale
		_controls_bottom_offset = maxf(234.0 * _touch_scale, action_stack_height) + _safe_insets.w + 8.0
		var movement_pad_height: float = _touch_pad.get_combined_minimum_size().y
		_touch_pad.position = Vector2(
			18.0 + _safe_insets.x,
			viewport_size.y - _controls_bottom_offset - movement_pad_height
		)
		_touch_actions.position = Vector2(
			viewport_size.x - action_size.x - 18.0 - _safe_insets.z,
			viewport_size.y - _controls_bottom_offset - action_stack_height
		)
	else:
		_controls_bottom_offset = 24.0 + _safe_insets.w

	if _prompt_panel != null:
		var prompt_width: float = minf(560.0, maxf(220.0, usable_width - 32.0))
		var prompt_height: float = 46.0
		_prompt_panel.size = Vector2(prompt_width, prompt_height)
		_prompt_panel.position = Vector2(
			-prompt_width * 0.5,
			-_controls_bottom_offset - 14.0 - prompt_height
		)
	if _message_panel != null:
		var message_width: float = minf(700.0, maxf(220.0, usable_width - 32.0))
		var message_height: float = 40.0
		_message_panel.size = Vector2(message_width, message_height)
		_message_panel.position = Vector2(
			-message_width * 0.5,
			-_controls_bottom_offset - 14.0 - 46.0 - 8.0 - message_height
		)
	_layout_social_dialogue_panel(viewport_size)

func _safe_area_insets(viewport_size: Vector2) -> Vector4:
	if not _mobile_ui:
		return Vector4.ZERO
	return _map_safe_area_to_viewport(
		DisplayServer.get_display_safe_area(),
		DisplayServer.screen_get_size(),
		viewport_size
	)

func _map_safe_area_to_viewport(safe_rect: Rect2i, screen_size: Vector2i, viewport_size: Vector2) -> Vector4:
	if screen_size.x <= 0 or screen_size.y <= 0 or safe_rect.size.x <= 0 or safe_rect.size.y <= 0:
		return Vector4.ZERO
	var scale_x: float = viewport_size.x / float(screen_size.x)
	var scale_y: float = viewport_size.y / float(screen_size.y)
	var left: float = float(safe_rect.position.x) * scale_x
	var top: float = float(safe_rect.position.y) * scale_y
	var right: float = float(screen_size.x - safe_rect.position.x - safe_rect.size.x) * scale_x
	var bottom: float = float(screen_size.y - safe_rect.position.y - safe_rect.size.y) * scale_y
	return Vector4(
		clampf(left, 0.0, viewport_size.x * 0.2),
		clampf(top, 0.0, viewport_size.y * 0.2),
		clampf(right, 0.0, viewport_size.x * 0.2),
		clampf(bottom, 0.0, viewport_size.y * 0.2)
	)

func _build_pause_menu(root: Control) -> void:
	_pause_overlay = ColorRect.new()
	_pause_overlay.name = "PauseOverlay"
	_pause_overlay.color = Color(0.012, 0.025, 0.038, 0.84)
	_pause_overlay.set_anchors_preset(Control.PRESET_FULL_RECT)
	_pause_overlay.visible = false
	_pause_overlay.mouse_filter = Control.MOUSE_FILTER_STOP
	root.add_child(_pause_overlay)

	var panel := PanelContainer.new()
	panel.name = "PausePanel"
	panel.set_anchors_preset(Control.PRESET_CENTER)
	panel.position = Vector2(-185.0, -190.0)
	panel.custom_minimum_size = Vector2(370.0, 380.0)
	panel.add_theme_stylebox_override(
		"panel",
		_make_panel_style(Color(0.025, 0.05, 0.07, 0.98), Color(0.29, 0.62, 0.67, 0.95), 18, 18)
	)
	_pause_overlay.add_child(panel)

	var stack := VBoxContainer.new()
	stack.add_theme_constant_override("separation", 13)
	panel.add_child(stack)

	var heading := Label.new()
	heading.text = "PAUSA"
	heading.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	heading.add_theme_color_override("font_color", Color(0.94, 0.98, 1.0))
	heading.add_theme_font_size_override("font_size", 26)
	stack.add_child(heading)

	var resume := _menu_button("Riprendi")
	resume.pressed.connect(func() -> void: resume_requested.emit())
	stack.add_child(resume)

	var slot_label := Label.new()
	slot_label.text = "Slot di salvataggio"
	slot_label.add_theme_color_override("font_color", Color(0.82, 0.91, 0.94))
	stack.add_child(slot_label)

	_slot_selector = OptionButton.new()
	_slot_selector.custom_minimum_size = Vector2(300.0, 38.0)
	_slot_selector.add_theme_color_override("font_color", Color(0.94, 0.98, 1.0))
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
	hint.add_theme_color_override("font_color", Color(0.72, 0.82, 0.86))
	hint.add_theme_font_size_override("font_size", 12)
	stack.add_child(hint)

func quit_requested() -> void:
	get_tree().quit()

func _menu_button(caption: String) -> Button:
	var button := Button.new()
	button.text = caption
	button.custom_minimum_size = Vector2(300.0, 42.0)
	button.focus_mode = Control.FOCUS_NONE
	_style_button(button)
	return button

func _build_social_dialogue_panel(root: Control) -> void:
	_social_dialogue_panel = PanelContainer.new()
	_social_dialogue_panel.name = "SocialDialoguePanel"
	_social_dialogue_panel.set_anchors_preset(Control.PRESET_TOP_LEFT)
	_social_dialogue_panel.position = Vector2.ZERO
	_social_dialogue_panel.custom_minimum_size = Vector2(350.0, 540.0)
	_social_dialogue_panel.visible = false
	_social_dialogue_panel.mouse_filter = Control.MOUSE_FILTER_STOP
	_social_dialogue_panel.z_index = 45
	_social_dialogue_panel.add_theme_stylebox_override(
		"panel",
		_make_panel_style(Color(0.018, 0.035, 0.052, 0.985), Color(0.93, 0.72, 0.36, 0.98), 18, 14)
	)
	root.add_child(_social_dialogue_panel)

	var stack := VBoxContainer.new()
	stack.name = "SocialDialogueStack"
	stack.add_theme_constant_override("separation", 8)
	_social_dialogue_panel.add_child(stack)

	_social_dialogue_heading = Label.new()
	_social_dialogue_heading.name = "SocialDialogueHeading"
	_social_dialogue_heading.text = "CONVERSAZIONE"
	_social_dialogue_heading.add_theme_color_override("font_color", Color(1.0, 0.9, 0.68))
	_social_dialogue_heading.add_theme_font_size_override("font_size", 20)
	stack.add_child(_social_dialogue_heading)

	_social_relationship_label = Label.new()
	_social_relationship_label.name = "SocialRelationships"
	_social_relationship_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_social_relationship_label.add_theme_color_override("font_color", Color(0.86, 0.93, 0.96))
	_social_relationship_label.add_theme_font_size_override("font_size", 12)
	_social_relationship_label.custom_minimum_size = Vector2(0.0, 54.0)
	stack.add_child(_social_relationship_label)

	var options_scroll := ScrollContainer.new()
	options_scroll.name = "SocialOptionsScroll"
	options_scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	options_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	options_scroll.custom_minimum_size = Vector2(0.0, 270.0)
	stack.add_child(options_scroll)

	_social_options = VBoxContainer.new()
	_social_options.name = "SocialOptions"
	_social_options.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_social_options.add_theme_constant_override("separation", 6)
	options_scroll.add_child(_social_options)

	_social_outcome_label = Label.new()
	_social_outcome_label.name = "SocialDialogueOutcome"
	_social_outcome_label.text = "Scegli come vuoi interagire."
	_social_outcome_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_social_outcome_label.add_theme_color_override("font_color", Color(1.0, 0.86, 0.62))
	_social_outcome_label.add_theme_font_size_override("font_size", 13)
	stack.add_child(_social_outcome_label)

	var close := _menu_button("Termina conversazione")
	close.name = "SocialDialogueClose"
	close.custom_minimum_size = Vector2(0.0, 44.0)
	close.focus_mode = Control.FOCUS_ALL
	close.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	close.pressed.connect(close_social_dialogue)
	stack.add_child(close)


func _layout_social_dialogue_panel(viewport_size: Vector2) -> void:
	if _social_dialogue_panel == null:
		return
	var width: float = minf(470.0, maxf(300.0, viewport_size.x - 24.0))
	var height: float = minf(620.0, maxf(420.0, viewport_size.y - 32.0))
	_social_dialogue_panel.custom_minimum_size = Vector2(width, height)
	_social_dialogue_panel.size = Vector2(width, height)
	_social_dialogue_panel.position = Vector2(
		(viewport_size.x - width) * 0.5,
		(viewport_size.y - height) * 0.5
	)


func open_social_dialogue(context: Dictionary) -> void:
	set_shop_panel_visible(false)
	set_inventory_panel_visible(false)
	set_pantry_panel_visible(false)
	_message_panel.visible = false
	set_prompt("")
	_social_dialogue_panel.visible = true
	_render_social_dialogue(context, "Scegli come vuoi interagire.", {})
	_layout_social_dialogue_panel(get_viewport().get_visible_rect().size)
	social_dialogue_opened.emit()


func update_social_dialogue(context: Dictionary, feedback: String, previous_context: Dictionary = {}) -> void:
	if _social_dialogue_panel == null or not _social_dialogue_panel.visible:
		return
	_render_social_dialogue(context, feedback, previous_context)


func get_social_dialogue_context() -> Dictionary:
	return _social_dialogue_context.duplicate(true)


func is_social_dialogue_open() -> bool:
	return _social_dialogue_panel != null and _social_dialogue_panel.visible


func set_social_dialogue_pending(action_id: String) -> void:
	if _social_outcome_label != null:
		_social_outcome_label.text = "Luca sta rispondendo..."
	for button in _social_action_buttons:
		button.disabled = true


func close_social_dialogue() -> void:
	if _social_dialogue_panel == null or not _social_dialogue_panel.visible:
		return
	_social_dialogue_panel.visible = false
	_social_action_buttons.clear()
	social_dialogue_closed.emit()


func _render_social_dialogue(context: Dictionary, feedback: String, previous_context: Dictionary) -> void:
	_social_dialogue_context = context.duplicate(true)
	var actor: Dictionary = context.get("actor", {})
	var target: Dictionary = context.get("target", {})
	var actor_to_target: Dictionary = context.get("actor_to_target", {})
	var target_to_actor: Dictionary = context.get("target_to_actor", {})
	var actor_name: String = str(actor.get("name", "Tu"))
	var target_name: String = str(target.get("name", "Persona"))
	_social_dialogue_heading.text = "CONVERSAZIONE · " + target_name.to_upper()
	var co_located: bool = bool(context.get("co_located", false))
	var relation_text := "Fiducia: %s → %s %d/100 · %s → %s %d/100" % [
		actor_name, target_name, int(actor_to_target.get("trust", 50)),
		target_name, actor_name, int(target_to_actor.get("trust", 50))
	]
	relation_text += "\nFamiliarità: %d / %d · Affetto: %d / %d · Rispetto: %d / %d" % [
		int(actor_to_target.get("familiarity", 0)), int(target_to_actor.get("familiarity", 0)),
		int(actor_to_target.get("affection", 0)), int(target_to_actor.get("affection", 0)),
		int(actor_to_target.get("respect", 0)), int(target_to_actor.get("respect", 0))
	]
	if not co_located:
		relation_text += "\nNon siete nello stesso luogo: le scelte in presenza sono disabilitate."
	_social_relationship_label.text = relation_text

	var outcome_text := feedback
	var relationship_changes := _describe_relationship_changes(previous_context, context, actor_name, target_name)
	if not relationship_changes.is_empty() and not previous_context.is_empty():
		outcome_text += "\nRapporti aggiornati dal kernel: " + relationship_changes
	_social_outcome_label.text = outcome_text

	for child in _social_options.get_children():
		_social_options.remove_child(child)
		child.queue_free()
	_social_action_buttons.clear()
	var presentation := {
		"greet": ["Saluta", "Un saluto cordiale."],
		"small_talk": ["Fai conversazione", "Scambia qualche parola."],
		"compliment": ["Fai un complimento", "Riconosci qualcosa di positivo."],
		"offer_help": ["Offri aiuto", "Proponi una mano concreta."],
		"argue": ["Esprimi un dissenso", "Un confronto può creare tensione."],
		"apologize": ["Chiedi scusa", "Riconosci un possibile torto."],
		"ask_favor": ["Chiedi un favore", "Chiedi a Luca un aiuto concreto."],
		"invite": ["Invita a fare qualcosa", "Proponi un'attività insieme."]
	}
	for option_value in context.get("options", []):
		var option: Dictionary = option_value
		var action_id: String = str(option.get("action_id", ""))
		if not presentation.has(action_id):
			continue
		var descriptor: Array = presentation[action_id]
		var label_text: String = str(descriptor[0])
		var available: bool = bool(option.get("available", false))
		var reason: String = str(option.get("reason", ""))
		if not available and reason == "trust_required":
			label_text += " · fiducia %d/%d" % [
				int(option.get("current_target_trust", 0)),
				int(option.get("required_trust", 0))
			]
		elif not available and reason == "not_colocated":
			label_text += " · non qui"
		var button := _menu_button(label_text)
		button.name = "SocialAction_" + action_id
		button.custom_minimum_size = Vector2(0.0, 44.0)
		button.focus_mode = Control.FOCUS_ALL
		button.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		button.disabled = not available
		button.tooltip_text = str(descriptor[1])
		if reason == "trust_required":
			button.tooltip_text += " Fiducia necessaria: %d/100." % int(option.get("required_trust", 0))
		elif reason == "not_colocated":
			button.tooltip_text += " Devi essere nello stesso luogo."
		button.pressed.connect(_on_social_action_pressed.bind(action_id))
		_social_options.add_child(button)
		_social_action_buttons.append(button)


func _on_social_action_pressed(action_id: String) -> void:
	for button in _social_action_buttons:
		button.disabled = true
	social_action_requested.emit(action_id)


func _describe_relationship_changes(
	previous_context: Dictionary, context: Dictionary, actor_name: String, target_name: String,
) -> String:
	if previous_context.is_empty():
		return ""
	var changes: PackedStringArray = []
	var dimensions := {
		"trust": "fiducia",
		"respect": "rispetto",
		"familiarity": "familiarità",
		"affection": "affetto",
		"romance": "romanticismo",
		"rivalry": "rivalità",
	}
	for direction in ["actor_to_target", "target_to_actor"]:
		var before_values: Dictionary = previous_context.get(direction, {})
		var after_values: Dictionary = context.get(direction, {})
		var arrow_text: String = actor_name + " → " + target_name if direction == "actor_to_target" else target_name + " → " + actor_name
		for dimension in dimensions.keys():
			var before_value: int = int(before_values.get(dimension, 0))
			var after_value: int = int(after_values.get(dimension, before_value))
			var delta: int = after_value - before_value
			if delta == 0:
				continue
			var sign_text: String = "+" if delta > 0 else ""
			changes.append("%s %s %s%d" % [arrow_text, dimensions[dimension], sign_text, delta])
	return " · ".join(changes)


func _build_shop_panel(root: Control) -> void:
	_shop_button = Button.new()
	_shop_button.name = "ShopButton"
	_shop_button.text = "NEGOZIO  [B]"
	_shop_button.set_anchors_preset(Control.PRESET_TOP_RIGHT)
	_shop_button.position = Vector2(-190.0, 18.0)
	_shop_button.custom_minimum_size = Vector2(172.0, 44.0)
	_shop_button.visible = false
	_style_button(_shop_button)
	_shop_button.pressed.connect(func() -> void: shop_requested.emit())
	root.add_child(_shop_button)

	_shop_panel = PanelContainer.new()
	_shop_panel.name = "ShopPanel"
	_shop_panel.set_anchors_preset(Control.PRESET_CENTER)
	_shop_panel.position = Vector2(-230.0, -210.0)
	_shop_panel.custom_minimum_size = Vector2(440.0, 430.0)
	_shop_panel.visible = false
	_shop_panel.mouse_filter = Control.MOUSE_FILTER_STOP
	_shop_panel.z_index = 30
	_shop_panel.add_theme_stylebox_override(
		"panel",
		_make_panel_style(Color(0.018, 0.035, 0.052, 0.98), Color(0.93, 0.72, 0.36, 0.95), 16, 16)
	)
	root.add_child(_shop_panel)
	var stack := VBoxContainer.new()
	stack.name = "ShopStack"
	stack.add_theme_constant_override("separation", 10)
	_shop_panel.add_child(stack)
	var heading := Label.new()
	heading.text = "MARKET  ·  NEGOZIO DI QUARTIERE"
	heading.add_theme_color_override("font_color", Color(1.0, 0.9, 0.68))
	heading.add_theme_font_size_override("font_size", 17)
	stack.add_child(heading)
	_shop_status_label = Label.new()
	_shop_status_label.name = "ShopStatus"
	_shop_status_label.text = "Catalogo in attesa del kernel."
	_shop_status_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_shop_status_label.add_theme_color_override("font_color", Color(0.9, 0.95, 0.97))
	stack.add_child(_shop_status_label)
	_shop_product_list = VBoxContainer.new()
	_shop_product_list.name = "ShopProductList"
	_shop_product_list.add_theme_constant_override("separation", 6)
	stack.add_child(_shop_product_list)
	_shop_job_status_label = Label.new()
	_shop_job_status_label.name = "ShopJobStatus"
	_shop_job_status_label.text = "Opportunità di lavoro: assistente Market · €12,50/ora."
	_shop_job_status_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_shop_job_status_label.add_theme_color_override("font_color", Color(0.95, 0.88, 0.72))
	stack.add_child(_shop_job_status_label)
	_shop_job_button = _menu_button("Accetta lavoro · assistente Market")
	_shop_job_button.name = "ShopAcceptJob"
	_shop_job_button.pressed.connect(func() -> void: shop_job_requested.emit())
	stack.add_child(_shop_job_button)
	_shop_work_button = _menu_button("Avvia turno · 60 minuti")
	_shop_work_button.name = "ShopStartWork"
	_shop_work_button.visible = false
	_shop_work_button.pressed.connect(func() -> void: shop_work_requested.emit())
	stack.add_child(_shop_work_button)
	_shop_work_toggle_button = _menu_button("Pausa turno")
	_shop_work_toggle_button.name = "ShopToggleWork"
	_shop_work_toggle_button.visible = false
	_shop_work_toggle_button.pressed.connect(func() -> void: shop_work_toggle_requested.emit())
	stack.add_child(_shop_work_toggle_button)
	_shop_work_submit_button = _menu_button("Consegna e ricevi il pagamento")
	_shop_work_submit_button.name = "ShopSubmitWork"
	_shop_work_submit_button.visible = false
	_shop_work_submit_button.pressed.connect(func() -> void: shop_work_submit_requested.emit())
	stack.add_child(_shop_work_submit_button)
	_shop_work_button.text = "Avvia turno · 60 minuti"
	var close := _menu_button("Chiudi")
	close.pressed.connect(func() -> void: set_shop_panel_visible(false))
	stack.add_child(close)

func _build_inventory_panel(root: Control) -> void:
	_inventory_button = Button.new()
	_inventory_button.name = "InventoryButton"
	_inventory_button.text = "INVENTARIO  [I]"
	_inventory_button.set_anchors_preset(Control.PRESET_TOP_RIGHT)
	_inventory_button.position = Vector2(-190.0, 70.0)
	_inventory_button.custom_minimum_size = Vector2(172.0, 44.0)
	_inventory_button.visible = false
	_style_button(_inventory_button)
	_inventory_button.pressed.connect(func() -> void:
		set_inventory_panel_visible(not _inventory_panel.visible)
	)
	root.add_child(_inventory_button)

	_inventory_panel = PanelContainer.new()
	_inventory_panel.name = "InventoryPanel"
	_inventory_panel.set_anchors_preset(Control.PRESET_CENTER)
	_inventory_panel.position = Vector2(-220.0, -150.0)
	_inventory_panel.custom_minimum_size = Vector2(440.0, 300.0)
	_inventory_panel.visible = false
	_inventory_panel.mouse_filter = Control.MOUSE_FILTER_STOP
	_inventory_panel.z_index = 31
	_inventory_panel.add_theme_stylebox_override(
		"panel",
		_make_panel_style(Color(0.018, 0.035, 0.052, 0.98), Color(0.29, 0.72, 0.66, 0.95), 16, 16)
	)
	root.add_child(_inventory_panel)
	var stack := VBoxContainer.new()
	stack.name = "InventoryStack"
	stack.add_theme_constant_override("separation", 9)
	_inventory_panel.add_child(stack)
	var heading := Label.new()
	heading.text = "ZAINO  ·  INVENTARIO PERSONALE"
	heading.add_theme_color_override("font_color", Color(0.72, 0.94, 0.84))
	heading.add_theme_font_size_override("font_size", 17)
	stack.add_child(heading)
	_inventory_summary_label = Label.new()
	_inventory_summary_label.name = "InventorySummary"
	_inventory_summary_label.text = "In attesa dei dati del kernel."
	_inventory_summary_label.add_theme_color_override("font_color", Color(0.9, 0.95, 0.97))
	stack.add_child(_inventory_summary_label)
	var scroll := ScrollContainer.new()
	scroll.name = "InventoryScroll"
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	scroll.custom_minimum_size = Vector2(0.0, 150.0)
	stack.add_child(scroll)
	_inventory_list = VBoxContainer.new()
	_inventory_list.name = "InventoryItems"
	_inventory_list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_inventory_list.add_theme_constant_override("separation", 5)
	scroll.add_child(_inventory_list)
	var close := _menu_button("Chiudi inventario")
	close.pressed.connect(func() -> void: set_inventory_panel_visible(false))
	stack.add_child(close)

func set_inventory_panel_visible(value: bool) -> void:
	if _inventory_panel != null:
		_inventory_panel.visible = value
	if value:
		if _shop_panel != null:
			_shop_panel.visible = false
		if _pantry_panel != null:
			_pantry_panel.visible = false
	_layout_interface()

func set_pantry_panel_visible(value: bool) -> void:
	if _pantry_panel != null:
		_pantry_panel.visible = value
	if value:
		if _shop_panel != null:
			_shop_panel.visible = false
		if _inventory_panel != null:
			_inventory_panel.visible = false
		pantry_requested.emit()
	_layout_interface()

func set_player_inventory(items: Array, carried_weight_grams: int, capacity_grams: int) -> void:
	if _inventory_button == null or _inventory_list == null:
		return
	_inventory_button.visible = true
	var touch_inventory := get_node_or_null("HUDRoot/TouchActions/TouchInventory") as Button
	var touch_visibility_changed := touch_inventory != null and not touch_inventory.visible
	if touch_inventory != null:
		touch_inventory.visible = true
	var safe_capacity: int = maxi(1, capacity_grams)
	var weight_text := "%.2f / %.2f kg" % [float(carried_weight_grams) / 1000.0, float(safe_capacity) / 1000.0]
	var load_percent: int = roundi(100.0 * float(carried_weight_grams) / float(safe_capacity))
	_inventory_summary_label.text = "Peso trasportato: %s  ·  %d%%" % [weight_text, load_percent]
	for child in _inventory_list.get_children():
		_inventory_list.remove_child(child)
		child.queue_free()
	if items.is_empty():
		var empty := Label.new()
		empty.name = "InventoryEmpty"
		empty.text = "Zaino vuoto. Gli acquisti e gli oggetti raccolti appariranno qui."
		empty.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		empty.add_theme_color_override("font_color", Color(0.76, 0.86, 0.91))
		_inventory_list.add_child(empty)
	else:
		for item_value in items:
			if typeof(item_value) != TYPE_DICTIONARY:
				continue
			var item: Dictionary = item_value
			var product_id := str(item.get("product_id", ""))
			if product_id.is_empty():
				continue
			var row := HBoxContainer.new()
			row.name = "InventoryItem_" + product_id.replace("-", "_")
			_inventory_list.add_child(row)
			var details := Label.new()
			details.text = "%s  ×%d" % [str(item.get("name", product_id)), int(item.get("quantity", 0))]
			details.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			details.add_theme_color_override("font_color", Color(0.94, 0.98, 1.0))
			row.add_child(details)
			var weight := Label.new()
			weight.text = "%d g cad." % int(item.get("weight_grams", 0))
			weight.add_theme_color_override("font_color", Color(0.72, 0.84, 0.87))
			row.add_child(weight)
			var store_item := _menu_button("Riponi")
			store_item.name = "InventoryStore_" + product_id.replace("-", "_")
			store_item.custom_minimum_size = Vector2(76.0, 36.0)
			store_item.disabled = _pantry_button == null or not _pantry_button.visible or int(item.get("quantity", 0)) <= 0
			store_item.pressed.connect(func() -> void: pantry_store_requested.emit(product_id, 1))
			var store_all_quantity: int = int(item.get("quantity", 0))
			if store_all_quantity > 1:
				var store_all := _menu_button("Tutti")
				store_all.name = "InventoryStoreAll_" + product_id.replace("-", "_")
				store_all.custom_minimum_size = Vector2(62.0, 36.0)
				store_all.disabled = store_item.disabled
				store_all.tooltip_text = "Riponi tutti gli esemplari disponibili"
				store_all.pressed.connect(func() -> void: pantry_store_requested.emit(product_id, store_all_quantity))
				row.add_child(store_all)
			row.add_child(store_item)
			if str(item.get("category", "")) == "food":
				var use_item := _menu_button("Usa")
				use_item.name = "InventoryUse_" + product_id.replace("-", "_")
				use_item.custom_minimum_size = Vector2(62.0, 36.0)
				use_item.disabled = int(item.get("quantity", 0)) <= 0
				use_item.pressed.connect(func() -> void: inventory_consume_requested.emit(product_id))
				row.add_child(use_item)
	if touch_visibility_changed:
		_layout_interface()

func set_pantry_available(value: bool) -> void:
	if _pantry_button != null:
		_pantry_button.visible = value
	var touch_pantry := get_node_or_null("HUDRoot/TouchActions/TouchPantry") as Button
	if touch_pantry != null:
		touch_pantry.visible = value
	if not value and _pantry_panel != null:
		_pantry_panel.visible = false

func set_pantry_contents(items: Array, stored_weight_grams: int, capacity_grams: int) -> void:
	if _pantry_list == null or _pantry_summary_label == null:
		return
	_pantry_summary_label.text = "Peso: %.2f / %.2f kg" % [float(stored_weight_grams) / 1000.0, float(maxi(1, capacity_grams)) / 1000.0]
	for child in _pantry_list.get_children():
		_pantry_list.remove_child(child)
		child.queue_free()
	if items.is_empty():
		var empty := Label.new()
		empty.text = "Dispensa vuota. Riponi qui gli oggetti dello zaino."
		empty.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		_pantry_list.add_child(empty)
		return
	for item_value in items:
		if typeof(item_value) != TYPE_DICTIONARY:
			continue
		var item: Dictionary = item_value
		var product_id := str(item.get("product_id", ""))
		if product_id.is_empty() or int(item.get("quantity", 0)) <= 0:
			continue
		var row := HBoxContainer.new()
		row.name = "PantryItem_" + product_id.replace("-", "_")
		_pantry_list.add_child(row)
		var details := Label.new()
		details.text = "%s  ×%d" % [str(item.get("name", product_id)), int(item.get("quantity", 0))]
		details.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		details.add_theme_color_override("font_color", Color(0.94, 0.98, 1.0))
		row.add_child(details)
		var take := _menu_button("Prendi")
		take.name = "PantryTake_" + product_id.replace("-", "_")
		take.custom_minimum_size = Vector2(76.0, 36.0)
		take.pressed.connect(func() -> void: pantry_take_requested.emit(product_id, 1))
		row.add_child(take)
		var take_all_quantity: int = int(item.get("quantity", 0))
		if take_all_quantity > 1:
			var take_all := _menu_button("Tutti")
			take_all.name = "PantryTakeAll_" + product_id.replace("-", "_")
			take_all.custom_minimum_size = Vector2(62.0, 36.0)
			take_all.tooltip_text = "Preleva tutti gli esemplari conservati"
			take_all.pressed.connect(func() -> void: pantry_take_requested.emit(product_id, take_all_quantity))
			row.add_child(take_all)

func _build_pantry_panel(root: Control) -> void:
	_pantry_button = _menu_button("DISPENSA  [P]")
	_pantry_button.name = "PantryButton"
	_pantry_button.set_anchors_preset(Control.PRESET_TOP_RIGHT)
	_pantry_button.position = Vector2(-190.0, 122.0)
	_pantry_button.custom_minimum_size = Vector2(172.0, 44.0)
	_pantry_button.visible = false
	_pantry_button.pressed.connect(func() -> void: set_pantry_panel_visible(not _pantry_panel.visible))
	root.add_child(_pantry_button)
	_pantry_panel = PanelContainer.new()
	_pantry_panel.name = "PantryPanel"
	_pantry_panel.set_anchors_preset(Control.PRESET_CENTER)
	_pantry_panel.position = Vector2(-225.0, -180.0)
	_pantry_panel.custom_minimum_size = Vector2(450.0, 360.0)
	_pantry_panel.visible = false
	_pantry_panel.mouse_filter = Control.MOUSE_FILTER_STOP
	_pantry_panel.z_index = 32
	_pantry_panel.add_theme_stylebox_override("panel", _make_panel_style(Color(0.018, 0.035, 0.052, 0.98), Color(0.78, 0.65, 0.38, 0.95), 16, 16))
	root.add_child(_pantry_panel)
	var stack := VBoxContainer.new()
	stack.name = "PantryStack"
	stack.add_theme_constant_override("separation", 8)
	_pantry_panel.add_child(stack)
	var heading := Label.new()
	heading.text = "DISPENSA DI CASA  ·  DEPOSITO PERSONALE"
	heading.add_theme_color_override("font_color", Color(1.0, 0.88, 0.62))
	stack.add_child(heading)
	_pantry_summary_label = Label.new()
	_pantry_summary_label.name = "PantrySummary"
	_pantry_summary_label.text = "In attesa dei dati del kernel."
	stack.add_child(_pantry_summary_label)
	var scroll := ScrollContainer.new()
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	scroll.custom_minimum_size = Vector2(0.0, 190.0)
	stack.add_child(scroll)
	_pantry_list = VBoxContainer.new()
	_pantry_list.name = "PantryItems"
	_pantry_list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_pantry_list.add_theme_constant_override("separation", 5)
	scroll.add_child(_pantry_list)
	var close := _menu_button("Chiudi dispensa")
	close.pressed.connect(func() -> void: set_pantry_panel_visible(false))
	stack.add_child(close)

func set_shop_available(value: bool) -> void:
	if _shop_button != null:
		_shop_button.visible = value
	var touch_shop := get_node_or_null("HUDRoot/TouchActions/TouchShop") as Button
	if touch_shop != null:
		touch_shop.visible = value
	if not value:
		set_shop_panel_visible(false)

func set_shop_products(products: Array, inventory: Dictionary, is_open: bool) -> void:
	if _shop_product_list == null:
		return
	for child in _shop_product_list.get_children():
		_shop_product_list.remove_child(child)
		child.queue_free()
	_shop_buy_button = null
	_shop_consume_button = null
	for product_value in products:
		if typeof(product_value) != TYPE_DICTIONARY:
			continue
		var product: Dictionary = product_value
		var product_id := str(product.get("product_id", ""))
		if product_id.is_empty():
			continue
		var owned := int(inventory.get(product_id, 0))
		var stock := int(product.get("stock_quantity", 0))
		var price := int(product.get("unit_price_cents", 0))
		var row := HBoxContainer.new()
		row.name = "ShopProduct_" + product_id.replace("-", "_")
		row.add_theme_constant_override("separation", 6)
		_shop_product_list.add_child(row)
		var details := Label.new()
		details.text = "%s  €%.2f\nStock %d · Posseduti %d" % [str(product.get("name", product_id)), float(price) / 100.0, stock, owned]
		details.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		details.custom_minimum_size = Vector2(0.0, 42.0)
		details.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		details.add_theme_font_size_override("font_size", 12)
		row.add_child(details)
		var buy := _menu_button("Compra")
		buy.name = "ShopBuyGroceries" if product_id == "product-groceries" else "ShopBuy_" + product_id.replace("-", "_")
		buy.custom_minimum_size = Vector2(72.0, 40.0)
		buy.disabled = not is_open or stock <= 0
		buy.pressed.connect(_on_product_purchase.bind(product_id))
		row.add_child(buy)
		if str(product.get("category", "")) == "food":
			var consume := _menu_button("Usa")
			consume.name = "ShopConsumeGroceries" if product_id == "product-groceries" else "ShopConsume_" + product_id.replace("-", "_")
			consume.custom_minimum_size = Vector2(68.0, 40.0)
			consume.disabled = owned <= 0
			consume.pressed.connect(_on_product_consume.bind(product_id))
			row.add_child(consume)
		if product_id == "product-groceries":
			_shop_buy_button = buy
			_shop_consume_button = row.get_node_or_null("ShopConsumeGroceries") as Button


func _on_product_purchase(product_id: String) -> void:
	shop_purchase_requested.emit(product_id)


func _on_product_consume(product_id: String) -> void:
	shop_consume_requested.emit(product_id)


func set_shop_catalog(is_open: bool, product_name: String, price_cents: int, stock: int, owned: int) -> void:
	if _shop_status_label == null:
		return
	var price_text := "€%.2f" % (float(price_cents) / 100.0)
	_shop_status_label.text = "%s\n%s · %s · disponibilità %d · nel tuo inventario %d" % [
		"APERTO" if is_open else "CHIUSO",
		product_name,
		price_text,
		stock,
		owned
	]

func set_shop_employment(job_id: String, active_tasks: Array) -> void:
	if _shop_job_status_label == null:
		return
	var employed := job_id == "job-market-clerk"
	_shop_job_button.visible = not employed
	_shop_work_button.visible = false
	_shop_work_toggle_button.visible = false
	_shop_work_submit_button.visible = false
	if not employed:
		_shop_job_status_label.text = "Opportunità: assistente Market · €12,50/ora · nessuna esperienza richiesta."
		return
	_shop_job_status_label.text = "Contratto attivo: assistente Market · €12,50/ora."
	if active_tasks.is_empty():
		_shop_work_button.visible = true
		_shop_work_button.text = "Avvia turno · 60 minuti"
		return
	var task: Dictionary = active_tasks[0]
	var status := str(task.get("status", ""))
	var elapsed := int(task.get("elapsed_minutes", 0))
	var planned := int(task.get("planned_minutes", 60))
	_shop_job_status_label.text = "Turno %s · %d/%d minuti." % [status, elapsed, planned]
	if status == "offered":
		_shop_work_button.visible = true
		_shop_work_button.text = "Inizia turno"
	elif status == "in_progress":
		if elapsed < planned:
			_shop_work_button.visible = true
			_shop_work_button.text = "Lavora altri 15 min"
			_shop_work_button.disabled = false
		else:
			_shop_work_submit_button.visible = true
		_shop_work_toggle_button.visible = true
		_shop_work_toggle_button.text = "Metti in pausa"
	elif status == "paused":
		_shop_work_toggle_button.visible = true
		_shop_work_toggle_button.text = "Riprendi turno"
	elif status == "submitted":
		_shop_work_submit_button.visible = true

func set_shop_panel_visible(value: bool) -> void:
	if _shop_panel != null:
		_shop_panel.visible = value
	if value and _inventory_panel != null:
		_inventory_panel.visible = false
	_layout_interface()

func _build_touch_controls(root: Control) -> void:
	_touch_pad = GridContainer.new()
	_touch_pad.name = "TouchMovementPad"
	_touch_pad.columns = 3
	_touch_pad.set_anchors_preset(Control.PRESET_BOTTOM_LEFT)
	_touch_pad.mouse_filter = Control.MOUSE_FILTER_STOP
	_touch_pad.z_index = 20
	root.add_child(_touch_pad)
	_touch_pad.add_child(_touch_spacer())
	var forward := _touch_button("↑", "move_forward")
	forward.name = "TouchMoveForward"
	_touch_pad.add_child(forward)
	_touch_pad.add_child(_touch_spacer())
	var left := _touch_button("←", "move_left")
	left.name = "TouchMoveLeft"
	_touch_pad.add_child(left)
	var back := _touch_button("↓", "move_back")
	back.name = "TouchMoveBack"
	_touch_pad.add_child(back)
	var right := _touch_button("→", "move_right")
	right.name = "TouchMoveRight"
	_touch_pad.add_child(right)

	_touch_actions = VBoxContainer.new()
	_touch_actions.name = "TouchActions"
	_touch_actions.set_anchors_preset(Control.PRESET_BOTTOM_RIGHT)
	_touch_actions.mouse_filter = Control.MOUSE_FILTER_STOP
	_touch_actions.z_index = 20
	root.add_child(_touch_actions)
	_touch_actions.add_child(_touch_button("SALTA", "jump"))
	var sprint := _touch_button("CORRI", "sprint")
	sprint.name = "TouchSprint"
	_touch_actions.add_child(sprint)
	_touch_actions.add_child(_touch_button("ZOOM +", "camera_zoom_in"))
	_touch_actions.add_child(_touch_button("ZOOM −", "camera_zoom_out"))
	_touch_actions.add_child(_touch_button("USA", "interact"))
	var inventory := _menu_button("ZAINO")
	inventory.name = "TouchInventory"
	inventory.visible = false
	inventory.pressed.connect(func() -> void:
		set_inventory_panel_visible(not _inventory_panel.visible)
	)
	_touch_actions.add_child(inventory)
	var pantry := _menu_button("DISPENSA")
	pantry.name = "TouchPantry"
	pantry.visible = false
	pantry.pressed.connect(func() -> void: set_pantry_panel_visible(not _pantry_panel.visible))
	_touch_actions.add_child(pantry)
	var shop := _menu_button("NEGOZIO")
	shop.name = "TouchShop"
	shop.visible = false
	shop.pressed.connect(func() -> void: shop_requested.emit())
	_touch_actions.add_child(shop)
	var pause := _menu_button("Ⅱ")
	pause.name = "TouchPause"
	pause.pressed.connect(func() -> void: pause_requested.emit())
	_touch_actions.add_child(pause)

func _touch_spacer() -> Control:
	var spacer := Control.new()
	spacer.mouse_filter = Control.MOUSE_FILTER_IGNORE
	spacer.custom_minimum_size = Vector2(62.0, 62.0)
	return spacer

func _touch_button(caption: String, action: StringName) -> Button:
	var button := Button.new()
	button.text = caption
	button.custom_minimum_size = Vector2(88.0, 48.0) if action not in [&"move_forward", &"move_back", &"move_left", &"move_right"] else Vector2(62.0, 62.0)
	button.focus_mode = Control.FOCUS_NONE
	button.mouse_filter = Control.MOUSE_FILTER_STOP
	button.z_index = 21
	_style_button(button, true)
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
		_prompt_panel.visible = not value.is_empty()

func show_message(value: String) -> void:
	if _message_label != null:
		_message_label.text = value
		_message_panel.visible = not value.is_empty()

func set_paused(value: bool) -> void:
	if _pause_overlay != null:
		_pause_overlay.visible = value

func set_world_clock(value: String) -> void:
	if _clock_label != null:
		_clock_label.text = "ORA DEL MONDO  ·  " + value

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

func set_player_status(value: String) -> void:
	if _player_status_label != null:
		_player_status_label.text = value

func get_player_status() -> String:
	return _player_status_label.text if _player_status_label != null else ""
