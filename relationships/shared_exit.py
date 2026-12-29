"""Conditional exit guarantees for the four-state flip game. Synthetic only."""
from dataclasses import asdict, dataclass, replace
from functools import lru_cache
from itertools import combinations, product
import json

from .choice import Scope, pair_status
from .shared import align, flips, independent_pairs

FRAMES = independent_pairs(flips())
OPTIONS = tuple(sorted({axis for pair in FRAMES for axis in pair}))
# The two coordinates are the default exit requests. Parity is also admissible.
COORDINATES = ((0, 0, 1, 1), (0, 1, 0, 1))
WORLDS = tuple(product(COORDINATES, repeat=2))


def natural(x):
    return type(x) is int and x >= 0


def pair(x, check):
    return type(x) is tuple and len(x) == 2 and all(check(i) for i in x)


@dataclass(frozen=True)
class Limits:
    copies: int = 1
    horizon: int = 1
    caps: tuple = (3, 3)
    spent: tuple = (0, 0)
    gap: int = 2
    verified: tuple = (True, True)
    willing_to_answer: tuple = (True, True)

    def __post_init__(self):
        if (not all(map(natural, (self.copies, self.horizon, self.gap))) or
                self.copies > 2 or self.horizon > 4 or
                not pair(self.caps, natural) or not pair(self.spent, natural) or
                not pair(self.verified, lambda x: type(x) is bool) or
                not pair(self.willing_to_answer, lambda x: type(x) is bool)):
            raise ValueError("invalid limits or missing fallback/availability status")

    def fits(self, cost):
        return (all(x <= cap for x, cap in zip(cost, self.caps)) and
                abs(cost[0]-cost[1]) <= self.gap)


@dataclass(frozen=True)
class Question:
    owner: int
    x: int
    y: int

    def __post_init__(self):
        if (not all(map(natural, (self.owner, self.x, self.y))) or
                self.owner > 1 or not self.x < self.y < 4):
            raise ValueError("unknown comparison")

    def prompt(self):
        return (f"{'AB'[self.owner]}, if the shared tool disappeared, "
                f"would you need to tell start {self.x} from start {self.y}?")

    def answer(self, world):
        need = world[self.owner]
        return need[self.x] != need[self.y]


@dataclass(frozen=True)
class Plan:
    # A leaf installs an axis pair. A question requires both possible subplans.
    spent: tuple
    frame: tuple | None = None
    copies: tuple = ()
    question: Question | None = None
    branches: tuple = ()

    def score(self):
        if self.frame is not None:
            return max(self.spent), sum(self.spent), 0
        costs = [child.score() for child in self.branches]
        return max(c[0] for c in costs), max(c[1] for c in costs), 1+max(c[2] for c in costs)


def evidence(worlds):
    worlds = tuple(worlds)
    def valid(axis):
        return type(axis) is tuple and all(type(v) is int for v in axis) and axis in OPTIONS
    if not worlds or any(not pair(w, valid) for w in worlds):
        raise ValueError("unresolved, contradictory or out-of-scope exit requirements")
    return tuple(sorted(set(worlds)))


def narrow(worlds, question, answer):
    """A missing answer never removes a possible world."""
    cases = evidence(worlds)
    if answer is None:
        return cases
    if type(answer) is not bool:
        raise ValueError("answer must be yes, no or unknown")
    return evidence(w for w in cases if question.answer(w) == answer)


@lru_cache(maxsize=64)
def _missing(frame, world):
    # For each owner, retain a concrete lost distinction where possible.
    return tuple(align(axis, need).collision for axis, need in zip(frame, world))


def exposure(frame, worlds):
    """Earliest counterexample for each participant before any intervention."""
    if frame not in FRAMES:
        raise ValueError("unsupported factorization")
    cases = evidence(worlds)
    return tuple(next(((w, _missing(frame, w)[i]) for w in cases
                       if _missing(frame, w)[i] is not None), None) for i in (0, 1))


def options(cases, limits):
    """Never buy needless supplements just to level the burden."""
    needs = {frame: tuple(any(_missing(frame, w)[i] is not None for w in cases)
                          for i in (0, 1)) for frame in FRAMES}
    for frame, need in needs.items():
        # Compare across frames before enforcing the gap. Otherwise a change
        # of basis can manufacture a second burden solely to equalize costs.
        if any(other != need and all(x <= y for x, y in zip(other, need))
               for other in needs.values()):
            continue
        if sum(need) > limits.copies or any(c and not v for c, v in zip(need, limits.verified)):
            continue
        cost = tuple(x + 2*copy for x, copy in zip(limits.spent, need))
        if limits.fits(cost):
            yield Plan(cost, frame, need)


def after_question(limits, q):
    if not limits.horizon or not limits.willing_to_answer[q.owner]:
        return None
    cost = tuple(x + int(q.owner == i) for i, x in enumerate(limits.spent))
    if limits.fits(cost):
        return replace(limits, horizon=limits.horizon-1, spent=cost)
    return None


@lru_cache(maxsize=4096)
def _solve(cases, limits):
    if not limits.fits(limits.spent):
        return None
    candidates = list(options(cases, limits))
    if limits.horizon:
        for i in (0, 1):
            seen = set()
            for x, y in combinations(range(4), 2):
                q = Question(i, x, y)
                nxt = after_question(limits, q)
                if nxt is None:
                    break
                groups = tuple(tuple(w for w in cases if q.answer(w) == bit) for bit in (False, True))
                if not all(groups) or groups in seen:
                    continue
                seen.add(groups)
                children = tuple(_solve(g, nxt) for g in groups)
                if all(children):
                    candidates.append(Plan(nxt.spent, question=q, branches=children))
    # Choose locally by worst individual cost, worst total, then depth.
    # No utility comparison can override the hard constraints above.
    return min(candidates, key=Plan.score, default=None)


def solve(worlds, limits):
    return _solve(evidence(worlds), limits)


def review_scope(worlds, limits, trial, round_id):
    from .choice import label
    # Bind the exact evidence, costs and proposed next step to this round.
    cases = evidence(worlds)
    plan = solve(cases, limits)
    step = [label(trial), cases, asdict(limits), asdict(plan) if plan else None]
    return Scope("shared-world-review", json.dumps(step, sort_keys=True), round_id)


def review(worlds, limits, trial, round_id, signals):
    """Only review the current step. No execution or inherited consent."""
    cases = evidence(worlds)
    scope = review_scope(cases, limits, trial, round_id)
    status = pair_status(scope, "A", "B", signals)
    if status != "mutual-interest":
        return status
    plan = solve(cases, limits)
    if plan is None:
        return "sandbox only"
    return "question review" if plan.question else "frame review"


@dataclass(frozen=True)
class Forecast:
    exposed: tuple
    impossible_even_if_known: tuple
    plan: Plan | None
    alternatives: tuple


def forecast(frame, worlds, limits):
    """Before a live step, identify lost distinctions and test interventions.

    Changes below concern available tools and voluntary questions only.
    Keep caps, prior costs, disparity limits and willingness fixed. Treat
    each change as a hypothetical, never as a newly verified fact.
    """
    cases = evidence(worlds)
    hazards = exposure(frame, cases)
    impossible = tuple(w for w in cases if solve((w,), limits) is None)
    plan = solve(cases, limits)
    changes = []
    if plan is None:
        # A frontier of minimal changes. More bits or questions in isolation
        # may fail even when their combination works.
        for copies in range(limits.copies, 3):
            for depth in range(limits.horizon, 5):
                if any(c <= copies and d <= depth for c, d in changes):
                    continue
                if solve(cases, replace(limits, copies=copies, horizon=depth)):
                    changes.append((copies, depth))
    return Forecast(hazards, impossible, plan, tuple(changes))
