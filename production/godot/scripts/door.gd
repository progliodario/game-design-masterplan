extends StaticBody3D
var is_open: bool = false
var _closed_rotation_y: float = 0.0

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_PAUSABLE
	_closed_rotation_y = rotation.y

func get_interaction_label() -> String:
	return "Chiudi la porta" if is_open else "Apri la porta"

func interact(_actor: Node) -> String:
	set_open(not is_open)
	return "Hai aperto la porta." if is_open else "Hai chiuso la porta."

func set_open(value: bool, animate: bool = true) -> void:
	is_open = value
	var target_rotation := rotation
	target_rotation.y = _closed_rotation_y + (deg_to_rad(100.0) if is_open else 0.0)
	if animate and is_inside_tree():
		var tween := create_tween()
		tween.set_pause_mode(Tween.TWEEN_PAUSE_STOP)
		tween.tween_property(self, "rotation", target_rotation, 0.28)
	else:
		rotation = target_rotation
