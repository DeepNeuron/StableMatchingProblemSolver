"""Render the synthetic Mutual Choice X lab without network dependencies."""
import json
from pathlib import Path

from .coupling import canonical
from .meaning import (assessment, commuting_minimum, countdown, discover, exam, lamps,
                      pooled, translate)
from .meaning_audit import run_pair


def example(title, world, pair):
    n = len(world.cue)
    a, b = (discover(n, world.read, role).build(role) for role in "AB")
    record = run_pair(world, title)
    left, right = record.build("A"), record.build("B")
    pool = pooled(a, b)
    vocab = (a.labels, b.labels, pool, left.labels)
    x, y = pair
    splits = [r.word for r in record.records if r.cues[x] != r.cues[y]]
    return dict(title=title, cue=world.cue, A=world.a, B=world.b, pair=pair,
                levels=[canonical(v) for v in vocab], labels=[left.labels, right.labels],
                tests=record.tests, cost=record.cost, witness=splits[0] if splits else "",
                status=assessment(a.labels, b.labels, left.labels, right.labels),
                dictionary=translate(left.labels, right.labels).mapping)


def render():
    exam()
    here = Path(__file__).parent
    style = (here/"attachment_lab.html").read_text(encoding="utf-8").split("<style>")[1].split("</style>")[0]
    template = (here/"meaning_lab.html").read_text(encoding="utf-8")
    cases = [example("Eight starts · Linked", lamps(), (3, 7)),
             example("Eight starts · Isolated twin", lamps(False), (3, 7)),
             example("Four starts · Order matters", countdown(2), (2, 3)),
             example("Five starts · Either order", commuting_minimum(), (0, 4))]
    delay = [example(f"Depth {d}", countdown(d), (d, d+1)) for d in range(2, 13)]
    data = json.dumps(dict(cases=cases, delay=delay), separators=(",", ":"))
    return template.replace("/*SHARED*/", style).replace("/*DATA*/null", data)


if __name__ == "__main__":
    print(render())
