extends Node

var dispatch_attempts: Array[Dictionary] = []


func is_connected_to_sidecar() -> bool:
	return true


func request(method: String, payload: Dictionary) -> Dictionary:
	if method != "dispatch_command":
		return {"ok": false, "error": {"message": "unexpected fake request"}}
	dispatch_attempts.append(payload.duplicate(true))
	if dispatch_attempts.size() <= 2:
		return {"ok": false, "error": {"message": "temporary transport failure"}}
	return {
		"ok": true,
		"result": {
			"command_id": str(payload.get("command_id", "")),
			"status": "rejected",
			"success": false,
			"error_message": "storage container capacity would be exceeded"
		}
	}
