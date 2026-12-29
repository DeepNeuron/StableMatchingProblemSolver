"""Independent counts for Mutual Choice XII. Run from the repository root."""
from collections import Counter
from itertools import product
import json

from .difference import CASES, Module, exam, intervene, relation, scenario, strict_step
from .difference_probe import first_gap


def direct(modules, updated):
    # Enumerate whole action vectors. No bit-subset menu constructor.
    choices = []
    for m in modules:
        offered = m.truth if updated else m.prior
        choices.append((0, 1) if m.works[offered] else (0,))
    return frozenset(sum(x * 2**i for i, x in enumerate(row)) for row in product(*choices))


def offers():
    alphabet = tuple(Module(t, p, (a, b)) for t, p, a, b in product((0, 1), repeat=4))
    counts = {}
    for n in range(1, 5):
        tally = Counter()
        for modules in product(alphabet, repeat=n):
            result = intervene(modules)
            a, b = direct(modules, False), direct(modules, True)
            if (result.frozen != a or result.substitute != b or result.updated != b
                    or len(b)*2**result.lost != len(a)*2**result.gained
                    or result.after != n or result.before != sum(m.prior == m.truth for m in modules)):
                raise AssertionError(modules)
            tally[relation(b, a)] += 1
            if result.before < n:
                tally["better"] += 1
                if len(b) > len(a) and a-b:
                    tally["more_but_loss"] += 1
        counts[n] = dict(tally)
    for a, b, old, new in product((0, 1), repeat=4):
        before, after = (a, b)[old], (a, b)[new]
        gain, loss = int(after > before), int(before > after)
        if before+gain != after+loss:
            raise AssertionError("single module")
    return counts


def forbidden(n):
    """Precompute ternary cylinders as bitsets of matching complete actions."""
    cylinders = []
    for pattern in product((None, 0, 1), repeat=n):
        cover = 0
        for x in range(1 << n):
            if all(v is None or v == (x >> i) & 1 for i, v in enumerate(pattern)):
                cover |= 1 << x
        cylinders.append((n-pattern.count(None), cover))
    return sorted(cylinders)


def observability():
    results = {}
    for n in range(1, 5):
        tally = Counter()
        clauses = forbidden(n)
        for mask in range(1, 1 << (1 << n)):
            menu = frozenset(x for x in range(1 << n) if mask & (1 << x))
            oracle = next((k for k, hit in clauses if not hit & mask), None)
            actual = first_gap(n, menu)
            if oracle != (actual and actual[0]):
                raise AssertionError((n, menu, oracle, actual))
            tally[str(oracle) if oracle else "complete"] += 1
        results[n] = dict(tally)
    return results


def audit():
    n = exam()["trajectory"]["modules"]
    histories = {k: scenario(k, n) for k in CASES}
    public = lambda k: tuple(r.public for r in histories[k])
    for k in ("fragmentation", "veto", "constraint", "substitute"):
        if public(k) != public("divergence"):
            raise AssertionError(k)
    if (histories["veto"] != histories["constraint"] or
            public("assimilation") != public("convergence")):
        raise AssertionError("twin mismatch")
    positive = histories["divergence"]
    if not all(strict_step(x, y) for x, y in zip(positive, positive[1:])):
        raise AssertionError("strict trajectory failed")
    return dict(offers=offers(), menus=observability())


if __name__ == "__main__":
    print(json.dumps(audit(), indent=2))
