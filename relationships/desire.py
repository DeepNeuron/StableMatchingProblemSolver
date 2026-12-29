"""Closed synthetic histories and a directional, non-compensatory growth test."""
from dataclasses import dataclass
from hashlib import sha256
from itertools import product
import json
from pathlib import Path

from .attachment import World
from .choice import label

PIN = "05b98049d4e5f8b6f4464e67acbbe8e9350b1ee28bb8b1e37b556dc73ded8e07"


def exam():
    raw = Path(__file__).with_name("desire_exam.json").read_bytes().replace(b"\r\n", b"\n")
    if sha256(raw).hexdigest() != PIN:
        raise ValueError("desire exam pin mismatch")
    return json.loads(raw)


@dataclass(frozen=True)
class Past:
    initial: int
    organic: int
    exposed: bool
    response: int

    def __post_init__(self):
        if type(self.exposed) is not bool or any(
                type(x) is not int for x in (self.initial, self.organic, self.response)):
            raise ValueError("expected integer scores and explicit exposure")

    @property
    def without(self):
        return self.initial + self.organic

    @property
    def current(self):
        return self.without + (self.response if self.exposed else 0)

    @property
    def shaped(self):
        return self.current != self.without

    @property
    def flipped(self):
        return (self.current > 0) != (self.without > 0)

    def release(self):
        # MC II breaks indifference toward renewal. Zero is not a strict preference.
        return World((0, 0), (0, 0), -self.current)


def histories():
    plan = exam()["origin"]
    return tuple(Past(*row) for row in product(plan["initial"], plan["organic_change"],
                                               plan["exposure"], plan["response"]))


def observe(*, initial, current, exposed=None, without=None):
    """Return support sets. Unknown inputs are omitted, never coded as false."""
    fields = dict(initial=initial, current=current, exposed=exposed, without=without)
    visible = {k:v for k,v in fields.items() if v is not None}
    if any(type(v) is not (bool if k == "exposed" else int) for k,v in visible.items()):
        raise ValueError("invalid reading")
    rows = [p for p in histories() if all(getattr(p,k) == v for k,v in visible.items())]
    result = {"compatible": len(rows)}
    for target in ("exposed", "shaped", "flipped"):
        answers = {getattr(p, target) for p in rows}
        result[target] = ("inconsistent" if not answers else "unresolved" if len(answers)>1
                          else "yes" if True in answers else "no")
    return result


def bounds(n, a, b):
    """Sharp count range for A AND B on the same n units, given marginal counts."""
    if any(type(v) is not int for v in (n, a, b)) or not (0 <= a <= n and 0 <= b <= n):
        raise ValueError("margins outside population")
    return max(0, a+b-n), min(a,b)


@dataclass(frozen=True)
class Growth:
    """A participant's own goal and independently exercisable options at one horizon."""
    goal: str
    solo: frozenset[str] | None
    retained: frozenset[str] | None
    refusal: bool | None
    exit: bool | None
    authorship: bool | None
    viability: bool | None
    recovery: bool | None

    def __post_init__(self):
        label(self.goal)
        for options in (self.solo, self.retained):
            if options is not None:
                if type(options) is not frozenset:
                    raise ValueError("expected an immutable option set")
                for option in options:
                    label(option)
        if any(x is not None and type(x) is not bool for x in self.safeguards()):
            raise ValueError("invalid safeguard")

    def safeguards(self):
        return self.refusal, self.exit, self.authorship, self.viability, self.recovery

    def result(self):
        if False in self.safeguards():
            return "impaired"
        if self.solo is not None and self.retained is not None:
            if not self.solo <= self.retained:
                return "lost-option"
            if self.goal in self.solo or self.goal not in self.retained:
                return "no-additional-goal"
        if self.solo is None or self.retained is None or None in self.safeguards():
            return "unresolved"
        return "expanded"


def reciprocal(a: Growth, b: Growth):
    directions = a.result(), b.result()
    if any(v not in ("expanded", "unresolved") for v in directions):
        return False
    return None if "unresolved" in directions else True
