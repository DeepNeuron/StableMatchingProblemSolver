"""Independent closure, exact assignment controls and transfer checks for XIV."""
from collections import Counter
from fractions import Fraction
from itertools import combinations, permutations, product

from .generativity import RING, PRIOR, challenge, repair, exam, infer, intervene, learn, swap, transfer


def closure(i, j):
    """Unbounded graph search using tile destinations, with no word template."""
    seen = {RING}
    stack = [RING]
    while stack:
        current = stack.pop()
        for e in (i, j):
            f = (e+1) % 6
            nxt = tuple(f if x == e else e if x == f else x for x in current)
            if nxt not in seen:
                stack.append(nxt)
                seen.add(nxt)
    return seen


def goal(destinations):
    moved = [a for a, b in enumerate(destinations) if a != b]
    return len(moved) == 2 and (moved[1]-moved[0]) in (2, 4)


def require(test, witness):
    if not test:
        raise AssertionError(witness)


def panel():
    wins = {}
    for i, j in product(RING, repeat=2):
        result = learn(i, j)
        won = result.discovery is not None
        require(won == any(map(goal, closure(i, j))), (i, j))
        require(won == ((i-j) % 6 in (1, 5)), (i, j))
        require(result.kept and result.unexpected == won, (i, j))
        require(learn(i, j, limit=2).discovery is None, (i, j))
        if won:
            require(transfer(result.discovery), result)
        wins[i, j] = won
    return wins


def assignments(wins):
    table = Counter()
    for model in permutations(RING):
        correct = sum(i == m for i, m in enumerate(model))
        solved = sum(wins[i, (m+1) % 6] for i, m in enumerate(model))
        table[correct, solved] += 1
    return table


def menus(wins):
    return [max(sum(any(wins[i, j] for j in menu) for i in RING)
                for menu in combinations(RING, n)) for n in range(7)]


def followup():
    exam(followup=True)
    arms = ("lottery", "informed", "repair")
    total = Counter()
    for i in RING:
        counts = Counter()
        for m, k in product(RING, repeat=2):
            offers = ((m+1) % 6, (i+1) % 6, repair(i, m))
            wins = []
            for name, j in zip(arms, offers):
                result = challenge(i, j, k)
                wins.append(result is not None)
                if result is not None:
                    require(transfer(result), (i, m, k, name))
                    counts[name] += 1
                    counts[name, k] += 1
            blind, exact, safe = wins
            total["gains"] += exact and not blind
            total["losses"] += blind and not exact
            require(not blind or safe, (i, m, k))
        for k in RING:
            require(counts["repair", k] == 3*counts["lottery", k], (i, k))
        for arm, p in zip(arms, (Fraction(1, 18), Fraction(1, 6), Fraction(1, 6))):
            require(Fraction(counts[arm], 36) == p <= PRIOR, (arm, i))
            total[arm] += counts[arm]
    return dict(total)


def audit():
    exam()
    wins = panel()
    for i in RING:
        for board in permutations(RING):
            m = infer(board, swap(board, i))
            require(m == i and swap(board[::-1], m) == swap(board[::-1], i), (i, board))
        require(sum(wins[i, j] for j in RING if i != j) == 2, i)
        require(intervene(i, i).qualifies and not intervene(i, i, accept=False).qualifies, i)
        require(intervene(i, i) == intervene(i, i, scheduler=True), i)
        for model in RING:
            fixed = intervene(i, model, scheduler=True)
            require(fixed == intervene(i, i), (i, model))
            require(intervene(i, model) == learn(i, (model+1) % 6), (i, model))
    table = assignments(wins)
    require(sum(table.values()) == 720 and table[0, 6] and table[1, 1], table)
    require(sum(n*s for (_, s), n in table.items()) == 720*6*PRIOR, table)
    frontier = menus(wins)
    require(frontier == [0, 2, 4, 5, 6, 6, 6], frontier)
    # Each side predicts the other. Pair all learner types and both lottery draws.
    counts = Counter()
    for a, b, ma, mb in product(RING, repeat=4):
        for arm, x, y in (("lottery", ma, mb), ("informed", a, b)):
            left, right = wins[a, (x+1) % 6], wins[b, (y+1) % 6]
            counts[arm, "A"] += left
            counts[arm, "B"] += right
            counts[arm, "both"] += left and right
    return dict(followup=followup(), transfer_cases=720*sum(wins.values()), models=sum(table.values()),
                zero_correct_all_solved=table[0, 6], one_correct_one_solved=table[1, 1],
                max_coverage=frontier, paired_worlds=6**4,
                outcomes={f"{k}/{s}": v for (k, s), v in counts.items()})


if __name__ == "__main__":
    import json
    print(json.dumps(audit(), indent=2))
