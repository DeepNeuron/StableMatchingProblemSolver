"""Offline comparison of frozen categorical reports against declared expectations."""
from dataclasses import dataclass
from enum import Enum


def _label(value):
    return type(value) is str and bool(value) and value.strip() == value


def _require_label(value):
    if not _label(value):
        raise ValueError("expected a nonempty, trimmed string label")


class Relation(str, Enum):
    INVARIANT = "invariant"
    DIFFERENT = "different"
    EXACT_PAIR = "exact-pair"


class EndpointStatus(str, Enum):
    OBSERVED = "observed"
    MISSING_SNAPSHOT = "missing-snapshot"
    MISSING_CLAIM = "missing-claim"
    ABSTAINED = "abstained"
    CONFLICTING = "conflicting"


class Outcome(str, Enum):
    MATCHES = "matches-expectation"
    VIOLATES = "violates-expectation"
    UNRESOLVED = "unresolved"
    CONFLICTING = "conflicting"


@dataclass(frozen=True)
class Observation:
    identifier: str
    claim: str
    source: str
    value: str | None

    def __post_init__(self):
        for label in (self.identifier, self.claim, self.source):
            _require_label(label)
        if self.value is not None:
            _require_label(self.value)


@dataclass(frozen=True)
class Snapshot:
    identifier: str
    observations: tuple[Observation, ...]

    def __post_init__(self):
        _require_label(self.identifier)
        if type(self.observations) is not tuple or any(
            type(o) is not Observation for o in self.observations
        ):
            raise ValueError("observations must be a tuple of Observation")
        if len({o.identifier for o in self.observations}) != len(self.observations):
            raise ValueError("duplicate observation identifier within snapshot")


@dataclass(frozen=True)
class Expectation:
    identifier: str
    baseline: str
    variant: str
    intervention: str
    claim: str
    relation: Relation
    expected_pair: tuple[str, str] | None = None

    def __post_init__(self):
        for label in (self.identifier, self.baseline, self.variant,
                      self.intervention, self.claim):
            _require_label(label)
        if self.baseline == self.variant:
            raise ValueError("baseline and variant must be distinct snapshots")
        if not isinstance(self.relation, Relation):
            raise ValueError("expected a Relation")
        if self.relation is Relation.EXACT_PAIR:
            if (type(self.expected_pair) is not tuple or len(self.expected_pair) != 2
                    or any(not _label(v) for v in self.expected_pair)):
                raise ValueError("exact-pair requires two trimmed labels")
        elif self.expected_pair is not None:
            raise ValueError("expected_pair only applies to exact-pair")


@dataclass(frozen=True)
class Plan:
    expectations: tuple[Expectation, ...]

    def __post_init__(self):
        if type(self.expectations) is not tuple or any(
            type(e) is not Expectation for e in self.expectations
        ):
            raise ValueError("expectations must be a tuple of Expectation")
        if len({e.identifier for e in self.expectations}) != len(self.expectations):
            raise ValueError("duplicate expectation identifier")
        if len({(e.baseline, e.variant, e.claim) for e in self.expectations}) != len(
            self.expectations
        ):
            raise ValueError("duplicate ordered snapshot pair and claim")
        interventions = {}
        for e in self.expectations:
            pair = (e.baseline, e.variant)
            if pair in interventions and interventions[pair] != e.intervention:
                raise ValueError("one intervention label per ordered snapshot pair")
            interventions[pair] = e.intervention


@dataclass(frozen=True)
class Endpoint:
    snapshot: str
    claim: str
    status: EndpointStatus
    values: tuple[str, ...]
    observations: tuple[Observation, ...]


@dataclass(frozen=True)
class Comparison:
    expectation: Expectation
    baseline: Endpoint
    variant: Endpoint
    outcome: Outcome


@dataclass(frozen=True)
class Audit:
    comparisons: tuple[Comparison, ...]
    unused_snapshots: tuple[str, ...]
    # Raw descriptive counts, not a coherence score or participant standing.
    outcome_counts: tuple[tuple[Outcome, int], ...]


def _summarize_claim(snapshot_id, claim, observations):
    """Summarize a nonempty group, retaining abstentions and repeated labels."""
    values = tuple(sorted({o.value for o in observations if o.value is not None}))
    if not values:
        status = EndpointStatus.ABSTAINED
    elif len(values) > 1:
        status = EndpointStatus.CONFLICTING
    else:
        status = EndpointStatus.OBSERVED
    ordered = tuple(sorted(observations, key=lambda o: o.identifier))
    return Endpoint(snapshot_id, claim, status, values, ordered)


def _compare(expectation, baseline, variant):
    statuses = {baseline.status, variant.status}
    if EndpointStatus.CONFLICTING in statuses:
        return Outcome.CONFLICTING
    if statuses != {EndpointStatus.OBSERVED}:
        return Outcome.UNRESOLVED
    a, b = baseline.values[0], variant.values[0]
    if expectation.relation is Relation.INVARIANT:
        matches = a == b
    elif expectation.relation is Relation.DIFFERENT:
        matches = a != b
    else:
        matches = (a, b) == expectation.expected_pair
    return Outcome.MATCHES if matches else Outcome.VIOLATES


def validate_inputs(plan: Plan, snapshots: tuple[Snapshot, ...]) -> None:
    """Check a plan and its snapshot IDs without evaluating expectations."""
    if type(plan) is not Plan:
        raise ValueError("expected an immutable Plan")
    if type(snapshots) is not tuple or any(type(s) is not Snapshot for s in snapshots):
        raise ValueError("snapshots must be a tuple of Snapshot")
    if len({s.identifier for s in snapshots}) != len(snapshots):
        raise ValueError("duplicate snapshot identifier")


def _index_endpoints(plan, snapshots):
    """Group only the requested claims from supplied snapshots, in either role."""
    # An absent key means a missing snapshot. None means supplied but unused.
    requested = dict.fromkeys(s.identifier for s in snapshots)
    for e in plan.expectations:
        for identifier in (e.baseline, e.variant):
            if identifier not in requested:
                continue
            if requested[identifier] is None:
                requested[identifier] = set()
            requested[identifier].add(e.claim)

    # Keep this index local. A snapshot ID may refer to new data next time.
    endpoints = {}
    unused = []
    for snapshot in snapshots:
        claims = requested.pop(snapshot.identifier)
        if claims is None:
            unused.append(snapshot.identifier)
            continue
        grouped = {}
        for observation in snapshot.observations:
            if observation.claim in claims:
                grouped.setdefault(observation.claim, []).append(observation)
        endpoints[snapshot.identifier] = {
            claim: _summarize_claim(snapshot.identifier, claim, rows)
            for claim, rows in grouped.items()
        }
    return endpoints, tuple(sorted(unused))


def audit(plan: Plan, snapshots: tuple[Snapshot, ...]) -> Audit:
    """Compare only the declared cases; do not adjudicate truth or causality."""
    validate_inputs(plan, snapshots)
    endpoints, unused = _index_endpoints(plan, snapshots)

    def endpoint(identifier, claim):
        if identifier not in endpoints:
            return Endpoint(identifier, claim, EndpointStatus.MISSING_SNAPSHOT, (), ())
        if claim not in endpoints[identifier]:
            return Endpoint(identifier, claim, EndpointStatus.MISSING_CLAIM, (), ())
        return endpoints[identifier][claim]

    comparisons = []
    counts = dict.fromkeys(Outcome, 0)
    for e in sorted(plan.expectations, key=lambda e: e.identifier):
        a, b = endpoint(e.baseline, e.claim), endpoint(e.variant, e.claim)
        outcome = _compare(e, a, b)
        comparisons.append(Comparison(e, a, b, outcome))
        counts[outcome] += 1
    return Audit(tuple(comparisons), unused,
                 tuple((outcome, counts[outcome]) for outcome in Outcome))
