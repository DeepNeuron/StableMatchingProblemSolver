"""Reproduce XIII with outcome-level scoring and a separate reserve oracle."""
from collections import Counter
from itertools import product
import json

from .surprise import (KEYS, WEIGHTS, best_hits, exam, improvement, observations,
                       score, stage)
from .surprise_reserve import Reserve


def brute(k, q):
    # Score all sixteen outcomes explicitly, including ties.
    outcomes = [1]*k+[0]*(16-k)
    def quadratic(prediction):
        return sum((16*y-prediction)**2 for y in outcomes)
    fit = [quadratic(x) for x in range(17)]
    success = [outcomes.count(x) for x in (0, 1)]
    return (fit[q]-min(fit), min(fit), success[int(q > 8)], max(success))


def forecasts():
    cells = []
    for k, q in product(range(17), repeat=2):
        s = score(k, q)
        if brute(k, q) != (16*s.regret, 16*s.spread, s.hits, s.ceiling):
            raise AssertionError((k, q))
        cells.append((k, s))
    total = split = actual = 0
    losses = Counter()
    for (k, a), (j, b) in product(cells, repeat=2):
        total += 1
        if k == j and a.ceiling != b.ceiling:
            raise AssertionError("fixed-law ceiling changed")
        if b.regret < a.regret and b.ceiling < a.ceiling:
            split += 1
            actual += b.hits < a.hits
            losses["better" if b.loss < a.loss else "worse" if b.loss > a.loss else "same"] += 1
    return dict(transitions=total, split=split, also_lower_actual_hits=actual, raw_loss=dict(losses))


def trajectories(n):
    steps = 0
    for keys in product((0, 1), repeat=n):
        for t in range(1, n+1):
            before, after = stage(keys, t-1), stage(keys, t)
            fixed = stage(keys, t, variation=False)
            frozen = stage(keys, t, learning=False)
            if not (improvement(before, after) and after.average("loss") > before.average("loss")
                    and after.average("loss") < frozen.average("loss")
                    and fixed.average("ceiling") == stage(keys, 0).average("ceiling")
                    and after.correct == after.evaluated == t):
                raise AssertionError((keys, t))
            steps += 1
    results = {}
    for learn, vary in product((False, True), repeat=2):
        directions = [stage(keys, n, learning=learn, variation=vary) for keys in KEYS]
        results[f"learn={learn},vary={vary}"] = [
            {name: str(p.average(name)) for name in ("regret", "spread", "loss", "hits", "ceiling")}
            for p in directions]
    return dict(steps=steps, controls=results)


def controls():
    checked = 0
    for key, varied in product((0, 1), (False, True)):
        free, coin, gate = (observations(kind, key, varied) for kind in
                            ("responsive", "coin", "controller"))
        if not (free == gate and free != coin and tuple(map(sum, zip(*free))) ==
                tuple(map(sum, zip(*coin))) and best_hits(free, True) == 256 and
                best_hits(coin, True) == best_hits(coin, False)):
            raise AssertionError((key, varied))
        for request in (0, 1):
            if (observations("responsive", key, varied, request) == gate or
                    observations("controller", key, varied, request) != gate):
                raise AssertionError("override disagreement")
        checked += 1
    return checked


def earliest(cap, cost):
    # Independent shortest-path argument. In 2j-1 rounds at most j joint
    # starts can occur. Non-start rounds recover at least one unit.
    # Alternating joint and own-only rounds attain that bound.
    if cost <= 1:
        return None
    if cap < cost-1:
        return 1
    if cost == 2:
        return None
    return 2*((cap-1)//(cost-2))+1


def stress(design):
    tested = safe = 0
    for cap, cost in product(design["capacities"], design["startup_costs"]):
        resource = Reserve(cap, cost)
        path = resource.first_failure()
        horizon = earliest(cap, cost)
        if (path is None) != resource.safe or (len(path) if path else None) != horizon:
            raise AssertionError((resource, path, horizon))
        if path:
            levels = resource.trace(path)
            if len(levels) != len(path)+1 or levels[-1] >= 0 or min(levels[:-1]) < 0:
                raise AssertionError(levels)
        tested += 1
        safe += resource.safe
    return dict(tested=tested, all_paths_safe=safe)


def audit():
    design = exam()
    if tuple(map(tuple, design["trajectory"]["mode_counts"])) != WEIGHTS:
        raise AssertionError("mode schedule differs from design")
    return dict(forecasts=forecasts(), trajectory=trajectories(design["trajectory"]["contexts"]),
                paired_controls=controls(), stability=stress(design["stability"]))


if __name__ == "__main__":
    print(json.dumps(audit(), indent=2))
