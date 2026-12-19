"""Small deterministic simulation kernel used to test design assumptions."""
from __future__ import annotations

from dataclasses import dataclass, field, asdict
from datetime import datetime, timedelta, timezone
from typing import Any
import json


@dataclass(frozen=True)
class Event:
    event_id: str
    kind: str
    timestamp: str
    cause: str
    participants: tuple[str, ...]
    payload: dict[str, Any] = field(default_factory=dict)


@dataclass
class Person:
    person_id: str
    name: str
    money_cents: int = 0
    energy: int = 100
    schedule: list[dict[str, str]] = field(default_factory=list)
    memories: list[str] = field(default_factory=list)

    def __post_init__(self) -> None:
        if not self.person_id.strip():
            raise ValueError("person_id must be non-empty")
        if self.money_cents < 0:
            raise ValueError("money_cents cannot be negative in this prototype")
        if not 0 <= self.energy <= 100:
            raise ValueError("energy must be between 0 and 100")


@dataclass(frozen=True)
class Transaction:
    transaction_id: str
    payer_id: str
    payee_id: str
    amount_cents: int
    reason: str
    timestamp: str


class World:
    """Deterministic world state with stable IDs and an auditable event ledger."""

    def __init__(self, start: datetime | None = None) -> None:
        start = start or datetime(2026, 1, 1, tzinfo=timezone.utc)
        if start.tzinfo is None:
            raise ValueError("world clock must be timezone-aware")
        self.clock = start
        self.people: dict[str, Person] = {}
        self.events: list[Event] = []
        self.transactions: list[Transaction] = []
        self.relationships: dict[tuple[str, str, str], int] = {}
        self._event_counter = 0
        self._transaction_counter = 0

    def add_person(self, person: Person) -> None:
        if person.person_id in self.people:
            raise ValueError(f"duplicate person ID: {person.person_id}")
        self.people[person.person_id] = person
        self.emit("person.created", "character_creation", (person.person_id,), {"name": person.name})

    def emit(self, kind: str, cause: str, participants: tuple[str, ...], payload: dict[str, Any] | None = None) -> Event:
        missing = [pid for pid in participants if pid not in self.people]
        if missing:
            raise ValueError(f"unknown participants: {missing}")
        self._event_counter += 1
        event = Event(
            event_id=f"evt-{self._event_counter:06d}",
            kind=kind,
            timestamp=self.clock.isoformat(),
            cause=cause,
            participants=participants,
            payload=payload or {},
        )
        self.events.append(event)
        for pid in participants:
            self.people[pid].memories.append(event.event_id)
        return event

    def advance(self, minutes: int) -> None:
        if minutes < 0:
            raise ValueError("world time cannot move backwards")
        self.clock += timedelta(minutes=minutes)
        self.emit("world.time_advanced", "clock_tick", tuple(), {"minutes": minutes})

    def set_relationship(self, from_id: str, to_id: str, dimension: str, value: int) -> None:
        if from_id == to_id:
            raise ValueError("self relationship edges are not supported")
        if from_id not in self.people or to_id not in self.people:
            raise ValueError("both relationship participants must exist")
        if not 0 <= value <= 100:
            raise ValueError("relationship values must be between 0 and 100")
        self.relationships[(from_id, to_id, dimension)] = value
        self.emit("relationship.changed", "social_interaction", (from_id, to_id),
                  {"from": from_id, "to": to_id, "dimension": dimension, "value": value})

    def transfer(self, payer_id: str, payee_id: str, amount_cents: int, reason: str) -> Transaction:
        if payer_id not in self.people or payee_id not in self.people:
            raise ValueError("payer and payee must exist")
        if payer_id == payee_id:
            raise ValueError("self-transfer is not supported")
        if amount_cents <= 0:
            raise ValueError("amount must be positive")
        payer = self.people[payer_id]
        payee = self.people[payee_id]
        if payer.money_cents < amount_cents:
            raise ValueError("insufficient funds")
        self._transaction_counter += 1
        transaction = Transaction(
            transaction_id=f"txn-{self._transaction_counter:06d}",
            payer_id=payer_id,
            payee_id=payee_id,
            amount_cents=amount_cents,
            reason=reason,
            timestamp=self.clock.isoformat(),
        )
        # Validate all conditions before mutating either balance.
        payer.money_cents -= amount_cents
        payee.money_cents += amount_cents
        self.transactions.append(transaction)
        self.emit("economy.transfer", "ledger_transaction", (payer_id, payee_id),
                  {"transaction_id": transaction.transaction_id, "amount_cents": amount_cents, "reason": reason})
        return transaction

    def run_due_schedule(self) -> list[Event]:
        """Execute simple schedule entries matching the current HH:MM clock."""
        due: list[Event] = []
        current = self.clock.strftime("%H:%M")
        for person in sorted(self.people.values(), key=lambda p: p.person_id):
            for item in person.schedule:
                if item.get("time") == current and item.get("completed", "false") != "true":
                    item["completed"] = "true"
                    due.append(self.emit("npc.schedule_action", "scheduled_commitment", (person.person_id,),
                                         {"activity": item.get("activity", "unspecified"), "time": current}))
        return due

    def snapshot(self) -> dict[str, Any]:
        return {
            "schema_version": 1,
            "clock": self.clock.isoformat(),
            "people": {pid: asdict(person) for pid, person in sorted(self.people.items())},
            "events": [asdict(event) for event in self.events],
            "transactions": [asdict(txn) for txn in self.transactions],
            "relationships": [
                {"from": a, "to": b, "dimension": d, "value": v}
                for (a, b, d), v in sorted(self.relationships.items())
            ],
            "counters": {"event": self._event_counter, "transaction": self._transaction_counter},
        }

    def to_json(self) -> str:
        return json.dumps(self.snapshot(), ensure_ascii=False, sort_keys=True, indent=2)
