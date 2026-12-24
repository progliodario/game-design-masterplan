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
var _request_in_flight: bool = false
var _methods: Array = []
var _connected: bool = false
var _android_connected: bool = false
var _android_plugin: Object


var _sidecar_process_id: int = -1
var _ready_file_path: String = ""


func start_android_runtime() -> Dictionary:
	if is_connected_to_sidecar():
		return {"ok": true, "result": {"already_connected": true}}
	disconnect_from_sidecar()
	if not Engine.has_singleton("LifeSimulationAndroidKernel"):
		return _failure("android_plugin_missing", "Il plugin Android del kernel non è incluso in questa build.")
	_android_plugin = Engine.get_singleton("LifeSimulationAndroidKernel")
	if _android_plugin == null:
		return _failure("android_plugin_unavailable", "Il singleton Android del kernel non è disponibile.")
	var initialized: bool = bool(_android_plugin.call("initializeRuntime"))
	if not initialized:
		_android_plugin = null
		return _failure("android_runtime_initialization_failed", "CPython o il kernel LIFE SIMULATION WORLD non si sono inizializzati.")
	_android_connected = true
	var handshake: Dictionary = await request("hello")
	if not bool(handshake.get("ok", false)):
		stop_android_runtime()
		return handshake
	var info: Variant = handshake.get("result")
	if typeof(info) != TYPE_DICTIONARY:
		stop_android_runtime()
		return _failure("invalid_handshake", "Il runtime Android non ha restituito un handshake valido.")
	if int(info.get("protocol_version", -1)) != PROTOCOL_VERSION:
		stop_android_runtime()
		return _failure("protocol_mismatch", "La versione del protocollo Android non è compatibile.")
	if int(info.get("contract_version", -1)) != CONTRACT_VERSION:
		stop_android_runtime()
		return _failure("contract_mismatch", "La versione del contratto SimulationBridge non è compatibile.")
	if int(info.get("api_revision", -1)) != API_REVISION:
		stop_android_runtime()
		return _failure("api_mismatch", "La revisione API Android non è compatibile.")
	var advertised_methods: Variant = info.get("methods", [])
	if typeof(advertised_methods) != TYPE_ARRAY or not advertised_methods.has("read_clock") or not advertised_methods.has("dispatch_command"):
		stop_android_runtime()
		return _failure("invalid_handshake", "Il kernel Android non espone i metodi SimulationBridge richiesti.")
	_methods = advertised_methods
	return {"ok": true, "result": info}


func stop_android_runtime() -> Dictionary:
	if _android_plugin == null:
		_android_connected = false
		return {"ok": true, "result": {"already_stopped": true}}
	var stopped: bool = bool(_android_plugin.call("shutdownRuntime"))
	_android_plugin = null
	_android_connected = false
	_methods.clear()
	return {"ok": stopped, "result": {"stopped": stopped}}




func start_packaged_sidecar() -> Dictionary:
	if is_connected_to_sidecar():
		return {"ok": true, "result": {"already_connected": true}}
	var executable_directory: String = OS.get_executable_path().get_base_dir()
	var python_executable: String = executable_directory.path_join("sidecar/python/python.exe")
	var sidecar_script: String = executable_directory.path_join("sidecar/production/godot/tools/simulation_sidecar.py")
	if not FileAccess.file_exists(python_executable) or not FileAccess.file_exists(sidecar_script):
		return _failure("sidecar_runtime_missing", "The packaged Python sidecar runtime is missing.")
	var data_directory: String = ProjectSettings.globalize_path("user://simulation_sidecar_data")
	var directory_error: int = DirAccess.make_dir_recursive_absolute(data_directory)
	if directory_error != OK:
		return _failure("sidecar_data_directory_failed", error_string(directory_error))
	_ready_file_path = ProjectSettings.globalize_path("user://simulation_sidecar_ready.json")
	if FileAccess.file_exists(_ready_file_path):
		DirAccess.remove_absolute(_ready_file_path)
	var crypto := Crypto.new()
	var generated_token: String = crypto.generate_random_bytes(32).hex_encode()
	var arguments := PackedStringArray()
	arguments.append(sidecar_script)
	arguments.append("--data-dir")
	arguments.append(data_directory)
	arguments.append("--port")
	arguments.append("0")
	arguments.append("--token")
	arguments.append(generated_token)
	arguments.append("--ready-file")
	arguments.append(_ready_file_path)
	_sidecar_process_id = OS.create_process(python_executable, arguments, false)
	if _sidecar_process_id <= 0:
		_sidecar_process_id = -1
		return _failure("sidecar_launch_failed", "The embedded Python sidecar could not be started.")

	var deadline: int = Time.get_ticks_msec() + CONNECT_TIMEOUT_MS * 2
	while not FileAccess.file_exists(_ready_file_path):
		if Time.get_ticks_msec() >= deadline:
			OS.kill(_sidecar_process_id)
			_sidecar_process_id = -1
			return _failure("sidecar_start_timeout", "The embedded sidecar did not publish its ready file.")
		await get_tree().process_frame

	var ready_file := FileAccess.open(_ready_file_path, FileAccess.READ)
	if ready_file == null:
		OS.kill(_sidecar_process_id)
		_sidecar_process_id = -1
		return _failure("sidecar_ready_file_failed", "The sidecar ready file could not be opened.")
	var ready: Variant = JSON.parse_string(ready_file.get_as_text())
	ready_file.close()
	if typeof(ready) != TYPE_DICTIONARY:
		OS.kill(_sidecar_process_id)
		_sidecar_process_id = -1
		return _failure("sidecar_ready_file_invalid", "The sidecar ready file is not valid JSON.")
	if str(ready.get("host", "")) != "127.0.0.1" or str(ready.get("token", "")) != generated_token:
		OS.kill(_sidecar_process_id)
		_sidecar_process_id = -1
		return _failure("sidecar_ready_file_invalid", "The sidecar ready file did not match the launched session.")
	var port: int = int(ready.get("port", 0))
	var connection: Dictionary = await connect_to_sidecar("127.0.0.1", port, generated_token)
	if not bool(connection.get("ok", false)):
		OS.kill(_sidecar_process_id)
		_sidecar_process_id = -1
		return connection
	return {"ok": true, "result": {"pid": _sidecar_process_id, "handshake": connection.get("result", {})}}


func stop_packaged_sidecar() -> Dictionary:
	var shutdown_result: Dictionary = _failure("not_running", "No packaged sidecar process is running.")
	if _sidecar_process_id > 0:
		if is_connected_to_sidecar():
			shutdown_result = await request("shutdown")
		disconnect_from_sidecar()
		if not bool(shutdown_result.get("ok", false)):
			OS.kill(_sidecar_process_id)
		_sidecar_process_id = -1
	if not _ready_file_path.is_empty() and FileAccess.file_exists(_ready_file_path):
		DirAccess.remove_absolute(_ready_file_path)
	_ready_file_path = ""
	return shutdown_result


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
	while _request_in_flight:
		await get_tree().process_frame
	_request_in_flight = true
	var response: Dictionary = await _request_serialized(method, params)
	_request_in_flight = false
	return response


func _request_serialized(method: String, params: Dictionary = {}) -> Dictionary:
	if _android_connected:
		return _request_android(method, params)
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


func _request_android(method: String, params: Dictionary = {}) -> Dictionary:
	if _android_plugin == null:
		return _failure("not_connected", "Il runtime SimulationBridge Android non è collegato.")
	if method != "hello" and not _methods.has(method):
		return _failure("unsupported_method", "Il kernel Android non pubblica questo metodo.")
	var raw_response: String = str(_android_plugin.call("request", method, JSON.stringify(params)))
	var parsed: Variant = JSON.parse_string(raw_response)
	if typeof(parsed) != TYPE_DICTIONARY:
		return _failure("invalid_response", "Il runtime Android non ha restituito una risposta JSON valida.")
	return parsed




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
	if _android_connected:
		return _android_plugin != null
	return _connected and _peer != null and _peer.get_status() == StreamPeerTCP.STATUS_CONNECTED


func disconnect_from_sidecar() -> void:
	if _peer != null:
		_peer.disconnect_from_host()
	_peer = null
	_token = ""
	_methods.clear()
	_receive_buffer = PackedByteArray()
	_connected = false
	_android_connected = false
	_android_plugin = null


func _failure(code: String, message: String) -> Dictionary:
	return {
		"id": "",
		"ok": false,
		"error": {"code": code, "message": message}
	}


func _exit_tree() -> void:
	if _android_plugin != null:
		_android_plugin.call("shutdownRuntime")
		_android_plugin = null
		_android_connected = false
	if _sidecar_process_id > 0:
		OS.kill(_sidecar_process_id)
		_sidecar_process_id = -1
	disconnect_from_sidecar()
