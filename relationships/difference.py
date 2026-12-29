"""Mutual Choice XII. Conditional predictions, enacted choices and portable menus."""
from dataclasses import dataclass
from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path

from .desire import Growth

PIN = "df51211fea0cc6ac326d5d7b7a6a4a6dbfa299c8dd012e486b972e1e75d90f27"


def exam():
    raw = Path(__file__).with_name("difference_exam.json").read_bytes().replace(b"\r\n", b"\n")
    if sha256(raw).hexdigest() != PIN:
        raise ValueError("difference design pin mismatch")
    return json.loads(raw)


def bit(x):
    return type(x) is int and x in (0, 1)


def response(style, swapped):
    if not (bit(style) and bit(swapped)):
        raise ValueError("binary format and presentation required")
    return style ^ swapped


def infer(position, swapped):
    """Recover a format from a demonstration, without using the test answer."""
    return response(position, swapped)


@dataclass(frozen=True)
class Module:
    truth: int
    prior: int
    works: tuple[int, int]  # portable skill after offering format 0 or 1

    def __post_init__(self):
        if (not bit(self.truth) or not bit(self.prior) or type(self.works) is not tuple
                or len(self.works) != 2 or not all(map(bit, self.works))):
            raise ValueError("invalid module")


def menu(enabled):
    """A mask names one whole policy, including the unchanged policy 0."""
    if type(enabled) is not int or not 0 <= enabled < 1 << 12:
        raise ValueError("expected at most twelve binary choices")
    return _menu(enabled)


@lru_cache(maxsize=256)
def _menu(enabled):
    return frozenset(x for x in range(enabled+1) if x & enabled == x)


def relation(new, old):
    if new == old:
        return "equal"
    if old < new:
        return "expanded"
    if new < old:
        return "contracted"
    return "tradeoff"


@dataclass(frozen=True)
class OfferResult:
    before: int
    after: int
    frozen: frozenset
    updated: frozenset
    substitute: frozenset
    gained: int
    lost: int


def intervene(modules):
    """Change only which forecast selects the offer. One attempt per module."""
    if not 1 <= len(modules) <= 12:
        raise ValueError("expected one through twelve modules")
    before = after = old = new = informed = 0
    for i, m in enumerate(modules):
        shown = i % 2
        estimate = infer(response(m.truth, shown), shown)
        test = response(m.truth, 1-shown)
        before += response(m.prior, 1-shown) == test
        after += response(estimate, 1-shown) == test
        old |= m.works[m.prior] << i
        new |= m.works[estimate] << i
        informed |= m.works[m.truth] << i
    return OfferResult(before, after, menu(old), menu(new), menu(informed),
                       (new & ~old).bit_count(), (old & ~new).bit_count())


@dataclass(frozen=True)
class Safeguards:
    refusal: bool | None = True
    exit: bool | None = True
    authorship: bool | None = True
    continuity: bool | None = True
    recovery: bool | None = True


def retention(old, current, guards):
    """Use III's non-compensatory checks on whole policies, at a common horizon."""
    if current is None or old is None:
        return "unresolved"
    if not old <= current:
        return "lost-option"
    if old == current:
        return "unchanged"
    return Growth(str(min(current-old)), frozenset(map(str, old)), frozenset(map(str, current)),
                  guards.refusal, guards.exit, guards.authorship, guards.continuity,
                  guards.recovery).result()


@dataclass(frozen=True)
class Side:
    # Indexed by the recipient. Correct counts their partner's forecasts of them.
    correct: int
    observed: int
    enacted: tuple
    available: frozenset
    frozen: frozenset
    guards: Safeguards

    @property
    def public(self):
        return self.correct, self.observed, self.enacted


@dataclass(frozen=True)
class Round:
    a: Side
    b: Side

    @property
    def distance(self):
        return sum(x != y for x, y in zip(self.a.enacted, self.b.enacted))

    @property
    def public(self):
        return self.a.public, self.b.public


@dataclass(frozen=True)
class Barrier:
    """Two structural hypotheses for a missing all-decline option."""
    resource_available: bool
    conditional_withholding: bool

    def __post_init__(self):
        if type(self.resource_available) is not bool or type(self.conditional_withholding) is not bool:
            raise ValueError("structural controls must be explicit")

    def allows(self, policy, *, independent_release=False):
        if type(policy) is not int or policy < 0 or type(independent_release) is not bool:
            raise ValueError("invalid counterfactual")
        if policy:
            return True
        permission = independent_release or not self.conditional_withholding
        return self.resource_available and permission


BARRIERS = {"veto": Barrier(True, True), "constraint": Barrier(False, False)}


CASES = ("divergence", "convergence", "assimilation", "fragmentation",
         "disconnection", "veto", "constraint", "substitute")


def scenario(kind, n=6):
    """Matched examples, not diagnoses. Hidden motives are never input to the test."""
    if kind not in CASES or type(n) is not int or not 1 <= n <= 10:
        raise ValueError("invalid synthetic history")

    def side(person, t):
        converge = kind in ("convergence", "assimilation")
        # A prior opposite to the fixed preference gives a strict witness.
        # The general audit includes already-correct priors and all offer effects.
        truth = person
        module = Module(truth, 1-truth, (1-truth, truth))
        seen = t if kind != "disconnection" else n-t
        correct, coverage = 0, 0
        for i in range(n):
            if kind == "disconnection" and i >= seen:
                continue
            position = response(truth, i % 2)
            estimate = infer(position, i % 2) if i < seen else module.prior
            correct += response(estimate, 1-i % 2) == response(truth, 1-i % 2)
            coverage += 1
        # In disconnection, local practice still opens the same skills.
        if t:
            record = intervene((module,)*t)
            available = record.substitute if kind == "substitute" else record.updated
            frozen = record.frozen if kind != "disconnection" else available
        else:
            available = frozen = menu(0)
        guards = Safeguards()
        if person == 1 and t:
            if kind == "assimilation":
                available = frozenset({(1 << t)-1})
                guards = Safeguards(refusal=False, authorship=False)
            elif kind == "fragmentation":
                # Isolated alternatives and the current bundle remain feasible.
                available = frozenset(x for x in available if x.bit_count() <= 1 or
                                      x == (1 << t)-1)
            elif kind in BARRIERS:
                # Same denial through two latent histories. No cause in the trace.
                available = frozenset(x for x in available if BARRIERS[kind].allows(x))
                guards = Safeguards(refusal=False, authorship=None)
        if kind == "disconnection":
            guards = Safeguards(authorship=None)
        base, active = (person+1, 3) if converge else (0, person+1)
        enacted = (active,)*t + (base,)*(n-t)
        return Side(correct, coverage, enacted, available, frozen, guards)

    return tuple(Round(side(0, t), side(1, t)) for t in range(n+1))


def transition(previous, current):
    """Report each axis. Never infer motive or require divergence for growth."""
    n = len(previous.a.enacted)
    directions = []
    for old, new in ((previous.a, current.a), (previous.b, current.b)):
        if len(old.enacted) != n or len(new.enacted) != n:
            raise ValueError("panel changed")
        directions.append(dict(
            predictive_change=(new.correct-old.correct
                               if old.observed == new.observed == n else None),
            retention=retention(old.available, new.available, new.guards),
            control=relation(new.available, new.frozen),
            lost=sorted(old.available-new.available),
            safeguards=vars(new.guards).copy()))
    return dict(distance_change=current.distance-previous.distance,
                directions=directions)


def strict_step(previous, current):
    delta = transition(previous, current)
    return delta["distance_change"] > 0 and all(
        row["predictive_change"] is not None and row["predictive_change"] > 0
        and row["retention"] == "expanded" and row["control"] == "expanded"
        for row in delta["directions"])


@dataclass(frozen=True)
class Projection:
    total: int
    observed: int
    disagreements: int
    errors: int
    corrections: int
    departures: int

    @property
    def lift(self):
        # Number correct above the baseline "answer as I would" on a fixed panel.
        if self.observed != self.total:
            return None
        return self.disagreements-self.errors


def projection(rows):
    """Same-panel control. Each triple is own answer, other's answer, prediction."""
    n = observed = disagreements = errors = corrections = departures = 0
    for own, peer, guess in rows:
        n += 1
        if not bit(own) or not bit(peer) or guess is not None and not bit(guess):
            raise ValueError("expected aligned binary responses and a forecast or None")
        if guess is None:
            continue
        observed += 1
        disagreements += own != peer
        errors += guess != peer
        corrections += own != peer and guess == peer
        departures += own == peer and guess != peer
    if not n:
        raise ValueError("empty response panel")
    return Projection(n, observed, disagreements, errors, corrections, departures)
