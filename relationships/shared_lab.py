"""Render the offline XI lab from the tested compiler and conditional planner."""
from itertools import product
import json
from pathlib import Path

from .shared import compile_axes, conflict, cycle, exam, flips, revisions
from .shared_exit import FRAMES, OPTIONS, WORLDS, Limits, forecast

NAMES = ("Row", "Column", "Diagonal")


def leaf(p):
    return dict(frame=FRAMES.index(p.frame), copies=p.copies, cost=p.spent)


def scenario(left, right, copies, mode, gap):
    cases = tuple(w for w in WORLDS if all(not choice or w[i] == OPTIONS[choice-1]
                                          for i, choice in enumerate((left, right))))
    limits = Limits(copies=copies, horizon=int(mode != 1), gap=gap,
                    willing_to_answer=(mode != 2, mode != 3),
                    verified=(mode != 4, mode != 5),
                    caps=(1 if mode == 6 else 3, 1 if mode == 7 else 3))
    r = forecast(FRAMES[0], cases, limits)
    result = dict(count=len(cases), blocked=len(r.impossible_even_if_known),
                  risks=[x and x[1] for x in r.exposed], changes=r.alternatives)
    if r.plan:
        if r.plan.question:
            result.update(ask=r.plan.question.prompt(), choices=list(map(leaf, r.plan.branches)))
        else:
            result.update(choices=[leaf(r.plan)])
    return result


def render():
    exam()
    here = Path(__file__).parent
    style = (here/"attachment_lab.html").read_text(encoding="utf-8").split("<style>")[1].split("</style>")[0]
    template = (here/"shared_lab.html").read_text(encoding="utf-8")
    scenarios = {"/".join(map(str, key)): scenario(*key)
                 for key in product(range(3), range(3), range(3), range(8), range(3))}
    frames = []
    for p, q in FRAMES:
        model = compile_axes(flips(), p, q)
        frames.append(dict(names=[NAMES[OPTIONS.index(a)] for a in (p, q)],
                           axes=[p, q], steps=[model.left.updates, model.right.updates],
                           decoder=model.decoder))
    data = dict(frames=frames, scenarios=scenarios,
                questions=[revisions(FRAMES, i) for i in (0, 1)],
                conflict=conflict(cycle(), OPTIONS[0]))
    return template.replace("/*SHARED*/", style).replace("/*DATA*/null", json.dumps(data, separators=(",", ":")))


if __name__ == "__main__":
    print(render())
