"""Exhaust the two frozen synthetic panels."""
from fractions import Fraction
from itertools import product
import json

from .interdependence import exam, grid, minimum_budget, splits, sustained
from .recovery import Response


def economics():
    counts = dict(cases=0, feasible=0, can_approach_zero=0, policies=0,
                  sustained=0, pooled_false_positive=0, plateau=0)
    for budget, a, b in grid():
        possible = False
        counts["cases"] += 1
        for s in splits(budget):
            counts["policies"] += 1
            # Direct one-step comparison independent of the budget formula.
            x = Fraction(a.initial + s.joint * a.drag, 1 + s.a)
            y = Fraction(b.initial + s.joint * b.drag, 1 + s.b)
            good = s.joint > 0 and x < a.initial and y < b.initial
            if good != sustained(a, b, s):
                raise AssertionError((a, b, s))
            possible |= good
            counts["sustained"] += good
            if s.joint and x + y < a.initial + b.initial and not good:
                counts["pooled_false_positive"] += 1
            if s.joint and x <= a.initial and y <= b.initial and not good:
                counts["plateau"] += 1
        if possible != (minimum_budget(a, b) <= budget):
            raise AssertionError((budget, a, b))
        counts["feasible"] += possible
        counts["can_approach_zero"] += possible and a.drag == b.drag == 0
    return counts


def responses():
    p = exam("recovery")
    return [Response(*args) for args in product(p["depth"], p["peak"], p["duration"])]


def recovery():
    rows = responses()
    candidates = [(x, y) for x, y in product(rows, repeat=2)
                  if x.depth < y.depth and x.peak < y.peak]
    wins = [(x, y) for x, y in candidates if y.area < x.area]
    return dict(pairs=len(rows)**2, deeper_and_higher=len(candidates), lower_area=len(wins),
                faster=sum(y.duration < x.duration for x, y in wins))


if __name__ == "__main__":
    print(json.dumps(dict(economics=economics(), recovery=recovery()), indent=2))
