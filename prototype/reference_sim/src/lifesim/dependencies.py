"""Bounded claim-relative evidence-dependency assessment.

The classifier is a deterministic, read-only projection. It deliberately keeps
causal roots, direct observers and information paths separate. It does not
adjudicate truth, infer incident/instrument identity, or compute an overall score.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any

from .claims import WorkplaceAttendanceAssertion
from .provenance import (
    EvidenceAcquisitionMode,
    InformationPathStatus,
    ProvenanceStatus,
    _build_event_index,
    _read_evidence_acquisition_metadata,
)


class EvidenceDependencyRelation(str, Enum):
    DEPENDENT = "dependent"
    INDEPENDENT = "independent"
    UNKNOWN = "unknown"


@dataclass(frozen=True)
class EvidenceDependencyAssessment:
    """Dimensioned relation; no aggregate independence score is exposed."""

    claim_id: str
    left_assertion_id: str
    right_assertion_id: str
    causal_root: EvidenceDependencyRelation
    observer: EvidenceDependencyRelation
    information_path: EvidenceDependencyRelation
    incident: EvidenceDependencyRelation = EvidenceDependencyRelation.UNKNOWN
    instrument_or_channel: EvidenceDependencyRelation = EvidenceDependencyRelation.UNKNOWN
    left_provenance_status: ProvenanceStatus = ProvenanceStatus.UNKNOWN
    right_provenance_status: ProvenanceStatus = ProvenanceStatus.UNKNOWN

    def to_dict(self) -> dict[str, Any]:
        return {
            "claim_id": self.claim_id,
            "left_assertion_id": self.left_assertion_id,
            "right_assertion_id": self.right_assertion_id,
            "dimensions": {
                "causal_root": self.causal_root.value,
                "observer": self.observer.value,
                "information_path": self.information_path.value,
                "incident": self.incident.value,
                "instrument_or_channel": self.instrument_or_channel.value,
            },
            "left_provenance_status": self.left_provenance_status.value,
            "right_provenance_status": self.right_provenance_status.value,
        }


@dataclass(frozen=True)
class _AssertionProvenanceSummary:
    causal_roots: frozenset[str]
    information_nodes: frozenset[str]
    observers: frozenset[str]
    relay_authors: frozenset[str]
    source_account_id: str | None
    causal_complete: bool
    observer_complete: bool
    information_complete: bool
    status: ProvenanceStatus


_MAX_GRAPH_DEPTH = 32
_MAX_GRAPH_EVENTS = 256
_MAX_ASSERTION_LINKS = 64
_RECOGNISED_ACQUISITION_KINDS = frozenset({
    "npc.memory_observed",
    "npc.memory_shared",
    "npc.memory_inferred",
    "npc.memory_contested",
})


def _summarise_assertion(
    world: Any,
    assertion: WorkplaceAttendanceAssertion,
    events_by_id: dict[str, Any],
) -> _AssertionProvenanceSummary:
    roots: set[str] = set()
    information_nodes: set[str] = set()
    observers: set[str] = set()
    relay_authors: set[str] = set()
    visited: set[str] = set()
    active: set[str] = set()

    causal_complete = True
    observer_complete = True
    information_complete = True
    saw_acquisition = False
    saw_unknown_top_level = False
    saw_incomplete = False
    event_budget = 0

    def visit(
        event_id: str,
        *,
        depth: int,
        top_level: bool = False,
        direct_observation_source: bool = False,
    ) -> None:
        nonlocal causal_complete, observer_complete, information_complete
        nonlocal saw_acquisition, saw_unknown_top_level, saw_incomplete, event_budget

        if depth > _MAX_GRAPH_DEPTH:
            causal_complete = observer_complete = information_complete = False
            saw_incomplete = True
            return
        if event_id in active:
            causal_complete = observer_complete = information_complete = False
            saw_incomplete = True
            return
        if event_id in visited:
            return
        if event_budget >= _MAX_GRAPH_EVENTS:
            causal_complete = observer_complete = information_complete = False
            saw_incomplete = True
            return

        event = events_by_id.get(event_id)
        if event is None:
            causal_complete = observer_complete = information_complete = False
            saw_incomplete = True
            visited.add(event_id)
            return

        event_budget += 1
        kind = getattr(event, "kind", None)
        if kind not in _RECOGNISED_ACQUISITION_KINDS:
            # A raw event is a known leaf in the causal-root graph. At top level
            # or under a relay/inference, however, it carries no observer record.
            roots.add(event_id)
            if top_level:
                observer_complete = False
                information_complete = False
                saw_unknown_top_level = True
            elif not direct_observation_source:
                observer_complete = False
            if not direct_observation_source and not top_level:
                information_nodes.add(event_id)
            visited.add(event_id)
            return

        saw_acquisition = True
        active.add(event_id)
        information_nodes.add(event_id)
        try:
            metadata = _read_evidence_acquisition_metadata(
                world, event_id, events_by_id
            )
        except ValueError:
            causal_complete = observer_complete = information_complete = False
            saw_incomplete = True
            active.remove(event_id)
            visited.add(event_id)
            return

        if metadata.provenance_status != ProvenanceStatus.COMPLETE:
            causal_complete = observer_complete = information_complete = False
            saw_incomplete = True

        if metadata.observer_person_id is not None:
            # Observing a message/relay is direct observation of the communication
            # event, not of the underlying occurrence described by that message.
            # Only a recorded observation whose source is a non-acquisition event
            # contributes an observer identity for this claim comparison.
            observed_source_ids = metadata.source_event_ids
            observed_source = (
                events_by_id.get(observed_source_ids[0])
                if observed_source_ids is not None and len(observed_source_ids) == 1
                else None
            )
            if (
                observed_source is not None
                and getattr(observed_source, "kind", None)
                not in _RECOGNISED_ACQUISITION_KINDS
            ):
                observers.add(metadata.observer_person_id)

        if (
            metadata.acquisition_mode == EvidenceAcquisitionMode.IN_PERSON_RELAY
            and metadata.account_author_person_id is not None
        ):
            relay_authors.add(metadata.account_author_person_id)

        source_ids = metadata.source_event_ids
        if source_ids is None:
            causal_complete = observer_complete = information_complete = False
            saw_incomplete = True
        else:
            for source_id in source_ids:
                if metadata.acquisition_mode != EvidenceAcquisitionMode.RECORDED_COLOCATED_OBSERVATION:
                    information_nodes.add(source_id)
                visit(
                    source_id,
                    depth=depth + 1,
                    direct_observation_source=(
                        metadata.acquisition_mode
                        == EvidenceAcquisitionMode.RECORDED_COLOCATED_OBSERVATION
                    ),
                )

        if (
            metadata.acquisition_mode == EvidenceAcquisitionMode.IN_PERSON_RELAY
            and metadata.information_path_status != InformationPathStatus.COMPLETE
        ):
            information_complete = False
            saw_incomplete = True

        active.remove(event_id)
        visited.add(event_id)

    if len(assertion.evidence_links) > _MAX_ASSERTION_LINKS:
        return _AssertionProvenanceSummary(
            frozenset(), frozenset(), frozenset(), frozenset(),
            assertion.source_account_id, False, False, False,
            ProvenanceStatus.INCOMPLETE,
        )

    for link in assertion.evidence_links:
        visit(link.event_id, depth=0, top_level=True)

    # Independence in an observer dimension requires at least one explicit
    # direct observer on both sides. A relay/inference author is not a witness.
    observer_complete = observer_complete and bool(observers)
    information_complete = information_complete and saw_acquisition and bool(information_nodes)
    causal_complete = causal_complete and bool(roots)

    if saw_incomplete:
        status = ProvenanceStatus.INCOMPLETE
    elif saw_unknown_top_level or not saw_acquisition:
        status = ProvenanceStatus.UNKNOWN
    else:
        status = ProvenanceStatus.COMPLETE

    return _AssertionProvenanceSummary(
        causal_roots=frozenset(roots),
        information_nodes=frozenset(information_nodes),
        observers=frozenset(observers),
        relay_authors=frozenset(relay_authors),
        source_account_id=assertion.source_account_id,
        causal_complete=causal_complete,
        observer_complete=observer_complete,
        information_complete=information_complete,
        status=status,
    )


def _compare_dimension(
    left: frozenset[str],
    right: frozenset[str],
    left_complete: bool,
    right_complete: bool,
) -> EvidenceDependencyRelation:
    if left.intersection(right):
        return EvidenceDependencyRelation.DEPENDENT
    if left and right and left_complete and right_complete:
        return EvidenceDependencyRelation.INDEPENDENT
    return EvidenceDependencyRelation.UNKNOWN


def _compare_information_path(
    left: _AssertionProvenanceSummary,
    right: _AssertionProvenanceSummary,
) -> EvidenceDependencyRelation:
    if left.information_nodes.intersection(right.information_nodes):
        return EvidenceDependencyRelation.DEPENDENT
    if (
        left.source_account_id is not None
        and left.source_account_id == right.source_account_id
    ):
        return EvidenceDependencyRelation.DEPENDENT
    if left.relay_authors.intersection(right.relay_authors):
        return EvidenceDependencyRelation.DEPENDENT
    if (
        left.information_nodes
        and right.information_nodes
        and left.information_complete
        and right.information_complete
    ):
        return EvidenceDependencyRelation.INDEPENDENT
    return EvidenceDependencyRelation.UNKNOWN


def classify_claim_evidence_dependency(
    world: Any,
    left_assertion: WorkplaceAttendanceAssertion,
    right_assertion: WorkplaceAttendanceAssertion,
) -> EvidenceDependencyAssessment:
    """Compare two assertions of one claim, preserving unknown per dimension.

    A shared explicit identity proves dependency for that dimension. Distinct
    identities prove independence only when both dimension-specific projections
    are complete. Incident and instrument/channel remain unknown in v1.
    """
    if not isinstance(left_assertion, WorkplaceAttendanceAssertion):
        raise ValueError("left_assertion must be a WorkplaceAttendanceAssertion")
    if not isinstance(right_assertion, WorkplaceAttendanceAssertion):
        raise ValueError("right_assertion must be a WorkplaceAttendanceAssertion")
    if left_assertion.claim_id != right_assertion.claim_id:
        raise ValueError("claim-relative dependency requires assertions of the same claim")

    events_by_id = _build_event_index(world)
    left = _summarise_assertion(world, left_assertion, events_by_id)
    right = _summarise_assertion(world, right_assertion, events_by_id)
    return EvidenceDependencyAssessment(
        claim_id=left_assertion.claim_id,
        left_assertion_id=left_assertion.assertion_id,
        right_assertion_id=right_assertion.assertion_id,
        causal_root=_compare_dimension(
            left.causal_roots, right.causal_roots,
            left.causal_complete, right.causal_complete,
        ),
        observer=_compare_dimension(
            left.observers, right.observers,
            left.observer_complete, right.observer_complete,
        ),
        information_path=_compare_information_path(left, right),
        incident=EvidenceDependencyRelation.UNKNOWN,
        instrument_or_channel=EvidenceDependencyRelation.UNKNOWN,
        left_provenance_status=left.status,
        right_provenance_status=right.status,
    )
