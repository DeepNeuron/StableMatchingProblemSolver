"""Independent finite checks for the pinned Mutual Choice X exam."""
from itertools import combinations, product
import json

from .choice import Signal
from .meaning import (World, assessment, discover, exam, exchange, lamps, pooled,
                      scope, translate)


def separated(values, pairs):
    return sum((values[i] != values[j]) << k for k, (i, j) in enumerate(pairs))


def preimages(move, n):
    """Each observable is a subset of anchors. Pull it back along one action."""
    return [sum(((mask >> x) & 1) << i for i, x in enumerate(move))
            for mask in range(1 << n)]


def pull_pairs(move, pairs):
    """Independent method. Work on unordered pairs, without any test columns."""
    index = {pair: i for i, pair in enumerate(pairs)}
    targets = []
    for x, y in pairs:
        i, j = sorted((move[x], move[y]))
        targets.append(0 if i == j else 1 << index[i, j])
    return [sum(bool(mask & t) << i for i, t in enumerate(targets))
            for mask in range(1 << len(pairs))]


def pair_closure(seed, a, b):
    while True:
        nxt = seed | a[seed] | b[seed]
        if nxt == seed:
            return seed
        seed = nxt


def tests_closure(cue, a, b, cuts):
    stack = [cue]
    seen = {cue}
    result = 0
    while stack:
        test = stack.pop()
        result |= cuts[test]
        for nxt in (a[test], b[test]):
            if nxt not in seen:
                stack.append(nxt)
                seen.add(nxt)
    return result


def panel(n):
    if type(n) is not int or not 1 <= n <= 4:
        raise ValueError("exhaustive panel limited to 1..4")
    moves = list(product(range(n), repeat=n))
    pairs = list(combinations(range(n), 2))
    cues = [tuple((c >> x) & 1 for x in range(n)) for c in range(1 << n)]
    cuts = [separated(cue, pairs) for cue in cues]
    tests = [preimages(m, n) for m in moves]
    pulls = [pull_pairs(m, pairs) for m in moves]
    solo = [[tests_closure(c, t, t, cuts) for c in range(len(cues))] for t in tests]
    solo_pairs = [[pair_closure(seed, p, p) for seed in cuts] for p in pulls]
    if solo_pairs != solo:
        raise AssertionError("solo disagreement")
    strata = {k: dict(total=0, gain=0) for k in ("commuting", "noncommuting")}
    for i, a in enumerate(moves):
        for j, b in enumerate(moves):
            commute = all(a[b[x]] == b[a[x]] for x in range(n))
            group = strata["commuting" if commute else "noncommuting"]
            group["total"] += len(cues)
            for c, cue in enumerate(cues):
                pool = solo[i][c] | solo[j][c]
                both = tests_closure(c, tests[i], tests[j], cuts)
                alt = pair_closure(cuts[c], pulls[i], pulls[j])
                one = pool | pulls[i][pool] | pulls[j][pool]
                if both != alt or pool & ~both or (one != pool) != (both != pool):
                    raise AssertionError((a, b, cue))
                group["gain"] += both != pool
                if n <= 3:
                    world = World(cue, a, b)
                    for acts, expected in (("A", solo[i][c]), ("B", solo[j][c]), ("AB", both)):
                        actual = discover(n, world.read, acts).build(acts[0])
                        if separated(actual.labels, pairs) != expected:
                            raise AssertionError((world, acts))
    return strata


def yes(review):
    return tuple(Signal(review, a, b, "yes", True, True, False)
                 for a, b in (("A", "B"), ("B", "A")))


def run_pair(world, trial):
    n = len(world.cue)
    signals = yes(scope(trial, "one", n))
    record = exchange(trial, "one", n, lambda: signals, world.read)
    if record.status != "complete":
        raise AssertionError(record.status)
    return record.result


def transfer(linked):
    world = lamps(linked)
    a, b = (discover(8, world.read, action).build(action) for action in "AB")
    pair = run_pair(world, "linked" if linked else "isolated")
    left, right = pair.build("A"), pair.build("B")
    # A single controller repeats the protocol with both actions available.
    operator = discover(8, world.read)
    if operator.records != pair.records or operator.cost != pair.cost:
        raise AssertionError("unmatched resources")
    models = (left, right, operator.build("A"))
    # None of the compiled models has a read callback or a transition oracle.
    count = 0
    for length in range(3, 7):
        for word in product("AB", repeat=length):
            for x in range(8):
                truth = world.read(x, word)
                if any(model.predict(x, word) != truth for model in models):
                    raise AssertionError((linked, x, word))
                count += 1
    result = assessment(a.labels, b.labels, left.labels, right.labels)
    if result != ("joint gain" if linked else "pooling"):
        raise AssertionError(result)
    return dict(status=result, classes=[len(set(v)) for v in (
        a.labels, b.labels, pooled(a, b), left.labels)], productive=pair.tests,
        reset_trials=pair.cost[0], action_calls=pair.cost[1], predictions_per_model=count,
        translation=translate(left.labels, right.labels).status)


def audit():
    design = exam()
    for a in "AB":
        if discover(8, lamps().read, a) != discover(8, lamps(False).read, a):
            raise AssertionError("different solo evidence")
    return dict(panel={n: panel(n) for n in design["panel"]["sizes"]},
                linked=transfer(True), isolated=transfer(False))


if __name__ == "__main__":
    print(json.dumps(audit(), indent=2))
