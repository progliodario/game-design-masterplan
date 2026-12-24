extends Node

const PROTOCOL_VERSION: int = 1
const CONTRACT_VERSION: int = 1
const API_REVISION: int = 12
const MAX_REQUEST_BYTES: int = 256 * 1024
const MAX_RESPONSE_BYTES: int = 4 * 1024 * 1024
const CONNECT_TIMEOUT_MS: int = 5000
const REQUEST_TIMEOUT_MS: int = 10000

var _peer: StreamPeerTCP
var _token: String = ""
var _request_sequence: int = 0
var _receive_buffer: PackedByteArray = PackedByteArray()
var _methods: Array = []
var _connected: bool = false


func connect_to_sidecar(host: String, port: int, token: String) -> Dictionary:
	disconnect_from_sidecar()
	if host != "127.0.0.1":
		return _failure("invalid_host", "The SimulationBridge sidecar must use 127.0.0.1.")
	if port < 1 or port > 65535:
		return _failure("invalid_port", "The SimulationBridge sidecar port is outside the valid range.")
	if token.length() < 24:
		return _failure("invalid_token", "The SimulationBridge session token is too short.")

	_peer = StreamPeerTCP.new()
	var connect_error: int = _peer.connect_to_host(host, port)
	if connect_error != OK:
		disconnect_from_sidecar()
		return _failure("connect_failed", error_string(connect_error))

	var deadline: int = Time.get_ticks_msec() + CONNECT_TIMEOUT_MS
	while _peer.get_status() == StreamPeerTCP.STATUS_CONNECTING:
		_peer.poll()
		if Time.get_ticks_msec() >= deadline:
			disconnect_from_sidecar()
			return _failure("connect_timeout", "Timed out connecting to the local SimulationBridge sidecar.")
		await get_tree().process_frame

	if _peer.get_status() != StreamPeerTCP.STATUS_CONNECTED:
		disconnect_from_sidecar()
		return _failure("connect_failed", "The local SimulationBridge sidecar did not accept the connection.")

	_token = token
	_connected = true
	var handshake: Dictionary = await request("hello")
	if not bool(handshake.get("ok", false)):
		disconnect_from_sidecar()
		return handshake

	var info: Variant = handshake.get("result")
	if typeof(info) != TYPE_DICTIONARY:
		disconnect_from_sidecar()
		return _failure("invalid_handshake", "The sidecar handshake did not return an object.")
	if int(info.get("protocol_version", -1)) != PROTOCOL_VERSION:
		disconnect_from_sidecar()
		return _failure("protocol_mismatch", "The sidecar JSON-lines protocol version is incompatible.")
	if int(info.get("contract_version", -1)) != CONTRACT_VERSION:
		disconnect_from_sidecar()
		return _failure("contract_mismatch", "The SimulationBridge contract version is incompatible.")
	if int(info.get("api_revision", -1)) != API_REVISION:
		disconnect_from_sidecar()
		return _failure("api_mismatch", "The SimulationBridge API revision is incompatible.")
	var advertised_methods: Variant = info.get("methods", [])
	if typeof(advertised_methods) != TYPE_ARRAY or not advertised_methods.has("read_clock") or not advertised_methods.has("dispatch_command"):
		disconnect_from_sidecar()
		return _failure("invalid_handshake", "The sidecar did not advertise the required methods.")
	_methods = advertised_methods
	return {"ok": true, "result": info}


func request(method: String, params: Dictionary = {}) -> Dictionary:
	if not _connected or _peer == null or _peer.get_status() != StreamPeerTCP.STATUS_CONNECTED:
		return _failure("not_connected", "The SimulationBridge sidecar is not connected.")
	if method != "hello" and not _methods.has(method):
		return _failure("unsupported_method", "The sidecar did not advertise this method.")

	_request_sequence += 1
	var request_id: String = "godot-%d" % _request_sequence
	var payload: Dictionary = {
		"id": request_id,
		"method": method,
		"params": params,
		"token": _token
	}
	var bytes: PackedByteArray = (JSON.stringify(payload) + "\n").to_utf8_buffer()
	if bytes.size() > MAX_REQUEST_BYTES:
		return _failure("request_too_large", "The encoded sidecar request exceeds the configured limit.")
	var write_error: int = _peer.put_data(bytes)
	if write_error != OK:
		disconnect_from_sidecar()
		return _failure("write_failed", error_string(write_error))

	var line_result: Dictionary = await _read_response_line()
	if not bool(line_result.get("ok", false)):
		disconnect_from_sidecar()
		return line_result
	var parsed: Variant = JSON.parse_string(str(line_result.get("line", "")))
	if typeof(parsed) != TYPE_DICTIONARY:
		disconnect_from_sidecar()
		return _failure("invalid_response", "The sidecar response is not a JSON object.")
	var response: Dictionary = parsed
	if str(response.get("id", "")) != request_id:
		disconnect_from_sidecar()
		return _failure("response_id_mismatch", "The sidecar response ID does not match the outstanding request.")
	return response


func _read_response_line() -> Dictionary:
	var deadline: int = Time.get_ticks_msec() + REQUEST_TIMEOUT_MS
	while Time.get_ticks_msec() < deadline:
		if _peer == null:
			return _failure("disconnected", "The sidecar connection was closed.")
		_peer.poll()
		var newline_index: int = _receive_buffer.find(10)
		if newline_index >= 0:
			if newline_index > MAX_RESPONSE_BYTES:
				return _failure("response_too_large", "The sidecar response exceeds the configured limit.")
			var line_bytes: PackedByteArray = _receive_buffer.slice(0, newline_index)
			_receive_buffer = _receive_buffer.slice(newline_index + 1)
			return {"ok": true, "line": line_bytes.get_string_from_utf8()}

		var available: int = _peer.get_available_bytes()
		if available > 0:
			var read_result: Array = _peer.get_data(available)
			if int(read_result[0]) != OK:
				return _failure("read_failed", error_string(int(read_result[0])))
			_receive_buffer.append_array(read_result[1])
			if _receive_buffer.size() > MAX_RESPONSE_BYTES:
				return _failure("response_too_large", "The sidecar response exceeds the configured limit.")
		if _peer.get_status() != StreamPeerTCP.STATUS_CONNECTED:
			return _failure("disconnected", "The sidecar closed the connection before replying.")
		await get_tree().process_frame
	return _failure("request_timeout", "Timed out waiting for the local SimulationBridge response.")


func is_connected_to_sidecar() -> bool:
	return _connected and _peer != null and _peer.get_status() == StreamPeerTCP.STATUS_CONNECTED


func disconnect_from_sidecar() -> void:
	if _peer != null:
		_peer.disconnect_from_host()
	_peer = null
	_token = ""
	_methods.clear()
	_receive_buffer = PackedByteArray()
	_connected = false


func _failure(code: String, message: String) -> Dictionary:
	return {
		"id": "",
		"ok": false,
		"error": {"code": code, "message": message}
	}


func _exit_tree() -> void:
	disconnect_from_sidecar()
