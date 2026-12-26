#!/usr/bin/env python3
"""Windows loopback JSON-lines transport for the shared SimulationBridge host.

The allowlisted BridgeApplication and authoritative Python domain/persistence
logic live in simulation_host.py and are shared with Android's in-process host.
This module owns only desktop process and loopback transport lifecycle.
"""
from __future__ import annotations

import argparse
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
TOOLS_DIRECTORY = Path(__file__).resolve().parent
REFERENCE_SOURCE = REPOSITORY_ROOT / "prototype" / "reference_sim" / "src"
for import_directory in (TOOLS_DIRECTORY, REFERENCE_SOURCE):
    if str(import_directory) not in sys.path:
        sys.path.insert(0, str(import_directory))

from simulation_host import (
    API_REVISION,
    CONTRACT_VERSION,
    MAX_REQUEST_BYTES,
    MAX_RESPONSE_BYTES,
    PROTOCOL_VERSION,
    BridgeApplication,
)
SOCKET_TIMEOUT_SECONDS = 10.0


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
