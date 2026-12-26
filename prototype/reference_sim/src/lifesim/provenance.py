"""Read-only, typed acquisition-provenance projection over existing NPC events.

The projection preserves only provenance that is explicitly recorded. It does
not infer perception, comprehension, account truth, incident identity or
independence, and it never mutates the supplied World.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any


class EvidenceAcquisitionMode(str, Enum):
    RECORDED_COLOCATED_OBSERVATION = "recorded_co_located_observation"
    IN_PERSON_RELAY = "in_person_relay"
    INFERENCE = "inference"
    CONTESTATION = "contestation"
    UNKNOWN = "unknown"


class ProvenanceStatus(str, Enum):
    COMPLETE = "complete"
    INCOMPLETE = "incomplete"
    UNKNOWN = "unknown"


class InformationPathStatus(str, Enum):
    COMPLETE = "complete"
    INCOMPLETE = "incomplete"
    UNKNOWN = "unknown"
    NOT_APPLICABLE = "not_applicable"


def _stable_id(value: object) -> bool:
    return (
        isinstance(value, str)
        and bool(value)
        and value == value.strip()
        and not any(ord(character) < 32 or ord(character) == 127 for character in value)
    )


def _id_tuple(value: object, *, minimum: int = 1, maximum: int = 64) -> tuple[str, ...] | None:
    if not isinstance(value, (list, tuple)) or not minimum <= len(value) <= maximum:
        return None
    if any(not _stable_id(item) for item in value) or len(value) != len(set(value)):
        return None
    return tuple(value)


def _registered_person(world: Any, person_id: str | None) -> bool:
    people = getattr(world, "people", None)
    if not isinstance(people, dict) or person_id is None:
        return False
    person = people.get(person_id)
    return person is not None and getattr(person, "person_id", None) == person_id


def _source_snapshot_matches(source: Any, payload: dict[str, Any]) -> bool:
    """Check the detached source snapshot recorded by observation/relay events."""
    return (
        payload.get("source_kind") == getattr(source, "kind", None)
        and payload.get("source_timestamp") == getattr(source, "timestamp", None)
        and payload.get("source_cause") == getattr(source, "cause", None)
        and payload.get("source_participants") == list(getattr(source, "participants", ()))
        and payload.get("source_payload") == getattr(source, "payload", None)
    )


def _evidence_snapshot_matches(source: Any, record: object) -> bool:
    if not isinstance(record, dict):
        return False
    return (
        record.get("event_id") == getattr(source, "event_id", None)
        and record.get("kind") == getattr(source, "kind", None)
        and record.get("timestamp") == getattr(source, "timestamp", None)
        and record.get("cause") == getattr(source, "cause", None)
        and record.get("participants") == list(getattr(source, "participants", ()))
        and record.get("payload") == getattr(source, "payload", None)
    )


def _valid_relay_path(
    event: Any,
    payload: dict[str, Any],
    path: tuple[str, ...],
    events_by_id: dict[str, Any],
    sender_id: str,
    recipient_id: str,
    source_event_id: str,
) -> bool:
    """Validate every explicit previous-relay edge; never repair or synthesize it."""
    event_id = getattr(event, "event_id", None)
    if (
        not path
        or len(path) > 8
        or len(path) != len(set(path))
        or event_id in path
        or any(item not in events_by_id for item in path)
        or payload.get("root_source_event_id") != path[0]
        or source_event_id != path[-1]
        or payload.get("lineage_event_ids") != list(path)
        or payload.get("transmission_depth") != len(path)
        or isinstance(payload.get("transmission_depth"), bool)
        or payload.get("source_event_id") != path[-1]
    ):
        return False

    root = events_by_id[path[0]]
    if getattr(root, "kind", None) == "npc.memory_shared":
        return False

    for index in range(1, len(path)):
        previous_id = path[index - 1]
        relay = events_by_id[path[index]]
        relay_payload = getattr(relay, "payload", None)
        if not isinstance(relay_payload, dict):
            return False
        relay_participants = getattr(relay, "participants", ())
        relay_sender = relay_payload.get("sender_id")
        relay_recipient = relay_payload.get("recipient_id")
        if (
            getattr(relay, "kind", None) != "npc.memory_shared"
            or relay_payload.get("source_event_id") != previous_id
            or relay_payload.get("root_source_event_id") != path[0]
            or relay_payload.get("lineage_event_ids") != list(path[:index])
            or relay_payload.get("transmission_depth") != index
            or isinstance(relay_payload.get("transmission_depth"), bool)
            or not _source_snapshot_matches(events_by_id[previous_id], relay_payload)
            or not _stable_id(relay_sender)
            or not _stable_id(relay_recipient)
            or relay_participants != (relay_sender, relay_recipient)
        ):
            return False

    return (
        getattr(event, "kind", None) == "npc.memory_shared"
        and getattr(event, "cause", None) == "in_person_memory_sharing"
        and getattr(event, "participants", ()) == (sender_id, recipient_id)
        and payload.get("sender_id") == sender_id
        and payload.get("recipient_id") == recipient_id
    )


@dataclass(frozen=True)
class EvidenceAcquisitionMetadata:
    """Detached provenance facts for one acquisition event, not an independence verdict."""

    acquisition_event_id: str
    acquisition_mode: EvidenceAcquisitionMode
    observer_person_id: str | None = None
    account_author_person_id: str | None = None
    recipient_person_id: str | None = None
    channel_id: str | None = None
    source_event_ids: tuple[str, ...] | None = None
    information_path_event_ids: tuple[str, ...] | None = None
    provenance_status: ProvenanceStatus = ProvenanceStatus.UNKNOWN
    information_path_status: InformationPathStatus = InformationPathStatus.UNKNOWN

    def __post_init__(self) -> None:
        if not _stable_id(self.acquisition_event_id):
            raise ValueError("acquisition_event_id must be a non-empty stable ID")
        for field_name in (
            "observer_person_id",
            "account_author_person_id",
            "recipient_person_id",
            "channel_id",
        ):
            value = getattr(self, field_name)
            if value is not None and not _stable_id(value):
                raise ValueError(f"{field_name} must be a non-empty stable ID or None")
        for field_name in ("source_event_ids", "information_path_event_ids"):
            value = getattr(self, field_name)
            if value is not None:
                if not isinstance(value, tuple) or any(not _stable_id(item) for item in value):
                    raise ValueError(f"{field_name} must be a tuple of stable IDs or None")
                if len(value) != len(set(value)):
                    raise ValueError(f"{field_name} must not repeat event IDs")
        object.__setattr__(self, "acquisition_mode", EvidenceAcquisitionMode(self.acquisition_mode))
        object.__setattr__(self, "provenance_status", ProvenanceStatus(self.provenance_status))
        object.__setattr__(self, "information_path_status", InformationPathStatus(self.information_path_status))

    def to_dict(self) -> dict[str, Any]:
        return {
            "acquisition_event_id": self.acquisition_event_id,
            "acquisition_mode": self.acquisition_mode.value,
            "observer_person_id": self.observer_person_id,
            "account_author_person_id": self.account_author_person_id,
            "recipient_person_id": self.recipient_person_id,
            "channel_id": self.channel_id,
            "source_event_ids": None if self.source_event_ids is None else list(self.source_event_ids),
            "information_path_event_ids": (
                None if self.information_path_event_ids is None else list(self.information_path_event_ids)
            ),
            "provenance_status": self.provenance_status.value,
            "information_path_status": self.information_path_status.value,
        }


def _build_event_index(world: Any) -> dict[str, Any]:
    """Build one unambiguous event-ID index for a bounded read projection."""
    events = getattr(world, "events", None)
    if not isinstance(events, list):
        raise ValueError("world must expose its event history")
    events_by_id: dict[str, Any] = {}
    for item in events:
        event_id = getattr(item, "event_id", None)
        if not _stable_id(event_id):
            continue
        if event_id in events_by_id:
            raise ValueError("world event history contains duplicate event IDs")
        events_by_id[event_id] = item
    return events_by_id


def read_evidence_acquisition_metadata(
    world: Any, acquisition_event_id: str
) -> EvidenceAcquisitionMetadata:
    """Read explicit provenance from one existing event without changing the World.

    Unknown event kinds and legacy records without acquisition metadata remain
    UNKNOWN. Malformed or dangling references remain INCOMPLETE; no observer,
    account, channel or relay path is inferred from display text or participants.
    """
    return _read_evidence_acquisition_metadata(
        world, acquisition_event_id, _build_event_index(world)
    )


def _read_evidence_acquisition_metadata(
    world: Any, acquisition_event_id: str, events_by_id: dict[str, Any]
) -> EvidenceAcquisitionMetadata:
    if not _stable_id(acquisition_event_id):
        raise ValueError("acquisition_event_id must be a non-empty stable ID")
    event = events_by_id.get(acquisition_event_id)
    if event is None:
        raise ValueError(f"unknown acquisition event ID: {acquisition_event_id}")
    payload = getattr(event, "payload", None)
    if not isinstance(payload, dict):
        payload = {}

    kind = getattr(event, "kind", None)
    if kind == "npc.memory_observed":
        observer_id = payload.get("observer_id") if _stable_id(payload.get("observer_id")) else None
        source_id = payload.get("source_event_id") if _stable_id(payload.get("source_event_id")) else None
        source_ids = None if source_id is None else (source_id,)
        source = events_by_id.get(source_id) if source_id is not None else None
        complete = (
            observer_id is not None
            and source is not None
            and source_id != acquisition_event_id
            and _registered_person(world, observer_id)
            and getattr(event, "participants", ()) == (observer_id,)
            and observer_id not in getattr(source, "participants", ())
            and getattr(event, "cause", None) == "direct_co_located_observation"
            and getattr(event, "timestamp", None) == getattr(source, "timestamp", None)
            and payload.get("observation_mode") == "co_located_same_tick"
            and _source_snapshot_matches(source, payload)
        )
        return EvidenceAcquisitionMetadata(
            acquisition_event_id=acquisition_event_id,
            acquisition_mode=EvidenceAcquisitionMode.RECORDED_COLOCATED_OBSERVATION,
            observer_person_id=observer_id,
            source_event_ids=source_ids,
            provenance_status=ProvenanceStatus.COMPLETE if complete else ProvenanceStatus.INCOMPLETE,
            information_path_status=InformationPathStatus.NOT_APPLICABLE,
        )

    if kind == "npc.memory_shared":
        sender_id = payload.get("sender_id") if _stable_id(payload.get("sender_id")) else None
        recipient_id = payload.get("recipient_id") if _stable_id(payload.get("recipient_id")) else None
        source_id = payload.get("source_event_id") if _stable_id(payload.get("source_event_id")) else None
        channel_id = payload.get("channel") if _stable_id(payload.get("channel")) else None
        source_ids = None if source_id is None else (source_id,)
        source = events_by_id.get(source_id) if source_id is not None else None

        raw_path = payload.get("lineage_event_ids")
        if raw_path is None:
            path = None
            path_status = InformationPathStatus.UNKNOWN
        else:
            path = _id_tuple(raw_path, minimum=1, maximum=8)
            path_status = (
                InformationPathStatus.INCOMPLETE if path is None
                else InformationPathStatus.COMPLETE
            )
            if path is not None and (
                any(item not in events_by_id for item in path)
                or sender_id is None
                or recipient_id is None
                or source_id is None
                or not _valid_relay_path(
                    event, payload, path, events_by_id, sender_id, recipient_id, source_id
                )
            ):
                path_status = InformationPathStatus.INCOMPLETE

        complete = (
            sender_id is not None
            and recipient_id is not None
            and channel_id is not None
            and source is not None
            and source_id != acquisition_event_id
            and _registered_person(world, sender_id)
            and _registered_person(world, recipient_id)
            and getattr(event, "participants", ()) == (sender_id, recipient_id)
            and getattr(event, "cause", None) == "in_person_memory_sharing"
            and _source_snapshot_matches(source, payload)
            and path_status == InformationPathStatus.COMPLETE
        )
        return EvidenceAcquisitionMetadata(
            acquisition_event_id=acquisition_event_id,
            acquisition_mode=EvidenceAcquisitionMode.IN_PERSON_RELAY,
            account_author_person_id=sender_id,
            recipient_person_id=recipient_id,
            channel_id=channel_id,
            source_event_ids=source_ids,
            information_path_event_ids=path,
            provenance_status=ProvenanceStatus.COMPLETE if complete else ProvenanceStatus.INCOMPLETE,
            information_path_status=path_status,
        )

    if kind == "npc.memory_inferred":
        author_id = payload.get("observer_id") if _stable_id(payload.get("observer_id")) else None
        raw_sources = payload.get("source_event_ids")
        source_ids = _id_tuple(raw_sources, minimum=2, maximum=8)
        evidence = payload.get("source_evidence")
        complete = (
            author_id is not None
            and source_ids is not None
            and isinstance(evidence, list)
            and len(evidence) == len(source_ids)
            and _registered_person(world, author_id)
            and getattr(event, "participants", ()) == (author_id,)
            and getattr(event, "cause", None) == "explicit_evidence_inference"
            and payload.get("epistemic_status") == "hypothesis"
        )
        if complete:
            for source_id, record in zip(source_ids, evidence):
                source = events_by_id.get(source_id)
                if source is None or not _evidence_snapshot_matches(source, record):
                    complete = False
                    break
        return EvidenceAcquisitionMetadata(
            acquisition_event_id=acquisition_event_id,
            acquisition_mode=EvidenceAcquisitionMode.INFERENCE,
            account_author_person_id=author_id,
            source_event_ids=source_ids,
            provenance_status=ProvenanceStatus.COMPLETE if complete else ProvenanceStatus.INCOMPLETE,
            information_path_status=InformationPathStatus.NOT_APPLICABLE,
        )

    if kind == "npc.memory_contested":
        author_id = payload.get("observer_id") if _stable_id(payload.get("observer_id")) else None
        hypothesis_id = payload.get("hypothesis_event_id")
        counter_ids = _id_tuple(payload.get("counter_event_ids"), minimum=1, maximum=8)
        if not _stable_id(hypothesis_id):
            hypothesis_id = None
        source_ids = (
            (hypothesis_id, *counter_ids)
            if hypothesis_id is not None and counter_ids is not None
            and hypothesis_id not in counter_ids
            else None
        )
        hypothesis_record = payload.get("hypothesis_evidence")
        counter_records = payload.get("counter_evidence")
        complete = (
            author_id is not None
            and source_ids is not None
            and isinstance(counter_records, list)
            and len(counter_records) == len(counter_ids or ())
            and _registered_person(world, author_id)
            and getattr(event, "participants", ()) == (author_id,)
            and getattr(event, "cause", None) == "explicit_counter_evidence"
            and payload.get("epistemic_status") == "contested"
            and payload.get("resolution_status") == "unresolved"
        )
        if complete:
            hypothesis = events_by_id.get(hypothesis_id)
            if hypothesis is None or not _evidence_snapshot_matches(hypothesis, hypothesis_record):
                complete = False
            else:
                for source_id, record in zip(counter_ids or (), counter_records):
                    source = events_by_id.get(source_id)
                    if source is None or not _evidence_snapshot_matches(source, record):
                        complete = False
                        break
        return EvidenceAcquisitionMetadata(
            acquisition_event_id=acquisition_event_id,
            acquisition_mode=EvidenceAcquisitionMode.CONTESTATION,
            account_author_person_id=author_id,
            source_event_ids=source_ids,
            provenance_status=ProvenanceStatus.COMPLETE if complete else ProvenanceStatus.INCOMPLETE,
            information_path_status=InformationPathStatus.NOT_APPLICABLE,
        )

    return EvidenceAcquisitionMetadata(
        acquisition_event_id=acquisition_event_id,
        acquisition_mode=EvidenceAcquisitionMode.UNKNOWN,
        provenance_status=ProvenanceStatus.UNKNOWN,
        information_path_status=InformationPathStatus.UNKNOWN,
    )
