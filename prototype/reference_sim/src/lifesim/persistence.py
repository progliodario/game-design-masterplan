"""Engine-neutral persistence service over the reference SaveStore.

The host passes a SimulationBridge; this module snapshots it into a detached
World and delegates all file/envelope work to SaveStore.
"""
from __future__ import annotations

from copy import deepcopy
import json
from typing import Any

from .engine_bridge import SimulationBridge
from .kernel import World
from .save_store import SaveStore


class SimulationPersistence:
    """Kernel-owned slot operations for hosts that only know the bridge API."""

    def __init__(self, store: SaveStore):
        if not isinstance(store, SaveStore):
            raise TypeError("SimulationPersistence requires a SaveStore instance")
        self.__store = store

    @staticmethod
    def _detached_world(bridge: SimulationBridge) -> World:
        if not isinstance(bridge, SimulationBridge):
            raise TypeError("persistence operations require a SimulationBridge instance")
        snapshot = bridge.read_snapshot()
        return World.from_json(json.dumps(
            snapshot, ensure_ascii=False, sort_keys=True, separators=(",", ":")
        ))

    @property
    def last_recovery(self) -> str | None:
        """Return the SaveStore recovery source from the most recent load."""
        return self.__store.last_recovery

    def save_slot(self, slot_id: str, bridge: SimulationBridge) -> dict[str, Any]:
        """Save a consistent detached bridge snapshot through SaveStore."""
        return self.__store.save_slot(slot_id, self._detached_world(bridge))

    def load_slot(self, slot_id: str) -> SimulationBridge:
        """Load and validate a slot, returning a fresh bridge over its World."""
        return SimulationBridge(self.__store.load_slot(slot_id))

    def list_slots(self) -> list[dict[str, Any]]:
        """Return detached slot metadata without exposing SaveStore internals."""
        return deepcopy(self.__store.list_slots())

    def delete_slot(self, slot_id: str) -> bool:
        """Delete a slot and its backup using SaveStore's coordinated operation."""
        return self.__store.delete_slot(slot_id)

    def autosave(self, bridge: SimulationBridge, keep: int = 3) -> dict[str, Any]:
        """Rotate autosaves and save a detached bridge snapshot."""
        return self.__store.autosave(self._detached_world(bridge), keep=keep)
