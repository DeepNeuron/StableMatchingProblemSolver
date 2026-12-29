"""Mutual Choice X. Discover distinctions using terminal observations only."""
from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path

from .choice import Scope, label, pair_status
from .coupling import canonical
from .interchange import bridge

PIN = "55936c37d628797676c7e6f482dbbd675ce286a3da820a6bff0e5ef599ac2714"


def exam():
    raw = Path(__file__).with_name("meaning_exam.json").read_bytes().replace(b"\r\n", b"\n")
    if sha256(raw).hexdigest() != PIN:
        raise ValueError("meaning design pin mismatch")
    return json.loads(raw)


@dataclass(frozen=True)
class World:
    """The examiner owns the maps. Learners receive a reset-and-read callback."""
    cue: tuple[int, ...]
    a: tuple[int, ...]
    b: tuple[int, ...]

    def __post_init__(self):
        if (type(self.cue) is not tuple or not self.cue or
                any(type(c) is not int or c not in (0, 1) for c in self.cue)):
            raise ValueError("expected a nonempty binary cue")
        for move in (self.a, self.b):
            if (type(move) is not tuple or len(move) != len(self.cue) or
                    any(type(x) is not int or not 0 <= x < len(move) for x in move)):
                raise ValueError("expected two total maps on the panel")

    def read(self, x, word):
        if type(x) is not int or not 0 <= x < len(self.cue):
            raise ValueError("invalid reset")
        for action in word:
            if action not in ("A", "B"):
                raise ValueError("unknown action")
            x = (self.a if action == "A" else self.b)[x]
        return self.cue[x]


def lamps(linked=True):
    # The twin removes both undirected edges incident on 3.
    def move(i):
        return tuple(x ^ i if linked or 3 not in (x, x ^ i) else x for x in range(8))
    return World((1,) + (0,)*7, move(1), move(2))


def countdown(depth):
    if type(depth) is not int or depth < 2:
        raise ValueError("depth must be at least two")
    def move(bit):
        return tuple(max(0, n-1) if n % 2 == bit else n for n in range(depth+2))
    return World((1,) + (0,)*(depth+1), move(0), move(1))


@dataclass(frozen=True)
class Record:
    word: str
    cues: tuple[int, ...]


@dataclass(frozen=True)
class Vocabulary:
    labels: tuple[str, ...]
    actions: str
    outputs: tuple[int, ...]
    successors: tuple[tuple[int, ...], ...]
    classes: tuple[int, ...]

    def predict(self, x, word):
        if type(x) is not int or not 0 <= x < len(self.labels):
            raise ValueError("unknown anchor")
        c = self.classes[x]
        for a in word:
            if a not in ("A", "B") or a not in self.actions:
                raise ValueError("action outside the learned vocabulary")
            c = self.successors[c][self.actions.index(a)]
        return self.outputs[c]


@dataclass(frozen=True)
class Discovery:
    actions: str
    tests: tuple[str, ...]
    records: tuple[Record, ...]

    @property
    def cost(self):
        n = len(self.records[0].cues)
        return n*len(self.records), n*sum(len(r.word) for r in self.records)

    def build(self, owner):
        """Each observer compiles the retained tests without access to the maps."""
        if owner not in ("A", "B"):
            raise ValueError("unknown observer")
        data = {r.word: r.cues for r in self.records}
        n = len(data[""])
        # Use different local orderings and names. Anchor indices align rows only.
        tests = self.tests if owner == "A" else self.tests[::-1]
        def signature(x, start):
            return tuple(data[start+t][x] for t in tests)
        keys = [signature(x, "") for x in range(n)]
        ids = {key: i for i, key in enumerate(sorted(set(keys), reverse=owner == "B"))}
        classes = tuple(ids[key] for key in keys)
        rows = {}
        for x, c in enumerate(classes):
            row = data[""][x], tuple(ids[signature(x, a)] for a in self.actions)
            if rows.setdefault(c, row) != row:
                raise ValueError("inconsistent responses")
        return Vocabulary(tuple(f"{owner}/{i}" for i in classes), self.actions,
                          tuple(rows[i][0] for i in range(len(rows))),
                          tuple(rows[i][1] for i in range(len(rows))), classes)


def discover(n, read, actions="AB"):
    """Extend productive suffixes by one action. Query every retained prefix edge."""
    if type(n) is not int or n < 1 or actions not in ("A", "B", "AB", "BA"):
        raise ValueError("invalid panel or action set")
    records = []
    def column(word):
        values = tuple(read(x, word) for x in range(n))
        if any(type(v) is not int or v not in (0, 1) for v in values):
            raise ValueError("missing or invalid terminal cue")
        records.append(Record(word, values))
        return values

    labels = canonical(column(""))
    tests = [""]
    pos = 0
    while pos < len(tests):
        suffix = tests[pos]
        pos += 1
        for owner in actions:
            proposal = owner + suffix
            new = canonical(zip(labels, column(proposal)))
            if new != labels:
                labels = new
                tests.append(proposal)
    return Discovery(actions, tuple(tests), tuple(records))


def pooled(left, right):
    if len(left.labels) != len(right.labels):
        raise ValueError("different anchor counts")
    return tuple(f"P/{v}" for v in canonical(zip(left.labels, right.labels)))


def translate(source, target):
    return bridge(source, target, tuple((i, i) for i in range(len(source))))


def assessment(old_a, old_b, new_a, new_b):
    """Classify actual retained distinctions, including one-way erasure."""
    def exact(x, y):
        return translate(x, y).status == "exact"
    if not (exact(new_a, old_a) and exact(new_b, old_b)):
        return "loss"
    if not (exact(new_a, new_b) and exact(new_b, new_a)):
        return "asymmetric"
    pool = tuple(f"P/{v}" for v in canonical(zip(old_a, old_b)))
    if not exact(pool, new_a):
        return "joint gain"
    if exact(old_a, new_a) and exact(old_b, new_b):
        return "renaming"
    if exact(old_a, new_a) or exact(old_b, new_b):
        return "one-way transfer"
    return "pooling"


def scope(trial, round_id, n):
    return Scope("meaning", json.dumps(["joint probes and local compilation", label(trial),
                                        "A", "B", n]), round_id)


@dataclass(frozen=True)
class Session:
    status: str
    completed: int
    result: Discovery | None = None


def exchange(trial, round_id, n, current, read):
    """CYBERAN-style observation exchange. Recheck before each synthetic reset.

    current() supplies a trusted, complete snapshot including prior vetoes.
    A reset plus its action word is one atomic simulator operation.
    """
    review = scope(trial, round_id, n)
    completed = 0
    class Stop(Exception):
        pass

    def check():
        status = pair_status(review, "A", "B", current())
        if status != "mutual-interest":
            raise Stop(status)

    def observe(x, word):
        nonlocal completed
        check()
        v = read(x, word)
        if type(v) is not int or v not in (0, 1):
            raise Stop("unresolved")
        completed += 1
        return v

    try:
        result = discover(n, observe)
        check()
        return Session("complete", completed, result)
    except Stop as error:
        return Session(str(error), completed)


def commuting_minimum():
    return World((0, 0, 0, 1, 0), (1, 1, 3, 3, 4), (2, 3, 2, 3, 4))
