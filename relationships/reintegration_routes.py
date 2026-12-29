"""Post-panel extension. A mathematical endpoint need not be accessible."""
from collections import Counter, deque
from hashlib import sha256
from itertools import permutations
import json
from pathlib import Path

PIN = "425c79f888ff4ec48dd283922914f650ecea91cbf29f40ed38a3f723c983f072"
EDGES = tuple(permutations(range(4), 2))
START, GOAL = 2, 3
USABLE = (START, GOAL)


def exam():
    raw = Path(__file__).with_name("reintegration_routes.json").read_bytes().replace(b"\r\n", b"\n")
    if sha256(raw).hexdigest() != PIN:
        raise ValueError("route exam pin mismatch")
    return json.loads(raw)


def graphs():
    for mask in range(1 << len(EDGES)):
        yield frozenset(e for i,e in enumerate(EDGES) if mask & (1 << i))


def path(graph, *, continuous):
    """Shortest path with optional continuous use of learned predictions."""
    if type(continuous) is not bool or type(graph) is not frozenset or not graph.issubset(EDGES):
        raise ValueError("invalid transition graph or continuity flag")
    queue = deque([(START,)])
    seen = {START}
    while queue:
        trail = queue.popleft()
        for v in range(4):
            if (trail[-1],v) not in graph or v in seen or (continuous and v not in USABLE):
                continue
            if v == GOAL:
                return trail + (v,)
            seen.add(v)
            queue.append(trail + (v,))
    return None


def audit():
    p = exam()
    counts = Counter()
    for g in graphs():
        results = []
        for keep in (False, True):
            answer = path(g, continuous=keep)
            # Independent enumeration of all simple paths, including both orders.
            candidates = []
            for n in range(3):
                for middle in permutations((0,1), n):
                    trial = (p["start"], *middle, p["goal"])
                    if keep and not set(trial).issubset(p["continuity"]):
                        continue
                    if all(pair in g for pair in zip(trial, trial[1:])):
                        candidates.append(trial)
            if answer != min(candidates, key=len, default=None):
                raise AssertionError((g,answer,candidates))
            results.append(answer)
        counts["continuous" if results[1] else "interrupted" if results[0] else "unreachable"] += 1
    return dict(counts)


if __name__ == "__main__":
    print(json.dumps(audit(), indent=2))
