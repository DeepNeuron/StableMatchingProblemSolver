"""Mutual Choice XIII. Exact forecasts on a fixed, synthetic action alphabet."""
from dataclasses import dataclass
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path

from .choice import Scope, label, pair_status

PIN = "1d5cacd0bd97d43a32036fb52c5cbd1b44a273baf9f2f31878c48d6a74494f0d"
WEIGHTS = ((13, 1, 1, 1), (4, 4, 4, 4))
# One fixed response key per context for each recipient. Inference receives
# only the requested demonstrations, never this answer key or test outcomes.
KEYS = ((0, 1, 1, 0, 1, 0), (1, 0, 0, 1, 0, 1))


def exam():
    raw = Path(__file__).with_name("surprise_exam.json").read_bytes().replace(b"\r\n", b"\n")
    if sha256(raw).hexdigest() != PIN:
        raise ValueError("surprise design pin mismatch")
    return json.loads(raw)


def bounded(x, top):
    if type(x) is not int or not 0 <= x <= top:
        raise ValueError("integer outside the panel")
    return x


def flag(x):
    if type(x) is not bool:
        raise ValueError("explicit yes or no required")
    return x


def response(key, mode):
    return (0, 1, bounded(key, 1), key)[bounded(mode, 3)]


def mass(key, varied):
    return sum(w*response(key, i) for i, w in enumerate(WEIGHTS[flag(varied)]))


def estimate(demo, varied):
    if demo is None:
        return (mass(0, varied)+mass(1, varied))//2
    # In the declared family a mode-2 answer identifies the mode-3 rule.
    return mass(bounded(demo, 1), varied)


@dataclass(frozen=True)
class Score:
    # Hits in sixteenths, quadratic losses in 256ths.
    regret: int
    spread: int
    hits: int
    ceiling: int

    @property
    def loss(self):
        return self.regret+self.spread


def score(k, q):
    """k true positive mass, q forecast positive mass, both in sixteenths."""
    bounded(k, 16)
    bounded(q, 16)
    return Score((k-q)**2, k*(16-k), k if q > 8 else 16-k, max(k, 16-k))


@dataclass(frozen=True)
class Panel:
    scores: tuple[Score, ...]
    evaluated: int
    correct: int

    def average(self, metric):
        if metric not in ("loss", "spread", "regret", "hits", "ceiling"):
            raise ValueError("unknown score")
        scale = 16 if metric in ("hits", "ceiling") else 256
        return Fraction(sum(getattr(s, metric) for s in self.scores), scale*len(self.scores))

    @property
    def conditional(self):
        return Fraction(self.correct, self.evaluated) if self.evaluated else None


def evaluate(keys, demos, varied):
    """Grade both the public next-action probability and a separate mode-3 test."""
    if not keys or len(keys) != len(demos) or len(keys) != len(varied):
        raise ValueError("all contexts must be present, using None for missing demonstrations")
    scores = []
    evaluated = correct = 0
    for key, demo, mix in zip(keys, demos, varied):
        q = estimate(demo, mix)
        scores.append(score(mass(key, mix), q))
        if demo is not None:
            evaluated += 1
            correct += demo == response(key, 3)
    return Panel(tuple(scores), evaluated, correct)


def stage(keys, t, *, learning=True, variation=True):
    bounded(t, len(keys))
    flag(learning)
    flag(variation)
    return evaluate(keys,
                    tuple(response(k, 2) if learning and i < t else None for i, k in enumerate(keys)),
                    tuple(variation and i < t for i in range(len(keys))))


def improvement(before, after):
    """Strict same-context comparison for a single direction."""
    if len(before.scores) != len(after.scores):
        raise ValueError("panel length changed")
    return (after.average("regret") < before.average("regret") and
            after.average("ceiling") < before.average("ceiling") and
            after.average("hits") < before.average("hits"))


def execute(kind, key, mode, token, varied, request=None):
    """The coin's token and the private mode are independently sampled.
    A trusted counterfactual override changes the responsive model only.
    """
    if kind not in ("responsive", "coin", "controller"):
        raise ValueError("unknown mechanism")
    bounded(token, 15)
    flag(varied)
    default = response(key, mode)
    if request is not None:
        bounded(request, 1)
    if kind == "coin":
        return int(token < mass(key, varied))
    if kind == "controller" or request is None:
        return default
    return request


def observations(kind, key, varied, request=None):
    """Exact joint counts of (mode, action), 256 units per context."""
    rows = []
    for mode, weight in enumerate(WEIGHTS[flag(varied)]):
        yes = weight*sum(execute(kind, key, mode, token, varied, request) for token in range(16))
        rows.append((weight*16-yes, yes))
    return tuple(rows)


def best_hits(rows, cue_visible):
    if flag(cue_visible):
        return sum(max(row) for row in rows)
    return max(map(sum, zip(*rows)))


def scope(trial, round_id, recipient, context):
    if recipient not in ("A", "B"):
        raise ValueError("unknown recipient")
    step = [label(trial), recipient, bounded(context, 5), "one synthetic mode-2 demonstration"]
    return Scope("surprise", json.dumps(step), round_id)


def demonstrate(trial, round_id, recipient, context, signals, read):
    """No inspection of a private live mode. One scoped synthetic example."""
    frame = scope(trial, round_id, recipient, context)
    status = pair_status(frame, "A", "B", signals)
    if status != "mutual-interest":
        return status, None
    data = read()
    if data is None:
        return "unresolved", None
    return "observed", bounded(data, 1)
