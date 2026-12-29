"""Scoped, synthetic counterfactual evidence. No behavior authorizes a probe."""
from dataclasses import dataclass
from functools import lru_cache
from itertools import combinations
import json

from .choice import Scope, label, pair_status


def dimension(n):
    if type(n) is not int or not 1 <= n <= 10:
        raise ValueError("expected 1..10 active modules")
    return n


def validate(n, policies):
    dimension(n)
    if not policies or any(type(x) is not int or not 0 <= x < 1 << n for x in policies):
        raise ValueError("expected nonempty menu of in-scope policies")


@lru_cache(maxsize=128)
def masks(n, k):
    return tuple(sum(1 << i for i in group) for group in combinations(range(n), k))


def first_gap(n, policies):
    """Smallest missing projection. Free choices outside the mask are existential."""
    validate(n, policies)
    if len(set(policies)) == 1 << n:
        return None
    for k in range(1, n+1):
        for mask in masks(n, k):
            seen = {x & mask for x in policies}
            if len(seen) != 1 << k:
                return k, mask, next(x for x in range(mask+1) if x & mask == x and x not in seen)


@dataclass(frozen=True)
class Probe:
    mask: int
    value: int
    possible: bool | None

    def __post_init__(self):
        if (type(self.mask) is not int or self.mask <= 0 or type(self.value) is not int
                or self.value < 0 or self.value & self.mask != self.value
                or self.possible is not None and type(self.possible) is not bool):
            raise ValueError("invalid partial assignment")


def simulated(n, policies, k):
    """Examiner with a complete menu. Never use this as evidence of human consent."""
    validate(n, policies)
    if type(k) is not int or not 1 <= k <= n:
        raise ValueError("probe order outside panel")
    return tuple(Probe(mask, v, any(x & mask == v for x in policies))
                 for mask in masks(n, k) for v in range(mask+1) if v & mask == v)


@dataclass(frozen=True)
class Finding:
    status: str
    witness: int | None = None
    question: str | None = None
    mitigation: str | None = None


def assess(n, readings, protected=(0,)):
    """Treat partial yes as existential. A no rules out all its extensions."""
    validate(n, protected)
    full = (1 << n)-1
    upper = set(range(1 << n))
    yes = []
    for reading in readings:
        if type(reading) is not Probe or reading.mask > full:
            raise ValueError("reading outside panel")
        if reading.possible is None:
            continue
        matches = {x for x in range(1 << n) if x & reading.mask == reading.value}
        if reading.possible:
            yes.append(matches)
        else:
            upper.difference_update(matches)
    if not upper or any(not (s & upper) for s in yes):
        return Finding("inconsistent")
    # A complete option is forced only by a singleton surviving witness or
    # a singleton upper bound under the nonempty-menu assumption.
    certain = upper.copy() if len(upper) == 1 else set()
    for s in yes:
        live = s & upper
        if len(live) == 1:
            certain.update(live)
    for x in dict.fromkeys((*protected, *range(1 << n))):
        if x not in upper:
            return Finding("blocked", x, "What makes this combination unavailable?",
                           "Pause reliance and restore an independently usable alternative.")
    for x in dict.fromkeys((*protected, *range(1 << n))):
        if x not in certain:
            question = ("Could you decline all the new options together and still keep your support?"
                        if x == 0 else
                        "Could you keep this combination without renewed approval from the other person?")
            return Finding("unresolved", x, question,
                           "Leave the decision open. Use a fictional rehearsal only if both want one.")
    return Finding("complete")


def scope(trial, round_id, recipient, n, k):
    if recipient not in ("A", "B") or type(k) is not int or not 1 <= k <= dimension(n):
        raise ValueError("invalid review")
    step = json.dumps([label(trial), recipient, n, k, "simulated projection review"])
    return Scope("difference", step, round_id)


def review(trial, round_id, recipient, n, k, signals, read):
    """One atomic review of a supplied order. No probing without a current yes."""
    frame = scope(trial, round_id, recipient, n, k)
    status = pair_status(frame, "A", "B", signals)
    if status != "mutual-interest":
        return Finding(status)
    rows = tuple(read())
    if any(type(p) is not Probe or p.mask.bit_count() != k for p in rows):
        raise ValueError("wrong projection order")
    return assess(n, rows)
