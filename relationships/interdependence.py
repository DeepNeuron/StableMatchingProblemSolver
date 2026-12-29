"""Mutual Choice V. Synthetic counterfactuals, never a decision to renew."""
from dataclasses import dataclass
from fractions import Fraction
from hashlib import sha256
from itertools import product
import json
from pathlib import Path

PINS = {
    "interdependence": "f2a2915f2a5159851018f4115a04ca11a16ee47355efbf54a0b9ca6eec68daf9",
    "recovery": "ec69cf5e8a953d94d22fd710d9e8dc62440e331636acae28475fd31677a951b7",
}


def exam(name="interdependence"):
    raw = Path(__file__).with_name(name + "_exam.json").read_bytes().replace(b"\r\n", b"\n")
    if sha256(raw).hexdigest() != PINS[name]:
        raise ValueError("exam pin mismatch")
    return json.loads(raw)


def natural(*values):
    if any(type(v) is not int or v < 0 for v in values):
        raise ValueError("expected nonnegative integers")


@dataclass(frozen=True)
class Side:
    initial: int
    drag: int

    def __post_init__(self):
        natural(self.initial, self.drag)

    def minimum(self):
        """Portable effort needed at joint = 1. A zero barrier cannot fall."""
        return self.drag // self.initial + 1 if self.initial else None


@dataclass(frozen=True)
class Split:
    joint: int
    a: int
    b: int

    def __post_init__(self):
        natural(self.joint, self.a, self.b)

    @property
    def cost(self):
        return self.joint + self.a + self.b


def minimum_budget(a, b):
    if not a.initial or not b.initial:
        return None
    return 1 + a.minimum() + b.minimum()


def splits(budget):
    natural(budget)
    return (Split(j, x, y) for j in range(budget + 1)
            for x in range(budget + 1 - j) for y in range(budget + 1 - j - x))


def sustained(a, b, split):
    """Exact for a fixed split repeated indefinitely, from the given start."""
    return (split.joint > 0 and a.drag * split.joint < a.initial * split.a
            and b.drag * split.joint < b.initial * split.b)


@dataclass(frozen=True)
class Position:
    outside: int
    premium: int | Fraction
    barrier: Fraction

    @property
    def stay(self):
        return self.outside + self.premium

    @property
    def leave(self):
        return self.outside - self.barrier

    @property
    def loss(self):
        return self.stay - self.leave

    def advance(self, joint, portable, drag):
        natural(joint, portable, drag)
        return Position(self.outside + portable, self.premium + joint,
                        (self.barrier + joint * drag) / (1 + portable))


def replay(a, b, budget, policy):
    """Allow policy changes. Charge each joint unit once, portability separately."""
    natural(budget)
    plan = exam()
    x, y = (Position(plan["initial_outside"], plan["initial_premium"], Fraction(s.initial))
            for s in (a, b))
    rows = [(x, y)]
    for split in policy:
        if type(split) is not Split or split.cost > budget:
            raise ValueError("expected a split within the shared budget")
        x = x.advance(split.joint, split.a, a.drag)
        y = y.advance(split.joint, split.b, b.drag)
        rows.append((x, y))
    return rows


def bounded(t):
    """A second path with diminishing returns, outside held fixed."""
    natural(t)
    x = Fraction(1, 2**t)
    return Position(10, 3 - x, 2 * x)


def grid():
    p = exam()
    sides = [Side(i, d) for i, d in product(p["initial_barriers_each"],
                                            p["new_friction_per_joint_unit_each"])]
    return product(p["budget"], sides, sides)
