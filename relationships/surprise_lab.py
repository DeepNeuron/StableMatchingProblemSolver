"""Build the offline lab from the scored scenarios and checked reserve model."""
from itertools import product
import json
from pathlib import Path

from .surprise import KEYS, best_hits, exam, mass, observations, stage
from .surprise_reserve import Reserve


def row(keys, t, learn, vary):
    p = stage(keys, t, learning=learn, variation=vary)
    return dict(truth=[mass(k, vary and i < t) for i, k in enumerate(keys)],
                forecasts=[mass(k, vary and i < t) if learn and i < t
                           else (8 if vary and i < t else 2) for i, k in enumerate(keys)],
                scores={x: float(p.average(x)) for x in ("regret", "loss", "spread", "hits", "ceiling")},
                tested=p.evaluated, correct=p.correct)


def evidence(name, key):
    cells = observations(name, key, True)
    return dict(yes=sum(y for _, y in cells), public=best_hits(cells, False),
                informed=best_hits(cells, True), rates=[y/64 for _, y in cells],
                override=sum(x for x, _ in observations(name, key, True, 0)))


def stress(cap, cost):
    a, b = Reserve(cap, 2), Reserve(cap, cost)
    # If no failing sequence exists, show six rounds of joint starts and pauses.
    path = b.first_failure() or ((1, 1), (1, 0))*3
    return dict(a=a.trace(tuple((y, x) for x, y in path)), b=b.trace(path),
                safe=b.safe, actions=["AB" if x and y else "B" for x, y in path])


def render():
    n = exam()["trajectory"]["contexts"]
    here = Path(__file__).parent
    css = (here/"attachment_lab.html").read_text(encoding="utf-8").split("<style>")[1].split("</style>")[0]
    template = (here/"surprise_lab.html").read_text(encoding="utf-8")
    data = dict(steps={f"{i}/{learn}/{vary}": [row(keys, t, bool(learn), bool(vary)) for t in range(n+1)]
                       for i, keys in enumerate(KEYS) for learn, vary in product((0, 1), repeat=2)},
                controls={name: [evidence(name, k) for k in (0, 1)]
                          for name in ("responsive", "coin", "controller")},
                stress={f"{c}/{k}": stress(c, k) for c, k in product(range(1, 9), range(1, 7))})
    return template.replace("/*SHARED*/", css).replace("/*DATA*/null", json.dumps(data, separators=(",", ":")))


if __name__ == "__main__":
    print(render())
