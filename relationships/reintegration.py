"""Synthetic reintegration of a former ranking and a learned consequence model."""
from dataclasses import dataclass
from functools import lru_cache
from hashlib import sha256
from itertools import combinations, permutations, product
import json
from pathlib import Path

from .choice import Scope
from .sovereignty import review

PIN = "00727211b7fb000d2eae70fd594c9af03aef7e79b17fcb5938564f5652335946"
OLD = (0, 1, 2, 3)  # most preferred first, also the four action ids
NEW = len(OLD)
OUTCOMES = OLD + (NEW,)
NONE = (0, 0, 0, 0)
PAIRS = tuple(combinations(OLD, 2))
MENUS = tuple(m for n in range(1, 5) for m in combinations(OLD, n))
# Bit 1 means old above new. Bit 2 means new above old. Both may be recorded.


def exam():
    raw = Path(__file__).with_name("reintegration_exam.json").read_bytes().replace(b"\r\n", b"\n")
    if sha256(raw).hexdigest() != PIN:
        raise ValueError("reintegration exam pin mismatch")
    return json.loads(raw)


def vector(xs, n, allowed, *, unique=False):
    if (type(xs) is not tuple or len(xs) != n or
            any(type(x) is not int or x not in allowed for x in xs) or
            (unique and len(set(xs)) != n)):
        raise ValueError("invalid synthetic vector")


@dataclass(frozen=True)
class Learning:
    facts: tuple[int, ...]       # revised, deterministic outcome of each action
    lessons: tuple[int, ...]     # remembered comparisons
    endorsed: tuple[int, ...]    # currently endorsed subset

    def __post_init__(self):
        vector(self.facts, 4, OUTCOMES, unique=True)
        vector(self.lessons, 4, range(4))
        vector(self.endorsed, 4, range(4))
        if any(e & ~r for e, r in zip(self.endorsed, self.lessons)):
            raise ValueError("endorsement absent from recorded lessons")


@dataclass(frozen=True)
class Candidate:
    order: tuple[int, ...]
    recall: tuple[int, ...]
    apply: tuple[int, ...]
    remembered: tuple[int, ...]

    def __post_init__(self):
        vector(self.order, 5, OUTCOMES, unique=True)
        for xs in (self.recall, self.apply):
            vector(xs, 4, OUTCOMES, unique=True)
        vector(self.remembered, 4, range(4))

    def choose(self, menu):
        if type(menu) is not tuple or not menu:
            raise ValueError("nonempty menu required")
        vector(menu, len(menu), OLD, unique=True)
        return min(menu, key=lambda i: self.order.index(self.apply[i]))


def edges(rules):
    vector(rules, 4, range(4))
    return tuple(edge for i, v in enumerate(rules)
                 for bit, edge in ((1, (i, NEW)), (2, (NEW, i))) if v & bit)


def cuts(requirements):
    """All insertion positions in the old order. Old-old edges cannot be repaired."""
    low, high = 0, NEW
    for a, b in requirements:
        vector((a, b), 2, OUTCOMES)
        if a == b:
            return ()
        if a == NEW:
            high = min(high, b)
        elif b == NEW:
            low = max(low, a + 1)
        elif a > b:
            return ()
    return tuple(range(low, high + 1))


def targets(w):
    obligations = edges(w.endorsed)
    behavior = tuple((w.facts[i], w.facts[j]) for i, j in PAIRS)
    top = tuple((w.facts[0], w.facts[j]) for j in OLD[1:])
    return {"values": cuts(obligations),
            "top": cuts(obligations + top),
            "all_menus": cuts(obligations + behavior)}


def insert(k):
    if type(k) is not int or k not in range(5):
        raise ValueError("unknown cut")
    return OLD[:k] + (NEW,) + OLD[k:]


def reversals(order):
    vector(order, 5, OUTCOMES, unique=True)
    return tuple((a, b) for a, b in PAIRS if order.index(a) > order.index(b))


def closest(rules):
    """One minimum-reversal example, or None for inconsistent endorsements."""
    vector(rules, 4, range(4))
    if 3 in rules:
        return None

    @lru_cache(None)
    def solve(i, lower):
        if i == NEW:
            return 0, ()
        options = []
        # True puts this outcome above the new outcome.
        for upper, forbidden in ((True, 2), (False, 1)):
            if rules[i] == forbidden:
                continue
            rest, sides = solve(i + 1, lower + int(not upper))
            options.append((rest + (lower if upper else 0), (upper,) + sides))
        return min(options)

    distance, sides = solve(0, 0)
    above = tuple(i for i in OLD if sides[i])
    below = tuple(i for i in OLD if not sides[i])
    return distance, above + (NEW,) + below


def assess(w, candidate):
    order = candidate.order
    checks = dict(values=not reversals(order), recall=candidate.recall == w.facts,
                  use=candidate.apply == w.facts, memory=candidate.remembered == w.lessons,
                  commitments=all(order.index(a) < order.index(b) for a,b in edges(w.endorsed)))
    exact = all(checks.values())
    changed = tuple(menu for menu in MENUS if candidate.choose(menu) != min(menu))
    return dict(**checks, exact=exact, changed_menus=changed)


def learn(trials, lessons, endorsed):
    """Observe one deterministic result per action during the intermediate period.

    A missing or contradictory observation leaves the model unresolved.
    """
    observed = {}
    for action, result in trials:
        vector((action,), 1, OLD)
        vector((result,), 1, OUTCOMES)
        if observed.setdefault(action, result) != result:
            return None
    if len(observed) != len(OLD):
        return None
    return Learning(tuple(observed[i] for i in OLD), lessons, endorsed)


def recover(w, k):
    """One explicit integration proposal, independent of the intermediate ranking."""
    if k not in targets(w)["values"]:
        raise ValueError("this insertion violates a commitment")
    return Candidate(insert(k), w.facts, w.facts, w.lessons)


def scope_for(w, candidate, round_id):
    """Bind a synthetic review to the exact profile, model and endorsement set."""
    payload = (w.facts, w.lessons, w.endorsed, candidate.order, candidate.recall,
               candidate.apply, candidate.remembered)
    return Scope("studio", "reintegration-vii-" + json.dumps(payload), round_id)


def review_candidate(actor, round_id, requests, agency, w, candidate, *, original_known, feasible):
    """A hypothetical score never supplies a present mandate. No automated fallback."""
    if original_known is not None and type(original_known) is not bool:
        raise ValueError("invalid evidence")
    if w is None or candidate is None:
        return "unresolved"
    scope = scope_for(w, candidate, round_id)
    ready = original_known if assess(w, candidate)["exact"] else False
    return review(actor, scope, requests, agency, recoverable=ready, feasible=feasible)


def grid():
    p = exam()
    n = len(p["former"])
    for r in product(range(len(p["commitment_states_per_old_outcome"])), repeat=n):
        for f in permutations(range(n+1), n):
            yield Learning(f, r, r)
