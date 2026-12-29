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
signal storage_container_selected(container_id: String)
signal storage_store_requested(container_id: String, product_id: String, quantity: int)
signal storage_take_requested(container_id: String, product_id: String, quantity: int)
signal shop_job_requested
signal shop_work_requested
signal shop_work_progress_requested
signal shop_work_toggle_requested
signal shop_work_submit_requested
signal social_dialogue_opened
signal social_dialogue_closed
signal social_action_requested(action_id: String)
signal player_activity_requested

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
var _player_activity_button: Button
var _player_activity_hint_label: Label
var _player_activity_hint_panel: PanelContainer
var _day_guidance_panel: PanelContainer
var _day_guidance_title: Label
var _day_guidance_label: Label
var _pause_overlay: ColorRect
var _shop_button: Button
var _shop_panel: PanelContainer
var _inventory_button: Button
var _inventory_panel: PanelContainer
var _inventory_summary_label: Label
var _inventory_list: VBoxContainer
var _storage_selector: OptionButton
var _storage_quantity_selector: SpinBox
var _storage_summary_label: Label
var _storage_list: VBoxContainer
var _selected_storage_container_id: String = ""
var _last_inventory_items: Array = []
var _last_carried_weight_grams: int = 0
var _last_carry_capacity_grams: int = 20000
var _has_inventory_read_model: bool = false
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
var _social_history_label: Label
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
		_make_panel_style(Color(0.018, 0.035, 0.052, 0.92), Color(0.22, 0.72, 0.78, 0.82), 15, 8)
	)
	_hud_root.add_child(_hud_panel)

	var status_stack := VBoxContainer.new()
	status_stack.name = "StatusStack"
	status_stack.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	status_stack.add_theme_constant_override("separation", 2)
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
		_help_label.text = "WASD: muovi · SHIFT: corri · SPAZIO: salta · E: interagisci · B: Market · I: zaino e contenitori · P: contenitori · ESC: pausa"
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
	_npc_status_label.text = "Residenti · kernel non collegato"
	_npc_status_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_npc_status_label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_npc_status_label.add_theme_color_override("font_color", Color(0.91, 0.96, 1.0))
	_npc_status_label.add_theme_font_size_override("font_size", 13)
	status_stack.add_child(_npc_status_label)

	_needs_label = Label.new()
	_needs_label.name = "NeedsStatus"
	_needs_label.text = "Bisogni del residente selezionato: in attesa del kernel"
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

	_player_activity_button = Button.new()
	_player_activity_button.name = "PlayerActivityButton"
	_player_activity_button.text = "Attività consigliata · in attesa del kernel"
	_player_activity_button.disabled = true
	_player_activity_button.custom_minimum_size = Vector2(0.0, 26.0)
	_player_activity_button.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_player_activity_button.add_theme_font_size_override("font_size", 12)
	_player_activity_button.pressed.connect(func(): player_activity_requested.emit())
	status_stack.add_child(_player_activity_button)

	_player_activity_hint_panel = PanelContainer.new()
	_player_activity_hint_panel.name = "ActivityHintPanel"
	_player_activity_hint_panel.set_anchors_preset(Control.PRESET_TOP_LEFT)
	_player_activity_hint_panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_player_activity_hint_panel.visible = false
	_player_activity_hint_panel.add_theme_stylebox_override(
		"panel",
		_make_panel_style(Color(0.018, 0.035, 0.052, 0.92), Color(0.72, 0.57, 0.31, 0.82), 12, 8)
	)
	_hud_root.add_child(_player_activity_hint_panel)
	_player_activity_hint_label = Label.new()
	_player_activity_hint_label.name = "PlayerActivityHint"
	_player_activity_hint_label.text = ""
	_player_activity_hint_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_player_activity_hint_label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_player_activity_hint_label.add_theme_color_override("font_color", Color(0.94, 0.9, 0.79))
	_player_activity_hint_label.add_theme_font_size_override("font_size", 10)
	_player_activity_hint_panel.add_child(_player_activity_hint_label)

	_day_guidance_panel = PanelContainer.new()
	_day_guidance_panel.name = "DayGuidancePanel"
	_day_guidance_panel.set_anchors_preset(Control.PRESET_TOP_LEFT)
	_day_guidance_panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_day_guidance_panel.visible = false
	_day_guidance_panel.add_theme_stylebox_override(
		"panel",
		_make_panel_style(Color(0.018, 0.035, 0.052, 0.94), Color(0.31, 0.58, 0.62, 0.78), 12, 8)
	)
	_hud_root.add_child(_day_guidance_panel)
	var day_guidance_stack := VBoxContainer.new()
	day_guidance_stack.name = "DayGuidanceStack"
	day_guidance_stack.add_theme_constant_override("separation", 2)
	_day_guidance_panel.add_child(day_guidance_stack)
	_day_guidance_title = Label.new()
	_day_guidance_title.name = "DayGuidanceTitle"
	_day_guidance_title.text = "SPUNTO PER OGGI"
	_day_guidance_title.add_theme_color_override("font_color", Color(0.63, 0.84, 0.83))
	_day_guidance_title.add_theme_font_size_override("font_size", 10)
	day_guidance_stack.add_child(_day_guidance_title)
	_day_guidance_label = Label.new()
	_day_guidance_label.name = "DayGuidanceText"
	_day_guidance_label.text = ""
	_day_guidance_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_day_guidance_label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_day_guidance_label.add_theme_color_override("font_color", Color(0.9, 0.95, 0.94))
	_day_guidance_label.add_theme_font_size_override("font_size", 10)
	day_guidance_stack.add_child(_day_guidance_label)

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
	var panel_height: float = 164.0 if compact_mobile else 200.0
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
	_player_activity_button.add_theme_font_size_override("font_size", 10 if compact_mobile else 12)
	_player_activity_button.custom_minimum_size = Vector2(0.0, 24.0 if compact_mobile else 26.0)
	_player_activity_hint_label.add_theme_font_size_override("font_size", 9 if compact_mobile else 10)
	_player_activity_hint_panel.position = Vector2(_safe_insets.x + 16.0, _safe_insets.y + 14.0 + panel_height + 6.0)
	_player_activity_hint_panel.size = Vector2(panel_width, 44.0 if not compact_mobile else 40.0)
	_day_guidance_title.add_theme_font_size_override("font_size", 9 if compact_mobile else 10)
	_day_guidance_label.add_theme_font_size_override("font_size", 9 if compact_mobile else 10)
	var day_guidance_y: float = _player_activity_hint_panel.position.y
	if _player_activity_hint_panel.visible:
		day_guidance_y += _player_activity_hint_panel.size.y + 6.0
	_day_guidance_panel.position = Vector2(_safe_insets.x + 16.0, day_guidance_y)
	_day_guidance_panel.size = Vector2(panel_width, 68.0 if compact_mobile else 58.0)
	_npc_status_label.custom_minimum_size = Vector2(0.0, 22.0 if compact_mobile else 26.0)
	_needs_label.custom_minimum_size = Vector2(0.0, 20.0 if compact_mobile else 22.0)
	_player_status_label.custom_minimum_size = Vector2(0.0, 16.0)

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
	_layout_inventory_storage_panel(viewport_size)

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

	var social_history_title := Label.new()
	social_history_title.name = "SocialHistoryTitle"
	social_history_title.text = "INTERAZIONI REGISTRATE"
	social_history_title.add_theme_color_override("font_color", Color(0.63, 0.84, 0.83))
	social_history_title.add_theme_font_size_override("font_size", 10)
	stack.add_child(social_history_title)
	_social_history_label = Label.new()
	_social_history_label.name = "SocialHistory"
	_social_history_label.text = "Nessuna interazione in presenza con te risulta registrata."
	_social_history_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_social_history_label.custom_minimum_size = Vector2(0.0, 44.0)
	_social_history_label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_social_history_label.add_theme_color_override("font_color", Color(0.76, 0.88, 0.87))
	_social_history_label.add_theme_font_size_override("font_size", 10)
	stack.add_child(_social_history_label)

	var options_scroll := ScrollContainer.new()
	options_scroll.name = "SocialOptionsScroll"
	options_scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	options_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	options_scroll.custom_minimum_size = Vector2(0.0, 220.0)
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


func open_social_dialogue(context: Dictionary, history_summary: String = "") -> void:
	set_social_memory_summary(history_summary)
	set_shop_panel_visible(false)
	set_inventory_panel_visible(false)
	set_pantry_panel_visible(false)
	_message_panel.visible = false
	set_prompt("")
	_social_dialogue_panel.visible = true
	_render_social_dialogue(context, "Scegli come vuoi interagire.", {})
	_layout_social_dialogue_panel(get_viewport().get_visible_rect().size)
	social_dialogue_opened.emit()


func set_social_memory_summary(value: String) -> void:
	if _social_history_label == null:
		return
	_social_history_label.text = value if not value.is_empty() else "Nessuna interazione in presenza con te risulta registrata."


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
		var target: Dictionary = _social_dialogue_context.get("target", {})
		_social_outcome_label.text = str(target.get("name", "La persona")) + " sta rispondendo..."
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
		"ask_favor": ["Chiedi un favore", "Chiedi un aiuto concreto."],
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
	_inventory_button.text = "ZAINO  [I]"
	_inventory_button.set_anchors_preset(Control.PRESET_TOP_RIGHT)
	_inventory_button.position = Vector2(-190.0, 70.0)
	_inventory_button.custom_minimum_size = Vector2(172.0, 44.0)
	_inventory_button.visible = false
	_style_button(_inventory_button)
	_inventory_button.pressed.connect(func() -> void:
		set_inventory_panel_visible(not _inventory_panel.visible)
	)
	root.add_child(_inventory_button)

	_pantry_button = Button.new()
	_pantry_button.name = "PantryButton"
	_pantry_button.text = "CONTENITORI  [P]"
	_pantry_button.set_anchors_preset(Control.PRESET_TOP_RIGHT)
	_pantry_button.position = Vector2(-190.0, 122.0)
	_pantry_button.custom_minimum_size = Vector2(172.0, 44.0)
	_pantry_button.visible = false
	_style_button(_pantry_button)
	_pantry_button.pressed.connect(func() -> void:
		set_pantry_panel_visible(not _inventory_panel.visible)
	)
	root.add_child(_pantry_button)

	_inventory_panel = PanelContainer.new()
	_inventory_panel.name = "InventoryPanel"
	_inventory_panel.set_anchors_preset(Control.PRESET_TOP_LEFT)
	_inventory_panel.position = Vector2.ZERO
	_inventory_panel.custom_minimum_size = Vector2(570.0, 610.0)
	_inventory_panel.visible = false
	_inventory_panel.mouse_filter = Control.MOUSE_FILTER_STOP
	_inventory_panel.z_index = 32
	_inventory_panel.add_theme_stylebox_override(
		"panel",
		_make_panel_style(Color(0.018, 0.035, 0.052, 0.985), Color(0.29, 0.72, 0.66, 0.98), 16, 14)
	)
	root.add_child(_inventory_panel)

	var stack := VBoxContainer.new()
	stack.name = "InventoryStack"
	stack.add_theme_constant_override("separation", 7)
	_inventory_panel.add_child(stack)

	var heading := Label.new()
	heading.name = "StorageHeading"
	heading.text = "ZAINO  ·  CONTENITORI ACCESSIBILI"
	heading.add_theme_color_override("font_color", Color(0.72, 0.94, 0.84))
	heading.add_theme_font_size_override("font_size", 18)
	stack.add_child(heading)

	_inventory_summary_label = Label.new()
	_inventory_summary_label.name = "InventorySummary"
	_inventory_summary_label.text = "In attesa dei dati del kernel."
	_inventory_summary_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_inventory_summary_label.add_theme_color_override("font_color", Color(0.9, 0.95, 0.97))
	stack.add_child(_inventory_summary_label)

	var storage_controls := HBoxContainer.new()
	storage_controls.name = "StorageControls"
	storage_controls.add_theme_constant_override("separation", 8)
	stack.add_child(storage_controls)
	var container_label := Label.new()
	container_label.text = "Deposito"
	container_label.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	container_label.add_theme_color_override("font_color", Color(0.86, 0.93, 0.96))
	storage_controls.add_child(container_label)
	_storage_selector = OptionButton.new()
	_storage_selector.name = "StorageContainerSelector"
	_storage_selector.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_storage_selector.custom_minimum_size = Vector2(0.0, 40.0)
	_storage_selector.add_theme_font_size_override("font_size", 13)
	_storage_selector.item_selected.connect(_on_storage_container_option_selected)
	storage_controls.add_child(_storage_selector)
	var quantity_label := Label.new()
	quantity_label.text = "Qtà"
	quantity_label.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	quantity_label.add_theme_color_override("font_color", Color(0.86, 0.93, 0.96))
	storage_controls.add_child(quantity_label)
	_storage_quantity_selector = SpinBox.new()
	_storage_quantity_selector.name = "StorageQuantity"
	_storage_quantity_selector.min_value = 1
	_storage_quantity_selector.max_value = 99
	_storage_quantity_selector.step = 1
	_storage_quantity_selector.value = 1
	_storage_quantity_selector.custom_minimum_size = Vector2(76.0, 40.0)
	storage_controls.add_child(_storage_quantity_selector)

	_storage_summary_label = Label.new()
	_storage_summary_label.name = "StorageSummary"
	_storage_summary_label.text = "Raggiungi un edificio con un contenitore accessibile."
	_storage_summary_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_storage_summary_label.add_theme_color_override("font_color", Color(1.0, 0.88, 0.62))
	_storage_summary_label.custom_minimum_size = Vector2(0.0, 34.0)
	stack.add_child(_storage_summary_label)

	var inventory_heading := Label.new()
	inventory_heading.text = "ZAINO  ·  OGGETTI TRASPORTATI"
	inventory_heading.add_theme_color_override("font_color", Color(0.72, 0.94, 0.84))
	inventory_heading.add_theme_font_size_override("font_size", 13)
	stack.add_child(inventory_heading)
	var inventory_scroll := ScrollContainer.new()
	inventory_scroll.name = "InventoryScroll"
	inventory_scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	inventory_scroll.custom_minimum_size = Vector2(0.0, 118.0)
	inventory_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	stack.add_child(inventory_scroll)
	_inventory_list = VBoxContainer.new()
	_inventory_list.name = "InventoryItems"
	_inventory_list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_inventory_list.add_theme_constant_override("separation", 5)
	inventory_scroll.add_child(_inventory_list)

	var storage_heading := Label.new()
	storage_heading.text = "CONTENITORE SELEZIONATO"
	storage_heading.add_theme_color_override("font_color", Color(1.0, 0.88, 0.62))
	storage_heading.add_theme_font_size_override("font_size", 13)
	stack.add_child(storage_heading)
	var storage_scroll := ScrollContainer.new()
	storage_scroll.name = "StorageScroll"
	storage_scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	storage_scroll.custom_minimum_size = Vector2(0.0, 140.0)
	storage_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	stack.add_child(storage_scroll)
	_storage_list = VBoxContainer.new()
	_storage_list.name = "StorageItems"
	_storage_list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_storage_list.add_theme_constant_override("separation", 5)
	storage_scroll.add_child(_storage_list)

	var close := _menu_button("Chiudi zaino e contenitori")
	close.custom_minimum_size = Vector2(0.0, 42.0)
	close.pressed.connect(func() -> void: set_inventory_panel_visible(false))
	stack.add_child(close)


func _layout_inventory_storage_panel(viewport_size: Vector2) -> void:
	if _inventory_panel == null:
		return
	var width: float = minf(610.0, maxf(300.0, viewport_size.x - 24.0))
	var height: float = minf(680.0, maxf(390.0, viewport_size.y - 28.0))
	_inventory_panel.custom_minimum_size = Vector2(width, height)
	_inventory_panel.size = Vector2(width, height)
	_inventory_panel.position = Vector2(
		(viewport_size.x - width) * 0.5,
		(viewport_size.y - height) * 0.5
	)


func set_inventory_panel_visible(value: bool) -> void:
	if _inventory_panel != null:
		_inventory_panel.visible = value
	if value:
		if _shop_panel != null:
			_shop_panel.visible = false
		if _social_dialogue_panel != null:
			_social_dialogue_panel.visible = false
		pantry_requested.emit()
	_layout_interface()


func set_pantry_panel_visible(value: bool) -> void:
	set_inventory_panel_visible(value)


func set_accessible_storage_containers(containers: Array) -> String:
	if _storage_selector == null:
		return ""
	var previous_id: String = _selected_storage_container_id
	_storage_selector.clear()
	var matching_index: int = -1
	for container_value in containers:
		if typeof(container_value) != TYPE_DICTIONARY:
			continue
		var container: Dictionary = container_value
		var container_id: String = str(container.get("container_id", ""))
		if container_id.is_empty():
			continue
		var item_index: int = _storage_selector.item_count
		_storage_selector.add_item(str(container.get("name", container_id)))
		_storage_selector.set_item_metadata(item_index, container_id)
		if container_id == previous_id:
			matching_index = item_index
	if _storage_selector.item_count == 0:
		_selected_storage_container_id = ""
		_storage_summary_label.text = "Nessun contenitore accessibile nell'edificio in cui ti trovi."
		for child in _storage_list.get_children():
			_storage_list.remove_child(child)
			child.queue_free()
		set_pantry_available(false)
		_refresh_cached_inventory_display()
		return ""
	if matching_index < 0:
		matching_index = 0
	_storage_selector.select(matching_index)
	_selected_storage_container_id = str(_storage_selector.get_item_metadata(matching_index))
	set_pantry_available(true)
	_refresh_cached_inventory_display()
	return _selected_storage_container_id


func set_selected_storage_container(container_id: String) -> bool:
	if _storage_selector == null:
		return false
	for index in range(_storage_selector.item_count):
		if str(_storage_selector.get_item_metadata(index)) == container_id:
			_storage_selector.select(index)
			_selected_storage_container_id = container_id
			_storage_summary_label.text = "Caricamento contenuto..."
			_refresh_cached_inventory_display()
			return true
	return false


func get_selected_storage_container_id() -> String:
	return _selected_storage_container_id


func _on_storage_container_option_selected(index: int) -> void:
	if _storage_selector == null or index < 0 or index >= _storage_selector.item_count:
		return
	_selected_storage_container_id = str(_storage_selector.get_item_metadata(index))
	_refresh_cached_inventory_display()
	storage_container_selected.emit(_selected_storage_container_id)


func _selected_transfer_quantity(available: int) -> int:
	if _storage_quantity_selector == null:
		return 1
	return clampi(roundi(_storage_quantity_selector.value), 1, maxi(1, available))


func _on_storage_store_selected(container_id: String, product_id: String, available: int) -> void:
	storage_store_requested.emit(container_id, product_id, _selected_transfer_quantity(available))


func _on_storage_store_all(container_id: String, product_id: String, quantity: int) -> void:
	storage_store_requested.emit(container_id, product_id, quantity)


func _on_storage_take_selected(container_id: String, product_id: String, available: int) -> void:
	storage_take_requested.emit(container_id, product_id, _selected_transfer_quantity(available))


func _on_storage_take_all(container_id: String, product_id: String, quantity: int) -> void:
	storage_take_requested.emit(container_id, product_id, quantity)


func _refresh_cached_inventory_display() -> void:
	if _has_inventory_read_model:
		set_player_inventory(_last_inventory_items, _last_carried_weight_grams, _last_carry_capacity_grams)


func set_player_inventory(items: Array, carried_weight_grams: int, capacity_grams: int) -> void:
	if _inventory_button == null or _inventory_list == null:
		return
	_last_inventory_items = items.duplicate(true)
	_last_carried_weight_grams = carried_weight_grams
	_last_carry_capacity_grams = capacity_grams
	_has_inventory_read_model = true
	_inventory_button.visible = true
	var touch_inventory := get_node_or_null("HUDRoot/TouchActions/TouchInventory") as Button
	var touch_visibility_changed := touch_inventory != null and not touch_inventory.visible
	if touch_inventory != null:
		touch_inventory.visible = true
	var safe_capacity: int = maxi(1, capacity_grams)
	var remaining_capacity: int = maxi(0, safe_capacity - carried_weight_grams)
	var weight_text := "%.2f / %.2f kg" % [float(carried_weight_grams) / 1000.0, float(safe_capacity) / 1000.0]
	var load_percent: int = roundi(100.0 * float(carried_weight_grams) / float(safe_capacity))
	_inventory_summary_label.text = "Peso zaino: %s  ·  liberi %.2f kg  ·  %d%%" % [weight_text, float(remaining_capacity) / 1000.0, load_percent]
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
			var product_id: String = str(item.get("product_id", ""))
			if product_id.is_empty():
				continue
			var quantity: int = int(item.get("quantity", 0))
			if quantity <= 0:
				continue
			var row := HBoxContainer.new()
			row.name = "InventoryItem_" + product_id.replace("-", "_")
			_inventory_list.add_child(row)
			var details := Label.new()
			details.text = "%s  ×%d" % [str(item.get("name", product_id)), quantity]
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
			store_item.disabled = _selected_storage_container_id.is_empty()
			store_item.pressed.connect(_on_storage_store_selected.bind(_selected_storage_container_id, product_id, quantity))
			row.add_child(store_item)
			if quantity > 1:
				var store_all := _menu_button("Tutti")
				store_all.name = "InventoryStoreAll_" + product_id.replace("-", "_")
				store_all.custom_minimum_size = Vector2(62.0, 36.0)
				store_all.disabled = _selected_storage_container_id.is_empty()
				store_all.tooltip_text = "Riponi tutti gli esemplari disponibili"
				store_all.pressed.connect(_on_storage_store_all.bind(_selected_storage_container_id, product_id, quantity))
				row.add_child(store_all)
			if str(item.get("category", "")) == "food":
				var use_item := _menu_button("Usa")
				use_item.name = "InventoryUse_" + product_id.replace("-", "_")
				use_item.custom_minimum_size = Vector2(62.0, 36.0)
				use_item.disabled = quantity <= 0
				use_item.pressed.connect(func() -> void: inventory_consume_requested.emit(product_id))
				row.add_child(use_item)
	if touch_visibility_changed:
		_layout_interface()


func set_storage_container_contents(container: Dictionary) -> void:
	if _storage_list == null or _storage_summary_label == null:
		return
	var name: String = str(container.get("name", "Contenitore"))
	var stored_weight: int = int(container.get("stored_weight_grams", 0))
	var capacity: int = maxi(1, int(container.get("capacity_grams", 1)))
	var remaining_capacity: int = maxi(0, capacity - stored_weight)
	var percent: int = roundi(100.0 * float(stored_weight) / float(capacity))
	var access_text: String
	match str(container.get("access_level", "private")):
		"public":
			access_text = "pubblico"
		"private":
			access_text = "privato"
		"restricted":
			access_text = "limitato"
		_:
			access_text = "non specificato"
	_storage_summary_label.text = "%s  ·  %.2f / %.2f kg  ·  liberi %.2f kg  ·  %d%%  ·  accesso %s" % [
		name, float(stored_weight) / 1000.0, float(capacity) / 1000.0,
		float(remaining_capacity) / 1000.0, percent, access_text
	]
	for child in _storage_list.get_children():
		_storage_list.remove_child(child)
		child.queue_free()
	var items: Array = container.get("items", [])
	if items.is_empty():
		var empty := Label.new()
		empty.name = "StorageEmpty"
		empty.text = "Contenitore vuoto. Riponi qui gli oggetti dello zaino."
		empty.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		empty.add_theme_color_override("font_color", Color(0.76, 0.86, 0.91))
		_storage_list.add_child(empty)
		return
	for item_value in items:
		if typeof(item_value) != TYPE_DICTIONARY:
			continue
		var item: Dictionary = item_value
		var product_id: String = str(item.get("product_id", ""))
		var quantity: int = int(item.get("quantity", 0))
		if product_id.is_empty() or quantity <= 0:
			continue
		var row := HBoxContainer.new()
		row.name = "StorageItem_" + product_id.replace("-", "_")
		_storage_list.add_child(row)
		var details := Label.new()
		details.text = "%s  ×%d" % [str(item.get("name", product_id)), quantity]
		details.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		details.add_theme_color_override("font_color", Color(0.94, 0.98, 1.0))
		row.add_child(details)
		var weight := Label.new()
		weight.text = "%d g cad." % int(item.get("weight_grams", 0))
		weight.add_theme_color_override("font_color", Color(0.72, 0.84, 0.87))
		row.add_child(weight)
		var take := _menu_button("Preleva")
		take.name = "StorageTake_" + product_id.replace("-", "_")
		take.custom_minimum_size = Vector2(76.0, 36.0)
		take.pressed.connect(_on_storage_take_selected.bind(_selected_storage_container_id, product_id, quantity))
		row.add_child(take)
		if quantity > 1:
			var take_all := _menu_button("Tutti")
			take_all.name = "StorageTakeAll_" + product_id.replace("-", "_")
			take_all.custom_minimum_size = Vector2(62.0, 36.0)
			take_all.tooltip_text = "Preleva tutti gli esemplari conservati"
			take_all.pressed.connect(_on_storage_take_all.bind(_selected_storage_container_id, product_id, quantity))
			row.add_child(take_all)


func set_pantry_available(value: bool) -> void:
	if _pantry_button != null:
		_pantry_button.visible = value
	var touch_pantry := get_node_or_null("HUDRoot/TouchActions/TouchPantry") as Button
	if touch_pantry != null:
		touch_pantry.visible = value


func set_pantry_contents(items: Array, stored_weight_grams: int, capacity_grams: int) -> void:
	set_storage_container_contents({
		"name": "Contenitore",
		"access_level": "private",
		"items": items,
		"stored_weight_grams": stored_weight_grams,
		"capacity_grams": capacity_grams,
	})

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
	if _clock_label == null:
		return
	var display_value: String = value
	if value.length() >= 16 and value.substr(10, 1) == "T":
		display_value = value.substr(11, 5)
	_clock_label.text = "ORA DEL MONDO  ·  " + display_value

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

func set_day_guidance(value: String) -> void:
	if _day_guidance_label == null or _day_guidance_panel == null:
		return
	_day_guidance_label.text = value
	_day_guidance_panel.visible = not value.is_empty()
	_layout_interface()


func set_player_activity_plan(plan: Dictionary) -> void:
	if _player_activity_button == null:
		return
	var selected_value: Variant = plan.get("selected")
	var selected: Dictionary = selected_value if typeof(selected_value) == TYPE_DICTIONARY else {}
	var blocker_hints: Array[String] = []
	var blocker_details: Array[String] = []
	var reason_labels := {
		"no_owned_food": "Cibo mancante: acquistalo al Market e portalo nello zaino.",
		"no_owned_drink": "Bevanda mancante: acquistala al Market e portala nello zaino.",
		"not_at_home": "Torna a casa per doccia o riposo.",
		"no_colocated_household_member": "Per socializzare, incontra un familiare nello stesso luogo."
	}
	var candidates_value: Variant = plan.get("candidates", [])
	if typeof(candidates_value) == TYPE_ARRAY:
		for candidate_value in candidates_value:
			if typeof(candidate_value) != TYPE_DICTIONARY:
				continue
			var candidate: Dictionary = candidate_value
			if bool(candidate.get("available", false)):
				continue
			var candidate_reason: String = str(candidate.get("reason", ""))
			var hint: String = str(reason_labels.get(candidate_reason, ""))
			if not hint.is_empty() and not blocker_hints.has(hint):
				blocker_hints.append(hint)
				blocker_details.append(hint)
	var status: String = str(plan.get("status", "no_action"))
	var reason: String = str(plan.get("reason", ""))
	if not selected.is_empty() and bool(selected.get("available", false)):
		var action_id: String = str(selected.get("activity_id", ""))
		var action_names := {
			"eat": "Mangia", "drink": "Bevi", "shower": "Fai la doccia",
			"sleep": "Dormi", "socialize": "Socializza", "rest": "Riposa"
		}
		var action_name: String = str(action_names.get(action_id, "Svolgi attività"))
		var duration: int = int(selected.get("duration_minutes", 0))
		_player_activity_button.text = "Consiglio kernel: %s · %d min" % [action_name, duration]
		_player_activity_button.tooltip_text = "Attività scelta dal piano autorevole. Premi per avviarla; il kernel rivaluta le condizioni prima dell'esecuzione."
		_player_activity_button.disabled = false
	elif not blocker_hints.is_empty():
		_player_activity_button.text = "Risorsa o luogo necessario"
		_player_activity_button.tooltip_text = "Il piano del kernel ha rilevato requisiti non soddisfatti."
		_player_activity_button.disabled = true
	elif status == "blocked":
		var blocked_labels := {
			"activity_in_progress": "Attività già in corso",
			"journey_in_progress": "Viaggio in corso",
			"vehicle_in_use": "Veicolo in uso",
			"work_in_progress": "Turno di lavoro in corso"
		}
		_player_activity_button.text = str(blocked_labels.get(reason, "Piano attività temporaneamente bloccato"))
		_player_activity_button.tooltip_text = "Completa o interrompi l'attività corrente prima di avviarne un'altra."
		_player_activity_button.disabled = true
	else:
		_player_activity_button.text = "Nessuna necessità urgente"
		_player_activity_button.tooltip_text = "Il kernel non ha individuato attività personali necessarie in questo momento."
		_player_activity_button.disabled = true
	if _player_activity_hint_label != null and _player_activity_hint_panel != null:
		_player_activity_hint_panel.visible = not blocker_hints.is_empty()
		if blocker_hints.is_empty():
			_player_activity_hint_label.text = ""
			_player_activity_hint_label.tooltip_text = ""
		else:
			var visible_hints: PackedStringArray = PackedStringArray(blocker_hints.slice(0, 2))
			_player_activity_hint_label.text = "Da sistemare: " + "  ·  ".join(visible_hints)
			_player_activity_hint_label.tooltip_text = "\n".join(PackedStringArray(blocker_details))
	_layout_interface()
