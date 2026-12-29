"""Mutual Choice XI. Factor a learned predictive model into local axes."""
from dataclasses import dataclass
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path

from .coupling import canonical
from .meaning import World, discover, translate

PIN = "cce92838215b9270e977db49a2821ba937e20143bfe747d16840aaabe7e46890"
Axis = tuple[int, ...]


def exam():
    raw = Path(__file__).with_name("shared_exam.json").read_bytes().replace(b"\r\n", b"\n")
    if sha256(raw).hexdigest() != PIN:
        raise ValueError("shared-world design pin mismatch")
    return json.loads(raw)


def flips():
    return World((1, 0, 0, 0), (1, 0, 3, 2), (2, 3, 0, 1))


def cycle():
    return World((1, 0, 0, 0), (1, 2, 3, 0), (1, 2, 3, 0))


def carried(start, word):
    """The old low bit is the one-bit message. Actions are identical ticks."""
    if type(start) is not int or not 0 <= start < 4:
        raise ValueError("invalid start")
    low, high = start % 2, start // 2
    for a in word:
        if a not in ("A", "B"):
            raise ValueError("unknown tick")
        message = low
        low, high = 1-low, high ^ message
    return int((low, high) == (0, 0))


def learn(n, read):
    """Compile X's complete test columns. Order states by first appearance."""
    model = discover(n, read).build("A")
    classes = canonical(model.classes)
    order = tuple(dict.fromkeys(model.classes))
    def move(i):
        return tuple(order.index(model.successors[k][i]) for k in order)
    return classes, World(tuple(model.outputs[k] for k in order), move(0), move(1))


def axes(n):
    """All binary partitions up to inversion, including the constant."""
    if type(n) is not int or not 1 <= n <= 8:
        raise ValueError("enumerate one through eight states")
    return tuple((0,) + tail for tail in product((0, 1), repeat=n-1))


def conflict(world, axis):
    """Return two locally identical states and an action that breaks equality."""
    if (type(axis) is not tuple or len(axis) != len(world.cue) or
            any(type(x) is not int or x not in (0, 1) for x in axis)):
        raise ValueError("one bit per state")
    for name, move in (("A", world.a), ("B", world.b)):
        for x, y in combinations(range(len(axis)), 2):
            if axis[x] == axis[y] and axis[move[x]] != axis[move[y]]:
                return x, y, name
    return None


def independent_pairs(minimal):
    """The input states must already be distinct future profiles."""
    n = len(minimal.cue)
    if n > 4:
        return ()
    valid = [p for p in axes(n) if conflict(minimal, p) is None]
    return tuple((p, q) for p, q in product(valid, repeat=2) if len(set(zip(p, q))) == n)


@dataclass(frozen=True)
class Register:
    initial: Axis
    updates: tuple[tuple[int, int], tuple[int, int]]

    def advance(self, value, action):
        if action not in ("A", "B"):
            raise ValueError("unknown action")
        return self.updates[action == "B"][value]


@dataclass(frozen=True)
class SharedModel:
    left: Register
    right: Register
    decoder: tuple[int | None, ...]

    def predict(self, start, word):
        if type(start) is not int or not 0 <= start < len(self.left.initial):
            raise ValueError("unknown start")
        a, b = self.left.initial[start], self.right.initial[start]
        for action in word:
            a = self.left.advance(a, action)
            b = self.right.advance(b, action)
        return self.decoder[2*a+b]


def compile_axes(minimal, p, q):
    """Compile from the complete evidence. Neither register reads its peer."""
    def register(axis):
        if conflict(minimal, axis) is not None:
            raise ValueError("axis needs another input to update")
        def row(move):
            result = [0, 0]
            for x, bit in enumerate(axis):
                result[bit] = axis[move[x]]
            return tuple(result)
        return Register(axis, (row(minimal.a), row(minimal.b)))
    left, right = register(p), register(q)
    decoder = [None]*4
    for a, b, cue in zip(p, q, minimal.cue):
        if decoder[2*a+b] is not None:
            raise ValueError("two predictive states share a code")
        decoder[2*a+b] = cue
    return SharedModel(left, right, tuple(decoder))


def align(source, target):
    """BRIDGE translation on the explicitly shared order of starts."""
    return translate(tuple(map(str, source)), tuple(map(str, target)))


def revisions(pairs, owner):
    """Questions distinguishing candidate axes, without picking a preferred one."""
    if type(owner) is not int or owner not in (0, 1) or not pairs:
        raise ValueError("expected a role and candidate frames")
    result = []
    for x, y in combinations(range(len(pairs[0][owner])), 2):
        split = tuple(i for i, pair in enumerate(pairs) if pair[owner][x] != pair[owner][y])
        if 0 < len(split) < len(pairs):
            result.append((x, y, split))
    return tuple(sorted(result, key=lambda r: max(len(r[2]), len(pairs)-len(r[2]))))
