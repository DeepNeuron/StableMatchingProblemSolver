"""Offline explorer for the synthetic Mutual Choice XII experiments."""
from itertools import product
import json
from pathlib import Path

from .difference import BARRIERS, CASES, Module, exam, intervene, projection, relation, scenario, transition
from .difference_probe import assess, simulated


def history(kind, n):
    rows = []
    trace = scenario(kind, n)
    for i, r in enumerate(trace):
        details = transition(trace[i-1], r) if i else None
        rows.append(dict(correct=[r.a.correct, r.b.correct], coverage=r.a.observed,
                         distance=r.distance, enacted=[r.a.enacted, r.b.enacted],
                         counts=[len(r.a.available), len(r.b.available)],
                         lost=details["directions"][1]["lost"] if details else []))
    return rows


def experiment(preset):
    # Each module starts from the same wrong forecast. Vary only skill transfer.
    row = intervene(tuple(Module(1, 0, table) for table in preset))
    return [len(row.frozen), len(row.updated), len(row.frozen-row.updated),
            relation(row.updated, row.frozen)]


def inspections(kind, n):
    options = scenario(kind, n)[-1].b.available
    checks = []
    for depth in range(1, n+1):
        readings = simulated(n, options, depth)
        finding = assess(n, readings)
        checks.append(dict(status=finding.status, witness=finding.witness,
                           passed=sum(p.possible for p in readings), total=len(readings)))
    release = BARRIERS[kind].allows(0, independent_release=True) if kind in BARRIERS else None
    return dict(checks=checks, available=sorted(options), release=release)


def comparison(t):
    # Separate binary panel. Six fixed questions, actual and forecast answers.
    a = (0, 1, 0, 1, 0, 1)
    b = tuple(x ^ int(i < t) for i, x in enumerate(a))
    guesses = tuple(1-x for x in a)  # no learning whatsoever
    p = projection(zip(a, b, guesses))
    return dict(own=a, peer=b, guess=guesses, baseline=p.total-p.disagreements,
                correct=p.total-p.errors, lift=p.lift)


def render():
    n = exam()["trajectory"]["modules"]
    here = Path(__file__).parent
    style = (here/"attachment_lab.html").read_text(encoding="utf-8").split("<style>")[1].split("</style>")[0]
    template = (here/"difference_lab.html").read_text(encoding="utf-8")
    tables = ((0, 1), (1, 0), (1, 1), (0, 0))
    data = dict(comparisons=[comparison(t) for t in range(7)],
                histories={k: history(k, n) for k in CASES},
                offers=[experiment(p) for p in product(tables, repeat=3)],
                inspections={k: inspections(k, n) for k in
                             ("divergence", "veto", "constraint", "fragmentation")})
    return template.replace("/*SHARED*/", style).replace("/*DATA*/null", json.dumps(data, separators=(",", ":")))


if __name__ == "__main__":
    print(render())
