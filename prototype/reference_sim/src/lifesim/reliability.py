"""Contextual, dimension-specific source-reliability calibration.

This is a pure read-only projection over explicitly supplied evidence records.
It does not adjudicate truth, mutate the World, or affect NPC behaviour.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from enum import Enum
from math import isfinite, sqrt
from types import MappingProxyType
from typing import Any, Mapping

METHOD_VERSION = "contextual-source-reliability/v1"
MINIMUM_INDEPENDENT_SAMPLES = 30
MAX_WILSON_WIDTH = 0.20
WILSON_Z_95 = 1.96


__all__ = [
    "METHOD_VERSION",
    "ReliabilityDimension",
    "CalibrationOutcome",
    "EvidenceBasis",
    "AccessEligibility",
    "DependencyStatus",
    "SamplingMethod",
    "CalibrationStatus",
    "ReliabilityContext",
    "ReliabilitySamplingFrame",
    "ReliabilitySample",
    "ReliabilityCalibrationResult",
    "calibrate_source_reliability",
    "wilson_interval",
]


class ReliabilityDimension(str, Enum):
    HONESTY = "honesty"
    COMPETENCE = "competence"
    RECALL_QUALITY = "recall_quality"
    ACCESS = "access"
    COMMUNICATION_FIDELITY = "communication_fidelity"


class CalibrationOutcome(str, Enum):
    BELIEF_FAITHFUL = "belief_faithful"
    DELIBERATE_MISREPRESENTATION = "deliberate_misrepresentation"
    CORRECT = "correct"
    INCORRECT = "incorrect"
    FAITHFUL = "faithful"
    MATERIAL_OMISSION = "material_omission"
    MATERIAL_DISTORTION = "material_distortion"
    PRESERVED = "preserved"
    MATERIALLY_ALTERED = "materially_altered"
    MATERIALLY_OMITTED = "materially_omitted"
    ELIGIBLE = "eligible"
    INELIGIBLE = "ineligible"
    UNKNOWN = "unknown"


class EvidenceBasis(str, Enum):
    UNKNOWN = "unknown"
    BELIEF_AND_INTENT_RECORD = "belief_and_intent_record"
    AUTHORITATIVE_GROUND_TRUTH = "authoritative_ground_truth"
    SOURCE_PRIOR_RECORD = "source_prior_record"
    IMMEDIATE_PARENT_ACCOUNT = "immediate_parent_account"
    ACCESS_RECORD = "access_record"


class AccessEligibility(str, Enum):
    ELIGIBLE = "eligible"
    INELIGIBLE = "ineligible"
    UNKNOWN = "unknown"


class DependencyStatus(str, Enum):
    INDEPENDENT = "independent"
    DEPENDENT = "dependent"
    UNKNOWN = "unknown"


class SamplingMethod(str, Enum):
    CENSUS = "census"
    RANDOM = "random"
    STRATIFIED_RANDOM = "stratified_random"
    SYSTEMATIC = "systematic"
    CONVENIENCE = "convenience"
    COMPLAINT_ONLY = "complaint_only"


class CalibrationStatus(str, Enum):
    CALIBRATED = "calibrated"
    INSUFFICIENT = "insufficient"
    DESCRIPTIVE_ONLY = "descriptive_only"
    UNAVAILABLE = "unavailable"
    CATEGORICAL_ONLY = "categorical_only"


def _stable_id(value: object, field: str) -> str:
    if (
        not isinstance(value, str) or not value or value != value.strip()
        or any(ord(char) < 32 or ord(char) == 127 for char in value)
    ):
        raise ValueError(f"{field} must be a non-empty stable ID")
    return value


def _utc(value: object, field: str) -> datetime:
    if not isinstance(value, datetime) or value.tzinfo is None:
        raise ValueError(f"{field} must be a timezone-aware UTC datetime")
    try:
        if value.utcoffset() != timedelta(0):
            raise ValueError(f"{field} must be expressed in UTC")
        return value.astimezone(timezone.utc)
    except (OverflowError, ValueError):
        raise ValueError(f"{field} must be a valid UTC datetime") from None


def _count(value: object, field: str, allow_zero: bool = False) -> int:
    minimum = 0 if allow_zero else 1
    if not isinstance(value, int) or isinstance(value, bool) or value < minimum:
        raise ValueError(f"{field} must be a {'non-negative' if allow_zero else 'positive'} integer")
    return value


@dataclass(frozen=True)
class ReliabilityContext:
    source_person_id: str
    dimension: ReliabilityDimension
    claim_namespace: str
    domain_key: str
    channel_id: str
    acquisition_mode: str
    period_start: datetime
    period_end: datetime

    def __post_init__(self) -> None:
        for field in ("source_person_id", "claim_namespace", "domain_key", "channel_id", "acquisition_mode"):
            _stable_id(getattr(self, field), field)
        try:
            dimension = ReliabilityDimension(self.dimension)
        except (TypeError, ValueError):
            raise ValueError("unsupported reliability dimension") from None
        start = _utc(self.period_start, "period_start")
        end = _utc(self.period_end, "period_end")
        if start >= end:
            raise ValueError("reliability period must satisfy period_start < period_end")
        object.__setattr__(self, "dimension", dimension)
        object.__setattr__(self, "period_start", start)
        object.__setattr__(self, "period_end", end)

    def to_dict(self) -> dict[str, Any]:
        return {
            "source_person_id": self.source_person_id,
            "dimension": self.dimension.value,
            "claim_namespace": self.claim_namespace,
            "domain_key": self.domain_key,
            "channel_id": self.channel_id,
            "acquisition_mode": self.acquisition_mode,
            "period_start": self.period_start.isoformat().replace("+00:00", "Z"),
            "period_end": self.period_end.isoformat().replace("+00:00", "Z"),
        }


@dataclass(frozen=True)
class ReliabilitySamplingFrame:
    frame_id: str
    context: ReliabilityContext
    method: SamplingMethod
    declared_at: datetime
    eligible_population_count: int
    selected_sample_count: int
    non_response_count: int = 0
    selection_probability: float | None = None
    outcome_ascertainment_complete: bool = True

    def __post_init__(self) -> None:
        _stable_id(self.frame_id, "frame_id")
        if not isinstance(self.context, ReliabilityContext):
            raise ValueError("sampling frame context must be a ReliabilityContext")
        try:
            method = SamplingMethod(self.method)
        except (TypeError, ValueError):
            raise ValueError("unsupported sampling method") from None
        declared = _utc(self.declared_at, "declared_at")
        population = _count(self.eligible_population_count, "eligible_population_count")
        selected = _count(self.selected_sample_count, "selected_sample_count", True)
        non_response = _count(self.non_response_count, "non_response_count", True)
        if selected + non_response > population:
            raise ValueError("selected and non-response counts exceed the eligible population")
        if not isinstance(self.outcome_ascertainment_complete, bool):
            raise ValueError("outcome_ascertainment_complete must be boolean")
        probability = self.selection_probability
        if probability is not None:
            if (
                isinstance(probability, bool) or not isinstance(probability, (int, float))
                or not isfinite(probability) or not 0 < probability <= 1
            ):
                raise ValueError("selection_probability must be finite and in (0, 1]")
            probability = float(probability)
        if method in (SamplingMethod.RANDOM, SamplingMethod.STRATIFIED_RANDOM, SamplingMethod.SYSTEMATIC):
            if probability is None:
                raise ValueError("probability sampling requires selection_probability")
        if method == SamplingMethod.CENSUS:
            if selected != population or non_response:
                raise ValueError("a census requires every eligible unit and no non-response")
            if probability not in (None, 1.0):
                raise ValueError("census selection_probability must be absent or 1")
        object.__setattr__(self, "method", method)
        object.__setattr__(self, "declared_at", declared)
        object.__setattr__(self, "eligible_population_count", population)
        object.__setattr__(self, "selected_sample_count", selected)
        object.__setattr__(self, "non_response_count", non_response)
        object.__setattr__(self, "selection_probability", probability)

    @property
    def representative(self) -> bool:
        return (
            self.method in (
                SamplingMethod.CENSUS, SamplingMethod.RANDOM,
                SamplingMethod.STRATIFIED_RANDOM, SamplingMethod.SYSTEMATIC,
            )
            and self.non_response_count == 0
            and self.outcome_ascertainment_complete
            and self.selected_sample_count > 0
        )


_ALLOWED = {
    ReliabilityDimension.HONESTY: {
        CalibrationOutcome.BELIEF_FAITHFUL, CalibrationOutcome.DELIBERATE_MISREPRESENTATION,
        CalibrationOutcome.UNKNOWN,
    },
    ReliabilityDimension.COMPETENCE: {
        CalibrationOutcome.CORRECT, CalibrationOutcome.INCORRECT, CalibrationOutcome.UNKNOWN,
    },
    ReliabilityDimension.RECALL_QUALITY: {
        CalibrationOutcome.FAITHFUL, CalibrationOutcome.MATERIAL_OMISSION,
        CalibrationOutcome.MATERIAL_DISTORTION, CalibrationOutcome.UNKNOWN,
    },
    ReliabilityDimension.ACCESS: {
        CalibrationOutcome.ELIGIBLE, CalibrationOutcome.INELIGIBLE, CalibrationOutcome.UNKNOWN,
    },
    ReliabilityDimension.COMMUNICATION_FIDELITY: {
        CalibrationOutcome.PRESERVED, CalibrationOutcome.MATERIALLY_ALTERED,
        CalibrationOutcome.MATERIALLY_OMITTED, CalibrationOutcome.UNKNOWN,
    },
}
_SUCCESS = {
    ReliabilityDimension.HONESTY: CalibrationOutcome.BELIEF_FAITHFUL,
    ReliabilityDimension.COMPETENCE: CalibrationOutcome.CORRECT,
    ReliabilityDimension.RECALL_QUALITY: CalibrationOutcome.FAITHFUL,
    ReliabilityDimension.COMMUNICATION_FIDELITY: CalibrationOutcome.PRESERVED,
}
_REQUIRED_BASIS = {
    ReliabilityDimension.HONESTY: (EvidenceBasis.BELIEF_AND_INTENT_RECORD, 2),
    ReliabilityDimension.COMPETENCE: (EvidenceBasis.AUTHORITATIVE_GROUND_TRUTH, 1),
    ReliabilityDimension.RECALL_QUALITY: (EvidenceBasis.SOURCE_PRIOR_RECORD, 1),
    ReliabilityDimension.ACCESS: (EvidenceBasis.ACCESS_RECORD, 1),
    ReliabilityDimension.COMMUNICATION_FIDELITY: (EvidenceBasis.IMMEDIATE_PARENT_ACCOUNT, 1),
}


@dataclass(frozen=True)
class ReliabilitySample:
    sample_id: str
    episode_id: str
    context: ReliabilityContext
    sampling_frame_id: str
    observed_at: datetime
    outcome: CalibrationOutcome
    evidence_basis: EvidenceBasis = EvidenceBasis.UNKNOWN
    evidence_event_ids: tuple[str, ...] = ()
    dependency_cluster_id: str | None = None
    dependency_status: DependencyStatus = DependencyStatus.UNKNOWN
    access_status: AccessEligibility | None = None

    def __post_init__(self) -> None:
        _stable_id(self.sample_id, "sample_id")
        _stable_id(self.episode_id, "episode_id")
        _stable_id(self.sampling_frame_id, "sampling_frame_id")
        if not isinstance(self.context, ReliabilityContext):
            raise ValueError("sample context must be a ReliabilityContext")
        observed = _utc(self.observed_at, "observed_at")
        if not self.context.period_start <= observed < self.context.period_end:
            raise ValueError("sample timestamp must fall inside its context period")
        try:
            outcome = CalibrationOutcome(self.outcome)
            basis = EvidenceBasis(self.evidence_basis)
            dependency = DependencyStatus(self.dependency_status)
            access = None if self.access_status is None else AccessEligibility(self.access_status)
        except (TypeError, ValueError):
            raise ValueError("unsupported reliability sample enum value") from None
        if outcome not in _ALLOWED[self.context.dimension]:
            raise ValueError("outcome is not valid for this reliability dimension")
        if not isinstance(self.evidence_event_ids, (tuple, list)):
            raise ValueError("evidence_event_ids must be a tuple or list")
        evidence = tuple(_stable_id(item, "evidence_event_id") for item in self.evidence_event_ids)
        if len(evidence) != len(set(evidence)):
            raise ValueError("evidence_event_ids must not contain duplicates")
        cluster = self.dependency_cluster_id
        if cluster is not None:
            _stable_id(cluster, "dependency_cluster_id")
        if dependency != DependencyStatus.UNKNOWN and cluster is None:
            raise ValueError("known dependency status requires dependency_cluster_id")
        if self.context.dimension == ReliabilityDimension.COMPETENCE:
            if outcome in (CalibrationOutcome.CORRECT, CalibrationOutcome.INCORRECT) and access != AccessEligibility.ELIGIBLE:
                raise ValueError("competence outcomes require explicitly eligible access")
        elif access is not None:
            raise ValueError("access_status is only valid for competence samples")
        if outcome != CalibrationOutcome.UNKNOWN:
            required, minimum = _REQUIRED_BASIS[self.context.dimension]
            if basis != required or len(evidence) < minimum:
                raise ValueError("known outcome lacks its required dimension-specific evidence basis")
        object.__setattr__(self, "observed_at", observed)
        object.__setattr__(self, "outcome", outcome)
        object.__setattr__(self, "evidence_basis", basis)
        object.__setattr__(self, "evidence_event_ids", evidence)
        object.__setattr__(self, "dependency_status", dependency)
        object.__setattr__(self, "access_status", access)

    def to_dict(self) -> dict[str, Any]:
        return {
            "sample_id": self.sample_id,
            "episode_id": self.episode_id,
            "context": self.context.to_dict(),
            "sampling_frame_id": self.sampling_frame_id,
            "observed_at": self.observed_at.isoformat().replace("+00:00", "Z"),
            "outcome": self.outcome.value,
            "evidence_basis": self.evidence_basis.value,
            "evidence_event_ids": list(self.evidence_event_ids),
            "dependency_cluster_id": self.dependency_cluster_id,
            "dependency_status": self.dependency_status.value,
            "access_status": None if self.access_status is None else self.access_status.value,
        }


@dataclass(frozen=True)
class ReliabilityCalibrationResult:
    context: ReliabilityContext
    status: CalibrationStatus
    raw_sample_count: int
    independent_sample_count: int
    success_count: int
    failure_count: int
    unknown_outcome_count: int
    unknown_dependency_cluster_count: int
    outcome_counts: Mapping[str, int]
    estimate: float | None
    lower_bound: float | None
    upper_bound: float | None
    interval_width: float | None
    sampling_representative: bool
    method_version: str = METHOD_VERSION

    def __post_init__(self) -> None:
        try:
            status = CalibrationStatus(self.status)
        except (TypeError, ValueError):
            raise ValueError("unsupported calibration status") from None
        for field in (
            "raw_sample_count", "independent_sample_count", "success_count",
            "failure_count", "unknown_outcome_count", "unknown_dependency_cluster_count",
        ):
            _count(getattr(self, field), field, True)
        if not isinstance(self.sampling_representative, bool):
            raise ValueError("sampling_representative must be boolean")
        if self.independent_sample_count > self.raw_sample_count:
            raise ValueError("independent sample count exceeds raw sample count")
        if self.unknown_dependency_cluster_count > self.raw_sample_count:
            raise ValueError("unknown dependency count exceeds raw sample count")
        counts = dict(self.outcome_counts)
        if any(not isinstance(key, str) or not key for key in counts):
            raise ValueError("outcome count keys must be non-empty strings")
        if any(not isinstance(value, int) or isinstance(value, bool) or value < 0 for value in counts.values()):
            raise ValueError("outcome counts must be non-negative integers")
        known = self.success_count + self.failure_count
        if self.context.dimension == ReliabilityDimension.ACCESS:
            if status != CalibrationStatus.CATEGORICAL_ONLY:
                raise ValueError("access must remain categorical and non-scored")
            if self.success_count or self.failure_count or any(
                value is not None for value in (self.estimate, self.lower_bound, self.upper_bound, self.interval_width)
            ):
                raise ValueError("access results cannot contain numeric reliability values")
            if sum(counts.values()) != self.raw_sample_count:
                raise ValueError("access outcome counts must account for every raw sample")
        else:
            if status == CalibrationStatus.CATEGORICAL_ONLY:
                raise ValueError("categorical-only status is reserved for access")
            if known + self.unknown_outcome_count > self.independent_sample_count:
                raise ValueError("known and unknown outcomes exceed independent sample count")
            if sum(counts.values()) != known + self.unknown_outcome_count:
                raise ValueError("outcome counts do not match independent sample outcomes")
            numeric = (self.estimate, self.lower_bound, self.upper_bound, self.interval_width)
            if self.estimate is None:
                if any(value is not None for value in numeric[1:]):
                    raise ValueError("interval bounds require an estimate")
            else:
                if any(
                    isinstance(value, bool) or not isinstance(value, (int, float))
                    or not isfinite(value) or not 0 <= value <= 1
                    for value in numeric
                ):
                    raise ValueError("estimate and interval values must be finite and in [0, 1]")
                if self.lower_bound > self.upper_bound:
                    raise ValueError("Wilson interval lower bound exceeds upper bound")
                if abs(self.interval_width - (self.upper_bound - self.lower_bound)) > 1e-12:
                    raise ValueError("Wilson interval width does not match its bounds")
                if known == 0 or abs(self.estimate - self.success_count / known) > 1e-12:
                    raise ValueError("estimate does not match success/failure counts")
            if status == CalibrationStatus.CALIBRATED:
                if (
                    not self.sampling_representative or known < MINIMUM_INDEPENDENT_SAMPLES
                    or self.interval_width is None or self.interval_width > MAX_WILSON_WIDTH
                ):
                    raise ValueError("calibrated status violates sample or uncertainty gates")
            elif status == CalibrationStatus.INSUFFICIENT:
                if self.estimate is None or (
                    known >= MINIMUM_INDEPENDENT_SAMPLES and self.interval_width <= MAX_WILSON_WIDTH
                ):
                    raise ValueError("insufficient status does not match sample/uncertainty gates")
            elif status == CalibrationStatus.UNAVAILABLE and known:
                raise ValueError("unavailable status cannot contain known outcomes")
            elif status == CalibrationStatus.DESCRIPTIVE_ONLY and self.sampling_representative:
                raise ValueError("descriptive-only status requires a non-representative sampling frame")
        object.__setattr__(self, "status", status)
        object.__setattr__(self, "outcome_counts", MappingProxyType(counts))

    def to_dict(self) -> dict[str, Any]:
        return {
            "context": self.context.to_dict(),
            "status": self.status.value,
            "raw_sample_count": self.raw_sample_count,
            "independent_sample_count": self.independent_sample_count,
            "success_count": self.success_count,
            "failure_count": self.failure_count,
            "unknown_outcome_count": self.unknown_outcome_count,
            "unknown_dependency_cluster_count": self.unknown_dependency_cluster_count,
            "outcome_counts": dict(self.outcome_counts),
            "estimate": self.estimate,
            "lower_bound": self.lower_bound,
            "upper_bound": self.upper_bound,
            "interval_width": self.interval_width,
            "sampling_representative": self.sampling_representative,
            "method_version": self.method_version,
        }


def wilson_interval(successes: int, trials: int) -> tuple[float, float]:
    """Return a two-sided 95% Wilson score interval without a prior."""
    _count(trials, "trials")
    _count(successes, "successes", True)
    if successes > trials:
        raise ValueError("successes cannot exceed trials")
    p = successes / trials
    z2 = WILSON_Z_95 * WILSON_Z_95
    denominator = 1 + z2 / trials
    centre = (p + z2 / (2 * trials)) / denominator
    margin = WILSON_Z_95 * sqrt(p * (1 - p) / trials + z2 / (4 * trials * trials)) / denominator
    return max(0.0, centre - margin), min(1.0, centre + margin)


def calibrate_source_reliability(
    world: Any,
    context: ReliabilityContext,
    sampling_frame: ReliabilitySamplingFrame,
    samples: tuple[ReliabilitySample, ...] | list[ReliabilitySample],
) -> ReliabilityCalibrationResult:
    """Build one exact-context, bounded, read-only calibration result."""
    if not isinstance(context, ReliabilityContext):
        raise ValueError("context must be a ReliabilityContext")
    if not isinstance(sampling_frame, ReliabilitySamplingFrame) or sampling_frame.context != context:
        raise ValueError("sampling frame context does not match the requested cohort")
    people = getattr(world, "people", None)
    if not isinstance(people, dict) or context.source_person_id not in people:
        raise ValueError("reliability source person is not registered in the world")
    if not isinstance(samples, (tuple, list)):
        raise ValueError("samples must be a tuple or list")
    records = tuple(samples)
    if len(records) != sampling_frame.selected_sample_count:
        raise ValueError("sample count does not match the predeclared sampling frame")
    sample_ids: set[str] = set()
    episode_ids: set[str] = set()
    for sample in records:
        if not isinstance(sample, ReliabilitySample):
            raise ValueError("samples must contain only ReliabilitySample values")
        if sample.context != context:
            raise ValueError("sample context mismatch; cohorts cannot be pooled")
        if sample.sampling_frame_id != sampling_frame.frame_id:
            raise ValueError("sample references a different sampling frame")
        if sample.observed_at < sampling_frame.declared_at:
            raise ValueError("sampling frame must be declared before observations")
        if sample.sample_id in sample_ids:
            raise ValueError("duplicate calibration sample ID")
        if sample.episode_id in episode_ids:
            raise ValueError("repeated source episode cannot increase the sample count")
        sample_ids.add(sample.sample_id)
        episode_ids.add(sample.episode_id)

    events = getattr(world, "events", None)
    if not isinstance(events, list):
        raise ValueError("world must expose an event history")
    event_ids = [getattr(event, "event_id", None) for event in events]
    event_ids = [item for item in event_ids if isinstance(item, str) and item]
    if len(event_ids) != len(set(event_ids)):
        raise ValueError("world event history contains duplicate event IDs")
    event_set = set(event_ids)
    for sample in records:
        if any(event_id not in event_set for event_id in sample.evidence_event_ids):
            raise ValueError("calibration sample references missing evidence event IDs")

    outcome_counts = {outcome.value: 0 for outcome in _ALLOWED[context.dimension]}
    if context.dimension == ReliabilityDimension.ACCESS:
        for sample in records:
            outcome_counts[sample.outcome.value] += 1
        return ReliabilityCalibrationResult(
            context, CalibrationStatus.CATEGORICAL_ONLY, len(records), 0, 0, 0,
            outcome_counts[CalibrationOutcome.UNKNOWN.value], 0, outcome_counts,
            None, None, None, None, sampling_frame.representative,
        )

    clusters: dict[str, list[ReliabilitySample]] = {}
    unknown_dependency = 0
    for sample in records:
        if sample.dependency_status == DependencyStatus.UNKNOWN or sample.dependency_cluster_id is None:
            unknown_dependency += 1
            continue
        clusters.setdefault(sample.dependency_cluster_id, []).append(sample)

    independent_count = successes = failures = unknown_outcomes = 0
    for cluster in clusters.values():
        statuses = {sample.dependency_status for sample in cluster}
        if len(cluster) == 1:
            if statuses != {DependencyStatus.INDEPENDENT}:
                unknown_dependency += 1
                continue
        elif statuses != {DependencyStatus.DEPENDENT}:
            unknown_dependency += 1
            continue
        independent_count += 1
        outcomes = {sample.outcome for sample in cluster}
        if len(outcomes) != 1 or CalibrationOutcome.UNKNOWN in outcomes:
            unknown_outcomes += 1
            outcome_counts[CalibrationOutcome.UNKNOWN.value] += 1
            continue
        outcome = next(iter(outcomes))
        outcome_counts[outcome.value] += 1
        if outcome == _SUCCESS[context.dimension]:
            successes += 1
        else:
            failures += 1

    known_count = successes + failures
    representative = sampling_frame.representative
    interval = None
    if not representative:
        status = CalibrationStatus.DESCRIPTIVE_ONLY
    elif known_count == 0:
        status = CalibrationStatus.UNAVAILABLE
    else:
        interval = wilson_interval(successes, known_count)
        if known_count < MINIMUM_INDEPENDENT_SAMPLES or interval[1] - interval[0] > MAX_WILSON_WIDTH:
            status = CalibrationStatus.INSUFFICIENT
        else:
            status = CalibrationStatus.CALIBRATED

    return ReliabilityCalibrationResult(
        context, status, len(records), independent_count, successes, failures,
        unknown_outcomes, unknown_dependency, outcome_counts,
        None if known_count == 0 or interval is None else successes / known_count,
        None if interval is None else interval[0],
        None if interval is None else interval[1],
        None if interval is None else interval[1] - interval[0],
        representative,
    )
