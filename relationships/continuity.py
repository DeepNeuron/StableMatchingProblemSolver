"""Synthetic §17 planning exercise. No execution permissions or automatic duties."""
from dataclasses import dataclass
from enum import Enum


class Substitute(Enum):
    VERIFIED = "verified"
    ABSENT = "ruled-out-within-horizon"
    UNKNOWN = "unverified"


@dataclass(frozen=True)
class Snapshot:
    # One provider, beneficiary, function and review horizon per input.
    tick: int
    capacity: int | None  # current gross budget before outstanding debits
    protected: int
    reserve: int
    minimum: int  # minimum sufficient units for the bounded intervention
    history: tuple[int, ...]  # material interventions in chronological order
    outstanding: int  # count of latest interventions still charged to this budget
    imminent_catastrophe: bool | None
    feasible: bool | None
    substitute: Substitute
    risk_cleared: bool | None  # includes provider and third parties
    offered: bool  # current discretionary willingness
    commitment: bool | None  # independently established, never inferred from history
    causal_review: bool | None  # unresolved contribution or obstruction evidence

    def __post_init__(self):
        if type(self.history) is not tuple or type(self.substitute) is not Substitute:
            raise ValueError("expected immutable history and explicit substitute status")
        for x in (self.tick, self.protected, self.reserve, self.minimum, self.outstanding,
                  *self.history, *((self.capacity,) if self.capacity is not None else ())):
            if type(x) is not int or x < 0:
                raise ValueError("expected nonnegative integer units")
        if self.minimum == 0 or 0 in self.history or self.outstanding > len(self.history):
            raise ValueError("invalid burden or minimum")
        for flag in (self.imminent_catastrophe, self.feasible, self.risk_cleared,
                     self.commitment, self.causal_review):
            if flag is not None and type(flag) is not bool:
                raise ValueError("invalid evidence")
        if type(self.offered) is not bool:
            raise ValueError("offer must be explicit")


@dataclass(frozen=True)
class Assessment:
    tick: int
    interventions: int
    cumulative_burden: int
    charged: int
    available: int | None
    last_provider: str
    route: str
    candidate_units: int
    commitment_review: bool
    independence_review: bool
    issues: tuple[str, ...]


def assess_support(s: Snapshot) -> Assessment:
    """Describe a candidate for review. Never infer contract validity or consent."""
    charged = sum(s.history[len(s.history)-s.outstanding:])
    available = None if s.capacity is None else max(0, s.capacity-s.protected-s.reserve-charged)
    # Feasibility before discretionary reserve policy and competing-risk review.
    physical = None if s.capacity is None else s.capacity >= s.minimum + charged
    conditions = (s.imminent_catastrophe, s.feasible, physical,
                  {Substitute.VERIFIED: False, Substitute.ABSENT: True,
                   Substitute.UNKNOWN: None}[s.substitute])
    last = "no" if False in conditions else "unknown" if None in conditions else "yes"
    issues = []
    if s.risk_cleared is not True:
        issues.append("competing-risk")
    if s.causal_review is not False:
        issues.append("dependency-provenance")
    if s.commitment is None:
        issues.append("disputed-duty")
    if available is None or available < s.minimum:
        issues.append("capacity-or-reserve")
    if last == "unknown":
        issues.append("unresolved-provider-status")

    if s.imminent_catastrophe is False:
        route = "defer-emergency-claim"
    elif s.substitute is Substitute.VERIFIED:
        route = "review-handoff"
    elif issues or last != "yes":
        route = "independent-review"
    elif s.offered:
        route = "review-bounded-offer"
    else:
        route = "review-unmet-need"

    return Assessment(
        s.tick, len(s.history), sum(s.history), charged, available, last, route,
        s.minimum if route == "review-bounded-offer" else 0,
        s.commitment is not False,
        len(s.history) >= 2 or last != "no" or s.causal_review is not False,
        tuple(issues),
    )


def review_exit(context, provider, beneficiary, rounds, snapshot):
    """Pair one support snapshot with a dialogue replay without feeding it back."""
    from .dialogue import review
    return {"personal": review(context, provider, beneficiary, rounds),
            "continuity": assess_support(snapshot)}
