"""Independent exhaustive oracle for the pinned studio panel."""
from collections import Counter
from functools import lru_cache
from itertools import permutations, product
import json

from .reintegration import OLD, OUTCOMES, NEW, MENUS, closest, grid, insert, targets


@lru_cache(None)
def candidates(rules):
    """Try every full order and score pair differences by direct comparison."""
    found = []
    for order in permutations(OUTCOMES):
        prefix = order[:order.index(NEW)]
        if any((r in (1,3) and i not in prefix) or (r in (2,3) and i in prefix)
               for i,r in enumerate(rules)):
            continue
        old = [x for x in order if x != NEW]
        loss = sum(a > b for i,a in enumerate(old) for b in old[i+1:])
        found.append((loss, order))
    return tuple(found)


@lru_cache(None)
def changes(order, facts):
    """Recompute the winner on all 15 menus without a cut or pairwise shortcut."""
    return tuple(menu for menu in MENUS
                 if min(menu, key=lambda i: order.index(facts[i])) != menu[0])


def audit():
    distance = Counter()
    counts = Counter()
    for rules in product(range(4), repeat=4):
        orders = candidates(rules)
        witness = closest(rules)
        if not orders:
            if witness is not None:
                raise AssertionError(rules)
            distance["inconsistent"] += 1
        else:
            loss = min(d for d,_ in orders)
            if witness not in orders or witness[0] != loss:
                raise AssertionError((rules, witness, loss))
            distance[str(loss)] += 1
    for w in grid():
        counts["worlds"] += 1
        exact = [o for d,o in candidates(w.endorsed) if d == 0]
        valid = {"values": exact,
                 "top": [o for o in exact if OLD not in changes(o,w.facts)],
                 "all_menus": [o for o in exact if not changes(o,w.facts)]}
        for key, indices in targets(w).items():
            if {insert(k) for k in indices} != set(valid[key]):
                raise AssertionError((w, key, indices, valid[key]))
            counts[key] += bool(indices)
    return {"panel": dict(counts), "minimum_old_reversals_per_rule_set": dict(distance)}


if __name__ == "__main__":
    print(json.dumps(audit(), indent=2))
