extends StaticBody3D

@export var interaction_label: String = "Interagisci"
@export_multiline var interaction_feedback: String = "Non succede nulla."
@export var interaction_action: String = ""

func get_interaction_label() -> String:
	return interaction_label

func interact(actor: Node) -> String:
	if not interaction_action.is_empty():
		var scene: Node = actor.get_parent() if actor != null else null
		if scene != null and scene.has_method("apply_world_activity"):
			return str(scene.call("apply_world_activity", interaction_action))
	return interaction_feedback
