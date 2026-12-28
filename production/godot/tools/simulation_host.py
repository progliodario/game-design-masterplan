"""Transport-neutral SimulationBridge application shared by desktop and Android hosts.

The desktop sidecar and Android embedded-CPython GDExtension both call this
same allowlisted dispatcher. Only detached JSON-compatible values cross the
host boundary; the authoritative World and SaveStore stay inside Python.
"""
from __future__ import annotations

from dataclasses import asdict, is_dataclass
import hmac
import os
import threading
from typing import Any

from lifesim.persistence import SimulationPersistence
from lifesim.kernel import Person, StorageContainer
from lifesim.save_store import SaveStore
from lifesim.scenarios import build_demo_world
from lifesim.engine_bridge import SimulationBridge

PROTOCOL_VERSION = 1
CONTRACT_VERSION = 1
API_REVISION = 19
PLAYER_PERSON_ID = "player-protagonist"
MAX_REQUEST_BYTES = 256 * 1024
MAX_RESPONSE_BYTES = 4 * 1024 * 1024


def _json_value(value: Any) -> Any:
    if is_dataclass(value):
        return asdict(value)
    return value


class BridgeApplication:
    """Serializes transport calls and swaps the active bridge on slot restore."""

    @staticmethod
    def _ensure_player_person(bridge: SimulationBridge) -> None:
        """Seed the controlled protagonist once; preserve identity on every restore."""
        bridge.ensure_person(Person(
            PLAYER_PERSON_ID,
            "Protagonista",
            money_cents=5000,
            energy=82,
            skills={"customer_service": 20},
            needs={
                "hunger": 24,
                "thirst": 10,
                "hygiene": 32,
                "energy": 18,
                "stress": 10,
                "social": 46,
            },
            location_id="node-residence-a",
            home_id="building-residence-a",
        ))
        bridge.ensure_storage_container(StorageContainer(
            "container-player-pantry", "Dispensa di casa",
            "building-residence-a", PLAYER_PERSON_ID, 50000,
        ))
        bridge.ensure_storage_container(StorageContainer(
            "container-player-cupboard", "Armadio personale",
            "building-residence-a", PLAYER_PERSON_ID, 30000,
        ))
        bridge.ensure_storage_container(StorageContainer(
            "container-player-market-locker", "Armadietto personale Market",
            "building-market", PLAYER_PERSON_ID, 25000,
        ))

    METHODS = (
        "hello", "read_clock", "advance_world", "read_events", "read_snapshot",
        "read_person", "read_nearby", "read_social_context", "read_shop_catalog", "read_storage_container", "read_accessible_storage_containers", "read_activity_plan", "read_memories",
        "dispatch_command", "save_slot", "load_slot", "list_slots",
        "delete_slot", "autosave", "shutdown",
    )

    def __init__(self, data_dir: str | os.PathLike[str], token: str, transport: str = "loopback-jsonl"):
        if not isinstance(token, str) or len(token) < 24:
            raise ValueError("sidecar session token must contain at least 24 characters")
        if transport not in {"loopback-jsonl", "in-process"}:
            raise ValueError("unsupported SimulationBridge transport")
        self._token = token
        self._transport = transport
        self._lock = threading.RLock()
        self._store = SaveStore(data_dir)
        self._persistence = SimulationPersistence(self._store)
        world = build_demo_world()
        # The protagonist joins the residence shared by Ada and Luca.
        # Reserve one additional capacity place before assigning home occupancy.
        world.buildings["building-residence-a"].capacity = max(
            world.buildings["building-residence-a"].capacity, 3
        )
        self._bridge = SimulationBridge(world)
        self._ensure_player_person(self._bridge)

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
        except FileNotFoundError as exc:
            return {"id": request_id, "ok": False, "error": {"code": "not_found", "message": str(exc)}}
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
                "transport": self._transport,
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
        if method == "read_social_context":
            return bridge.read_social_context(
                params["actor_id"], params["target_id"], params.get("channel", "in_person"),
            )
        if method == "read_nearby":
            return bridge.read_nearby(
                params["actor_id"], params["location_id"],
                params.get("after_cursor"), params.get("limit", 64),
            )
        if method == "read_shop_catalog":
            return bridge.read_shop_catalog(params["actor_id"], params["business_id"])
        if method == "read_storage_container":
            return bridge.read_storage_container(params["actor_id"], params["container_id"])
        if method == "read_accessible_storage_containers":
            return bridge.read_accessible_storage_containers(params["actor_id"])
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
            return self._persistence.save_slot(
                params["slot_id"], bridge, params.get("presentation_state")
            )
        if method == "load_slot":
            restored, presentation_state = self._persistence.load_slot_record(params["slot_id"])
            self._ensure_player_person(restored)
            self._bridge = restored
            return {
                "slot_id": params["slot_id"],
                "world_time": restored.read_clock(),
                "recovery": self._persistence.last_recovery,
                "presentation_state": presentation_state,
            }
        if method == "list_slots":
            return self._persistence.list_slots()
        if method == "delete_slot":
            return {"deleted": self._persistence.delete_slot(params["slot_id"])}
        if method == "autosave":
            return self._persistence.autosave(bridge, params.get("keep", 3))
        if method == "shutdown":
            return {"stopping": True}
        raise ValueError("unsupported sidecar method")
