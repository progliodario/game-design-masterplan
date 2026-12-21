"""Versioned, immutable workplace-attendance claim and assertion contracts.

This module defines an additive domain contract. Factory functions validate
references against a World but do not mutate it or persist new state.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from enum import Enum
from hashlib import sha256
import json
from typing import Any


CLAIM_NAMESPACE = "npc.workplace_attendance/v1"
ASSERTION_NAMESPACE = "npc.workplace_attendance.assertion/v1"
CLAIM_PREDICATE = "present_at_workplace"


class WorkplaceAttendancePolarity(str, Enum):
    POSITIVE = "positive"
    NEGATIVE = "negative"
    UNKNOWN = "unknown"


class WorkplaceAttendanceEvidenceRelation(str, Enum):
    ASSERTS = "asserts"
    SUPPORTS = "supports"
    REFUTES = "refutes"
    QUALIFIES = "qualifies"
    MENTIONS = "mentions"
    UNKNOWN = "unknown"


def _stable_id(value: object, field_name: str) -> str:
    if (
        not isinstance(value, str)
        or not value
        or value != value.strip()
        or any(ord(character) < 32 or ord(character) == 127 for character in value)
    ):
        raise ValueError(
            f"{field_name} must be a non-empty stable ID without surrounding whitespace or control characters"
        )
    return value


def _utc_datetime(value: object, field_name: str) -> datetime:
    if not isinstance(value, datetime) or value.tzinfo is None:
        raise ValueError(f"{field_name} must be a timezone-aware UTC datetime")
    try:
        offset = value.utcoffset()
    except Exception:
        raise ValueError(f"{field_name} must be a timezone-aware UTC datetime") from None
    if offset != timedelta(0):
        raise ValueError(f"{field_name} must be expressed in UTC")
    try:
        return value.astimezone(timezone.utc)
    except (OverflowError, ValueError):
        raise ValueError(f"{field_name} must be a valid UTC datetime") from None


def _utc_text(value: datetime) -> str:
    return value.isoformat(timespec="microseconds").replace("+00:00", "Z")


def _identity_digest(payload: dict[str, Any]) -> str:
    canonical = json.dumps(
        payload,
        ensure_ascii=False,
        allow_nan=False,
        sort_keys=True,
        separators=(",", ":"),
    )
    return sha256(canonical.encode("utf-8")).hexdigest()


@dataclass(frozen=True)
class WorkplaceAttendanceClaim:
    """One canonical proposition over a half-open UTC validity interval."""

    subject_person_id: str
    workplace_building_id: str
    valid_from: datetime
    valid_until: datetime

    def __post_init__(self) -> None:
        _stable_id(self.subject_person_id, "subject_person_id")
        _stable_id(self.workplace_building_id, "workplace_building_id")
        valid_from = _utc_datetime(self.valid_from, "valid_from")
        valid_until = _utc_datetime(self.valid_until, "valid_until")
        if valid_from >= valid_until:
            raise ValueError(
                "workplace-attendance validity interval must satisfy valid_from < valid_until"
            )
        object.__setattr__(self, "valid_from", valid_from)
        object.__setattr__(self, "valid_until", valid_until)

    @property
    def claim_id(self) -> str:
        return f"{CLAIM_NAMESPACE}:{_identity_digest(self._identity_payload())}"

    def _identity_payload(self) -> dict[str, str]:
        return {
            "namespace": CLAIM_NAMESPACE,
            "predicate": CLAIM_PREDICATE,
            "subject_person_id": self.subject_person_id,
            "workplace_building_id": self.workplace_building_id,
            "valid_from": _utc_text(self.valid_from),
            "valid_until": _utc_text(self.valid_until),
            "interval_semantics": "half_open",
        }

    def to_dict(self) -> dict[str, Any]:
        return {
            "claim_id": self.claim_id,
            "namespace": CLAIM_NAMESPACE,
            "predicate": CLAIM_PREDICATE,
            "subject_person_id": self.subject_person_id,
            "workplace_building_id": self.workplace_building_id,
            "valid_from": _utc_text(self.valid_from),
            "valid_until": _utc_text(self.valid_until),
            "interval_semantics": "half_open",
        }


@dataclass(frozen=True)
class WorkplaceAttendanceEvidenceLink:
    """An explicit typed link from one existing event to an assertion."""

    event_id: str
    relation: WorkplaceAttendanceEvidenceRelation

    def __post_init__(self) -> None:
        _stable_id(self.event_id, "event_id")
        try:
            relation = WorkplaceAttendanceEvidenceRelation(self.relation)
        except (TypeError, ValueError):
            raise ValueError(
                "unsupported workplace-attendance evidence relation"
            ) from None
        object.__setattr__(self, "relation", relation)

    def to_dict(self) -> dict[str, str]:
        return {"event_id": self.event_id, "relation": self.relation.value}


@dataclass(frozen=True)
class WorkplaceAttendanceAssertion:
    """One source-bound assertion; its polarity is not part of claim identity."""

    claim: WorkplaceAttendanceClaim
    polarity: WorkplaceAttendancePolarity
    recorded_at: datetime
    evidence_links: tuple[WorkplaceAttendanceEvidenceLink, ...]
    source_account_id: str | None = None

    def __post_init__(self) -> None:
        if not isinstance(self.claim, WorkplaceAttendanceClaim):
            raise ValueError("claim must be a WorkplaceAttendanceClaim")
        try:
            polarity = WorkplaceAttendancePolarity(self.polarity)
        except (TypeError, ValueError):
            raise ValueError(
                "unsupported workplace-attendance assertion polarity"
            ) from None
        recorded_at = _utc_datetime(self.recorded_at, "recorded_at")
        if self.source_account_id is not None:
            _stable_id(self.source_account_id, "source_account_id")
        if not isinstance(self.evidence_links, (tuple, list)):
            raise ValueError("evidence_links must be a tuple or list of typed links")
        links = tuple(self.evidence_links)
        if not links:
            raise ValueError(
                "a workplace-attendance assertion requires at least one explicit evidence link"
            )
        if any(not isinstance(link, WorkplaceAttendanceEvidenceLink) for link in links):
            raise ValueError(
                "evidence_links must contain only WorkplaceAttendanceEvidenceLink values"
            )
        event_ids = [link.event_id for link in links]
        if len(event_ids) != len(set(event_ids)):
            raise ValueError("evidence_links must not repeat an event ID")
        object.__setattr__(self, "polarity", polarity)
        object.__setattr__(self, "recorded_at", recorded_at)
        object.__setattr__(self, "evidence_links", links)

    @property
    def claim_id(self) -> str:
        """Expose the proposition identity without folding it into assertion identity."""
        return self.claim.claim_id

    @property
    def assertion_id(self) -> str:
        links = sorted(
            (link.to_dict() for link in self.evidence_links),
            key=lambda item: (item["event_id"], item["relation"]),
        )
        payload = {
            "namespace": ASSERTION_NAMESPACE,
            "claim_id": self.claim.claim_id,
            "polarity": self.polarity.value,
            "source_account_id": self.source_account_id,
            "recorded_at": _utc_text(self.recorded_at),
            "evidence_links": links,
        }
        return f"{ASSERTION_NAMESPACE}:{_identity_digest(payload)}"

    def to_dict(self) -> dict[str, Any]:
        return {
            "assertion_id": self.assertion_id,
            "claim_id": self.claim.claim_id,
            "claim": self.claim.to_dict(),
            "polarity": self.polarity.value,
            "source_account_id": self.source_account_id,
            "recorded_at": _utc_text(self.recorded_at),
            "evidence_links": [link.to_dict() for link in self.evidence_links],
        }


def _validate_world_entities(
    world: Any, subject_person_id: str, workplace_building_id: str
) -> None:
    people = getattr(world, "people", None)
    buildings = getattr(world, "buildings", None)
    if not isinstance(people, dict) or not isinstance(buildings, dict):
        raise ValueError("world must expose person and building registries")
    person = people.get(subject_person_id)
    if person is None or getattr(person, "person_id", None) != subject_person_id:
        raise ValueError(f"unknown subject person ID: {subject_person_id}")
    building = buildings.get(workplace_building_id)
    if (
        building is None
        or getattr(building, "building_id", None) != workplace_building_id
    ):
        raise ValueError(f"unknown workplace building ID: {workplace_building_id}")


def create_workplace_attendance_claim(
    world: Any,
    subject_person_id: str,
    workplace_building_id: str,
    valid_from: datetime,
    valid_until: datetime,
) -> WorkplaceAttendanceClaim:
    """Create a claim only for stable person/building IDs registered in world."""
    claim = WorkplaceAttendanceClaim(
        subject_person_id=subject_person_id,
        workplace_building_id=workplace_building_id,
        valid_from=valid_from,
        valid_until=valid_until,
    )
    _validate_world_entities(
        world, claim.subject_person_id, claim.workplace_building_id
    )
    return claim


def create_workplace_attendance_assertion(
    world: Any,
    claim: WorkplaceAttendanceClaim,
    polarity: WorkplaceAttendancePolarity,
    evidence_links: tuple[WorkplaceAttendanceEvidenceLink, ...]
    | list[WorkplaceAttendanceEvidenceLink],
    source_account_id: str | None = None,
    recorded_at: datetime | None = None,
) -> WorkplaceAttendanceAssertion:
    """Build an assertion after validating entity and event references; never mutate world."""
    if not isinstance(claim, WorkplaceAttendanceClaim):
        raise ValueError("claim must be a WorkplaceAttendanceClaim")
    _validate_world_entities(
        world, claim.subject_person_id, claim.workplace_building_id
    )

    if recorded_at is None:
        world_clock = getattr(world, "clock", None)
        if not isinstance(world_clock, datetime) or world_clock.tzinfo is None:
            raise ValueError("world must expose a timezone-aware clock")
        recorded_at = world_clock.astimezone(timezone.utc)

    assertion = WorkplaceAttendanceAssertion(
        claim=claim,
        polarity=polarity,
        recorded_at=recorded_at,
        evidence_links=evidence_links,
        source_account_id=source_account_id,
    )

    events = getattr(world, "events", None)
    if not isinstance(events, list):
        raise ValueError("world must expose its event history")
    known_event_ids: set[str] = set()
    for event in events:
        event_id = getattr(event, "event_id", None)
        if isinstance(event_id, str) and event_id:
            if event_id in known_event_ids:
                raise ValueError("world event history contains duplicate event IDs")
            known_event_ids.add(event_id)
    missing = [
        link.event_id
        for link in assertion.evidence_links
        if link.event_id not in known_event_ids
    ]
    if missing:
        raise ValueError(f"unknown evidence event ID(s): {', '.join(missing)}")
    return assertion
