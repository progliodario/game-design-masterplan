#!/usr/bin/env python3
"""Loopback-only JSON-lines transport for the Godot host and SimulationBridge.

The sidecar owns no domain rules. It exposes bounded calls to the existing
Python SimulationBridge/SimulationPersistence contracts and never returns live
kernel objects. This first adapter is a Windows development transport; Android
packaging and lifecycle are a separate architecture gate.
"""
from __future__ import annotations

import argparse
from dataclasses import asdict, is_dataclass
import hmac
import json
import os
from pathlib import Path
import secrets
import signal
import socket
import socketserver
import sys
import tempfile
import threading
from typing import Any

REPOSITORY_ROOT = Path(__file__).resolve().parents[3]
REFERENCE_SOURCE = REPOSITORY_ROOT / "prototype" / "reference_sim" / "src"
if str(REFERENCE_SOURCE) not in sys.path:
    sys.path.insert(0, str(REFERENCE_SOURCE))

from lifesim.persistence import SimulationPersistence
from lifesim.save_store import SaveStore
from lifesim.scenarios import build_demo_world
from lifesim.engine_bridge import SimulationBridge

PROTOCOL_VERSION = 1
CONTRACT_VERSION = 1
API_REVISION = 12
MAX_REQUEST_BYTES = 256 * 1024
MAX_RESPONSE_BYTES = 4 * 1024 * 1024
SOCKET_TIMEOUT_SECONDS = 10.0


def _json_value(value: Any) -> Any:
    if is_dataclass(value):
        return asdict(value)
    return value


class BridgeApplication:
    """Serializes transport calls and swaps the active bridge on slot restore."""

    METHODS = (
        "hello", "read_clock", "advance_world", "read_events", "read_snapshot",
        "read_person", "read_nearby", "read_activity_plan", "read_memories",
        "dispatch_command", "save_slot", "load_slot", "list_slots",
        "delete_slot", "autosave", "shutdown",
    )

    def __init__(self, data_dir: str | os.PathLike[str], token: str):
        if not isinstance(token, str) or len(token) < 24:
            raise ValueError("sidecar session token must contain at least 24 characters")
        self._token = token
        self._lock = threading.RLock()
        self._store = SaveStore(data_dir)
        self._persistence = SimulationPersistence(self._store)
        self._bridge = SimulationBridge(build_demo_world())

    def _authorize(self, request: dict[str, Any]) -> None:
        token = request.get("token")
        if not isinstance(token, str) or not hmac.compare_digest(token, self._token):
            raise PermissionError("invalid sidecar session token")

    @staticmethod
    def _require_object(value: Any, name: str) -> dict[str, Any]:
        if not isinstance(value, dict) or any(not isinstance(key, str) for key in value):
            raise ValueError(f"{name} must be a JSON object")
        return value

    def dispatch(self, request: Any) -> dict[str, Any]:
        if not isinstance(request, dict):
            return {"id": None, "ok": False, "error": {"code": "invalid_request", "message": "request must be an object"}}
        request_id = request.get("id")
        if not isinstance(request_id, (str, int)) or isinstance(request_id, bool):
            return {"id": None, "ok": False, "error": {"code": "invalid_request", "message": "id must be a string or integer"}}
        if len(str(request_id)) > 128:
            return {"id": None, "ok": False, "error": {"code": "invalid_request", "message": "id is too long"}}
        try:
            self._authorize(request)
            method = request.get("method")
            if not isinstance(method, str) or method not in self.METHODS:
                raise ValueError("unsupported sidecar method")
            params = self._require_object(request.get("params", {}), "params")
            with self._lock:
                result = self._call(method, params)
            return {"id": request_id, "ok": True, "result": _json_value(result)}
        except PermissionError as exc:
            return {"id": request_id, "ok": False, "error": {"code": "unauthorized", "message": str(exc)}}
        except (TypeError, ValueError, KeyError) as exc:
            return {"id": request_id, "ok": False, "error": {"code": "domain_error", "message": str(exc)}}
        except Exception:
            return {"id": request_id, "ok": False, "error": {"code": "internal_error", "message": "sidecar operation failed"}}

    def _call(self, method: str, params: dict[str, Any]) -> Any:
        bridge = self._bridge
        if method == "hello":
            return {
                "protocol_version": PROTOCOL_VERSION,
                "contract_version": CONTRACT_VERSION,
                "api_revision": API_REVISION,
                "snapshot_schema": 28,
                "methods": list(self.METHODS),
                "transport": "loopback-jsonl",
            }
        if method == "read_clock":
            return bridge.read_clock()
        if method == "advance_world":
            return asdict(bridge.advance_world(params["minutes"]))
        if method == "read_events":
            page = bridge.read_events(params.get("after_sequence", 0), params.get("limit", 128))
            return asdict(page)
        if method == "read_snapshot":
            return bridge.read_snapshot()
        if method == "read_person":
            return bridge.read_person(params["person_id"])
        if method == "read_nearby":
            return bridge.read_nearby(
                params["actor_id"], params["location_id"],
                params.get("after_cursor"), params.get("limit", 64),
            )
        if method == "read_activity_plan":
            return bridge.read_activity_plan(params["person_id"])
        if method == "read_memories":
            return bridge.read_memories(
                params["person_id"], params.get("limit", 64), params.get("before_sequence"),
            )
        if method == "dispatch_command":
            return asdict(bridge.dispatch_command(
                params["command_id"], params["actor_id"], params["action"],
                params.get("target_id"), params.get("arguments"),
            ))
        if method == "save_slot":
            return self._persistence.save_slot(params["slot_id"], bridge)
        if method == "load_slot":
            restored = self._persistence.load_slot(params["slot_id"])
            self._bridge = restored
            return {"slot_id": params["slot_id"], "world_time": restored.read_clock(), "recovery": self._persistence.last_recovery}
        if method == "list_slots":
            return self._persistence.list_slots()
        if method == "delete_slot":
            return {"deleted": self._persistence.delete_slot(params["slot_id"])}
        if method == "autosave":
            return self._persistence.autosave(bridge, params.get("keep", 3))
        if method == "shutdown":
            return {"stopping": True}
        raise ValueError("unsupported sidecar method")


class BridgeRequestHandler(socketserver.StreamRequestHandler):
    def handle(self) -> None:
        self.connection.settimeout(SOCKET_TIMEOUT_SECONDS)
        peer = self.client_address[0]
        if not ipaddress_is_loopback(peer):
            return
        while True:
            line = self.rfile.readline(MAX_REQUEST_BYTES + 1)
            if not line:
                return
            if len(line) > MAX_REQUEST_BYTES or not line.endswith(b"\n"):
                self._write({"id": None, "ok": False, "error": {"code": "request_too_large", "message": "request line exceeds the configured limit"}})
                return
            try:
                request = json.loads(line.decode("utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError):
                self._write({"id": None, "ok": False, "error": {"code": "invalid_json", "message": "request is not valid UTF-8 JSON"}})
                continue
            response = self.server.application.dispatch(request)
            self._write(response)
            if request.get("method") == "shutdown" and response.get("ok"):
                threading.Thread(target=self.server.shutdown, daemon=True).start()
                return

    def _write(self, response: dict[str, Any]) -> None:
        try:
            payload = json.dumps(response, ensure_ascii=False, separators=(",", ":"), allow_nan=False).encode("utf-8") + b"\n"
        except (TypeError, ValueError):
            payload = b'{"id":null,"ok":false,"error":{"code":"serialization_error","message":"response is not JSON-compatible"}}\n'
        if len(payload) > MAX_RESPONSE_BYTES:
            payload = b'{"id":null,"ok":false,"error":{"code":"response_too_large","message":"response exceeds the configured limit; use bounded reads"}}\n'
        self.wfile.write(payload)
        self.wfile.flush()


def ipaddress_is_loopback(value: str) -> bool:
    import ipaddress
    try:
        return ipaddress.ip_address(value).is_loopback
    except ValueError:
        return False


class BridgeTCPServer(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True
    request_queue_size = 8

    def __init__(self, address: tuple[str, int], application: BridgeApplication):
        if address[0] != "127.0.0.1":
            raise ValueError("the simulation sidecar must bind to 127.0.0.1 only")
        self.application = application
        super().__init__(address, BridgeRequestHandler)


def _default_data_dir() -> Path:
    if os.name == "nt" and os.environ.get("LOCALAPPDATA"):
        return Path(os.environ["LOCALAPPDATA"]) / "LIFE SIMULATION WORLD" / "saves"
    return Path.home() / ".local" / "share" / "life-simulation-world" / "saves"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=_default_data_dir())
    parser.add_argument("--port", type=int, default=47621)
    parser.add_argument("--token", default=None, help="session token; generated securely when omitted")
    parser.add_argument("--ready-file", type=Path, default=None)
    args = parser.parse_args(argv)
    if not 0 <= args.port <= 65535:
        parser.error("--port must be between 0 and 65535")
    token = args.token or secrets.token_urlsafe(32)
    application = BridgeApplication(args.data_dir, token)
    server = BridgeTCPServer(("127.0.0.1", args.port), application)
    ready = {
        "host": "127.0.0.1", "port": server.server_address[1],
        "token": token, "protocol_version": PROTOCOL_VERSION,
        "contract_version": CONTRACT_VERSION, "api_revision": API_REVISION,
    }
    if args.ready_file is not None:
        args.ready_file.parent.mkdir(parents=True, exist_ok=True)
        descriptor, temporary = tempfile.mkstemp(prefix=".sidecar-ready-", dir=args.ready_file.parent)
        try:
            with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
                json.dump(ready, handle, sort_keys=True)
                handle.flush()
                os.fsync(handle.fileno())
            os.replace(temporary, args.ready_file)
        finally:
            Path(temporary).unlink(missing_ok=True)
    else:
        print("SIDECAR_READY " + json.dumps(ready, sort_keys=True), file=sys.stderr, flush=True)
    def request_shutdown(_signum: int, _frame: Any) -> None:
        # shutdown() must run off the serve_forever thread.
        threading.Thread(target=server.shutdown, daemon=True).start()

    previous_int = signal.signal(signal.SIGINT, request_shutdown)
    previous_term = signal.signal(signal.SIGTERM, request_shutdown)
    try:
        server.serve_forever(poll_interval=0.25)
    finally:
        signal.signal(signal.SIGINT, previous_int)
        signal.signal(signal.SIGTERM, previous_term)
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
