extends StaticBody3D

@export var interaction_label: String = "Interagisci"
@export_multiline var interaction_feedback: String = "Non succede nulla."

func get_interaction_label() -> String:
	return interaction_label

func interact(_actor: Node) -> String:
	return interaction_feedback
