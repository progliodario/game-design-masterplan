"""Engine-neutral host contract for the reference simulation kernel.

This is a small adapter boundary, not a game-engine integration. The host sees
frozen receipts and detached data transfer objects; it never receives live
kernel entities or mutable persistence internals.
"""
from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass
import json
import re
from threading import RLock
from typing import Any

from .kernel import Event, World


@dataclass(frozen=True)
class AdvanceReceipt:
    """Result of advancing the authoritative world clock by whole minutes."""

    start_time: str
    end_time: str
    advanced_minutes: int
    first_event_sequence: int | None
    last_event_sequence: int | None
    emitted_event_count: int


@dataclass(frozen=True)
class BridgeEvent:
    """Detached event DTO; payload mutations cannot change the kernel event."""

    sequence: int
    event_id: str
    kind: str
    timestamp: str
    cause: str
    participants: tuple[str, ...]
    payload: dict[str, Any]


@dataclass(frozen=True)
class EventPage:
    """A bounded page of events and the cursor to use for the next page."""

    events: tuple[BridgeEvent, ...]
    next_sequence: int
    has_more: bool


class SimulationBridge:
    """Versioned, engine-neutral read/clock façade over one authoritative World.

    All calls made through this façade are serialized. Once a host hands a World
    to the bridge, it must stop mutating that World directly and route simulation
    access through this object. Rendering threads should consume copied DTOs and
    snapshots rather than share kernel entities.
    """

    CONTRACT_VERSION = 1
    MAX_EVENT_PAGE_SIZE = 4096
    _EVENT_ID = re.compile(r"^evt-(\d+)$")

    def __init__(self, world: World):
        if not isinstance(world, World):
            raise TypeError("SimulationBridge requires a World instance")
        self.__world = world
        self.__lock = RLock()

    @staticmethod
    def _require_non_negative_integer(value: int, field_name: str) -> None:
        if not isinstance(value, int) or isinstance(value, bool) or value < 0:
            raise ValueError(f"{field_name} must be a non-negative integer")

    @classmethod
    def _event_sequence(cls, event: Event, expected: int) -> int:
        match = cls._EVENT_ID.fullmatch(event.event_id)
        if match is None or int(match.group(1)) != expected:
            raise ValueError("world event log is not contiguous")
        return expected

    @staticmethod
    def _event_dto(event: Event, sequence: int) -> BridgeEvent:
        return BridgeEvent(
            sequence=sequence,
            event_id=event.event_id,
            kind=event.kind,
            timestamp=event.timestamp,
            cause=event.cause,
            participants=tuple(event.participants),
            payload=deepcopy(event.payload),
        )

    def read_clock(self) -> str:
        """Return the kernel's current timezone-aware world timestamp."""
        with self.__lock:
            return self.__world.clock.isoformat()

    def advance_world(self, minutes: int) -> AdvanceReceipt:
        """Advance authoritative simulation time by an exact whole-minute count."""
        self._require_non_negative_integer(minutes, "minutes")
        with self.__lock:
            start_time = self.__world.clock.isoformat()
            previous_event_count = len(self.__world.events)
            self.__world.advance(minutes)
            end_time = self.__world.clock.isoformat()
            final_event_count = len(self.__world.events)
            emitted = final_event_count - previous_event_count
            if emitted < 0:
                raise RuntimeError("world event log shrank during bridge advancement")
            return AdvanceReceipt(
                start_time=start_time,
                end_time=end_time,
                advanced_minutes=minutes,
                first_event_sequence=previous_event_count + 1 if emitted else None,
                last_event_sequence=final_event_count if emitted else None,
                emitted_event_count=emitted,
            )

    def read_events(self, after_sequence: int = 0, limit: int = 128) -> EventPage:
        """Read events after a one-based sequence cursor, in bounded pages.

        Pass the returned next_sequence as after_sequence on the next call.
        Sequence zero means no events have been consumed.
        """
        self._require_non_negative_integer(after_sequence, "after_sequence")
        if (
            not isinstance(limit, int)
            or isinstance(limit, bool)
            or not 1 <= limit <= self.MAX_EVENT_PAGE_SIZE
        ):
            raise ValueError(
                f"limit must be an integer between 1 and {self.MAX_EVENT_PAGE_SIZE}"
            )
        with self.__lock:
            event_count = len(self.__world.events)
            if after_sequence > event_count:
                raise ValueError("after_sequence cannot be ahead of the event log")
            end_sequence = min(event_count, after_sequence + limit)
            page = tuple(
                self._event_dto(
                    self.__world.events[index],
                    self._event_sequence(self.__world.events[index], index + 1),
                )
                for index in range(after_sequence, end_sequence)
            )
            return EventPage(
                events=page,
                next_sequence=end_sequence if page else after_sequence,
                has_more=end_sequence < event_count,
            )

    def read_snapshot(self) -> dict[str, Any]:
        """Return a detached JSON-compatible snapshot for controlled host reads.

        This is intended for bootstrap, diagnostics or full state rebuilds—not
        as a per-render-frame polling mechanism.
        """
        with self.__lock:
            return json.loads(self.__world.to_json())
