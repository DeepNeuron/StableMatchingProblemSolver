"""Exhaustive controls built independently of the local compiler and planner."""
from collections import Counter
from itertools import combinations, permutations, product
import json

from .meaning import World
from .meaning_audit import pair_closure, pull_pairs, separated
from .shared import axes, conflict, exam, independent_pairs, learn
from .shared_exit import Limits, WORLDS, solve


def generated():
    """Construct all pairs of unary register updates under all 24 codebooks."""
    result = Counter()
    updates = tuple(product((0, 1), repeat=2))
    for code in permutations(range(4)):
        moves = []
        for lo, hi in product(updates, repeat=2):
            moves.append(tuple(code.index(lo[x % 2]+2*hi[x // 2]) for x in code))
        for key in product(moves, repeat=2):
            result[key] += 1
    return result


def representation():
    machines = generated()
    moves = list(product(range(4), repeat=4))
    pairs = list(combinations(range(4), 2))
    cues = [(cue, separated(cue, pairs)) for cue in product((0, 1), repeat=4)]
    pulls = {a: pull_pairs(a, pairs) for a in moves}
    valid = {a: {p for p in axes(4) if conflict(World((0,)*4, a, a), p) is None}
             for a in moves}
    blocks = {mask: 4-len({y for k, (x, y) in enumerate(pairs) if not mask & (1 << k)})
              for mask in range(64)}
    sizes, frames = Counter(), Counter()
    # Smaller quotients can recur across many concrete panels.
    seen = {}
    for a, b in product(moves, repeat=2):
        good = valid[a] & valid[b]
        ordered = sum(len(set(zip(p, q))) == 4 for p, q in product(good, repeat=2))
        # Each ordered pair has exactly four independent polarity choices.
        if 4*ordered != machines[a, b]:
            raise AssertionError(("generator disagreement", a, b))
        for cue, seed in cues:
            mask = pair_closure(seed, pulls[a], pulls[b])
            n = blocks[mask]
            sizes[n] += 1
            if n == 4:
                frames[n, ordered] += 1
                continue
            if n == 1:
                frames[1, 1] += 1
                continue
            key = mask, a, b
            if key not in seen:
                classes, reduced = learn(4, World(cue, a, b).read)
                if separated(classes, pairs) != mask:
                    raise AssertionError("X and pair propagation disagree")
                seen[key] = len(independent_pairs(reduced))
            frames[n, seen[key]] += 1
    return {n: dict(total=sizes[n], by_frame_count={k: v for (j, k), v in sorted(frames.items())
                                                   if j == n}) for n in sorted(sizes)}


def all_information_sets():
    for n in range(1, len(WORLDS)+1):
        yield from combinations(WORLDS, n)


def oracle(cases, copies, depth):
    """Enumerate raw codebooks and decoders. A question can learn a role's
    entire binary request. Default caps 3, gap 2. Each role is asked at
    most once since a repeated question cannot further split its answers.
    """
    def fits(cost):
        return max(cost) <= 3 and abs(cost[0]-cost[1]) <= 2

    def policy(worlds, asked):
        for code in permutations(range(4)):
            spent = [int(i in asked) for i in (0, 1)]
            extra = 0
            for i in (0, 1):
                # A one-bit decoder is one of the four binary truth tables.
                outputs = {tuple(table[(value >> i) & 1] for value in code)
                           for table in product((0, 1), repeat=2)}
                if any(w[i] not in outputs for w in worlds):
                    extra += 1
                    spent[i] += 2
            if extra <= copies and fits(spent):
                return True
        if len(asked) == depth:
            return False
        for i in (0, 1):
            if i in asked:
                continue
            groups = [tuple(w for w in worlds if w[i] == answer) for answer in {w[i] for w in worlds}]
            if len(groups) == 2 and all(policy(g, asked+(i,)) for g in groups):
                return True
        return False

    return policy(cases, ())


def verify_path(plan, cases, limits):
    """Replay every leaf by testing collisions directly, without BRIDGE."""
    for w in cases:
        step = plan
        spent = list(limits.spent)
        depth = 0
        while step.question:
            q = step.question
            spent[q.owner] += 1
            depth += 1
            if (depth > limits.horizon or not limits.willing_to_answer[q.owner]
                    or not limits.fits(spent) or tuple(spent) != step.spent):
                raise AssertionError("question burden")
            step = step.branches[w[q.owner][q.x] != w[q.owner][q.y]]
        if sum(step.copies) > limits.copies or len(set(zip(*step.frame))) != 4:
            raise AssertionError("invalid leaf")
        for i in (0, 1):
            if step.copies[i]:
                if not limits.verified[i]:
                    raise AssertionError("unverified portable bit")
                spent[i] += 2
            else:
                for x, y in combinations(range(4), 2):
                    if step.frame[i][x] == step.frame[i][y] and w[i][x] != w[i][y]:
                        raise AssertionError("exit distinction lost")
        if tuple(spent) != step.spent or not limits.fits(spent):
            raise AssertionError("leaf burden")


def protection():
    counts = {}
    for copies, depth in product(range(3), repeat=2):
        limits = Limits(copies=copies, horizon=depth)
        successes = 0
        for cases in all_information_sets():
            plan = solve(cases, limits)
            if (plan is not None) != oracle(cases, copies, depth):
                raise AssertionError((cases, limits, plan))
            if plan:
                verify_path(plan, cases, limits)
                successes += 1
        counts[f"{copies}/{depth}"] = successes
    return counts


def audit():
    exam()
    return dict(representation=representation(), robust_plans=protection())


if __name__ == "__main__":
    print(json.dumps(audit(), indent=2))
