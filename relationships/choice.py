"""A bounded, exact search over voluntary, undirected introduction graphs."""
from dataclasses import dataclass
from itertools import combinations

Pair = tuple[str, str]
MAX_EDGES = 16


def label(value):
    if type(value) is not str or not value or value != value.strip():
        raise ValueError("expected a nonempty, trimmed label")
    return value


@dataclass(frozen=True)
class Scope:
    context: str
    step: str
    round_id: str

    def __post_init__(self):
        for field in (self.context, self.step, self.round_id):
            label(field)


@dataclass(frozen=True)
class Signal:
    scope: Scope
    actor: str
    other: str
    choice: str
    free_to_decline: bool | None = None
    exit_available: bool | None = None
    pressure: bool | None = None

    def __post_init__(self):
        if type(self.scope) is not Scope or label(self.actor) == label(self.other):
            raise ValueError("expected a scoped signal between different participants")
        if self.choice not in ("yes", "pause", "no", "withdraw", "unknown"):
            raise ValueError("invalid choice")
        for flag in (self.free_to_decline, self.exit_available, self.pressure):
            if flag is not None and type(flag) is not bool:
                raise ValueError("flags must be booleans or null")

    def status(self):
        if self.choice in ("no", "withdraw"):
            return "closed"
        if self.pressure is True or self.free_to_decline is False or self.exit_available is False:
            return "blocked"
        if self.choice == "pause":
            return "paused"
        if (self.choice == "yes" and self.free_to_decline is True
                and self.exit_available is True and self.pressure is False):
            return "open"
        return "unresolved"


def pair_status(scope, a, b, signals):
    """An adverse or incomplete entry cannot be erased by another yes this round."""
    if type(scope) is not Scope or label(a) == label(b):
        raise ValueError("expected a scope and two different participants")
    states = {a: [], b: []}
    for signal in signals:
        if type(signal) is not Signal:
            raise ValueError("expected Signal")
        if signal.scope == scope and {signal.actor, signal.other} == {a, b}:
            states[signal.actor].append(signal.status())
    statuses = states[a] + states[b]
    for state in ("closed", "blocked", "paused", "unresolved"):
        if state in statuses:
            return state
    return "mutual-interest" if states[a] and states[b] else "unresolved"


@dataclass(frozen=True)
class Search:
    eligible: tuple[Pair, ...]
    feasible_count: int
    stable: tuple[tuple[Pair, ...], ...]
    # A first blocking pair for each rejected graph, retained only on request.
    witnesses: tuple[tuple[tuple[Pair, ...], Pair], ...]


def solve(scope, preferences, capacities, signals, *, explain=False):
    """Enumerate every pairwise-stable graph for one scope under responsive preferences."""
    if (type(scope) is not Scope or type(preferences) is not dict or type(capacities) is not dict
            or not preferences or set(preferences) != set(capacities)):
        raise ValueError("one capacity per participant required")
    ranks = {}
    for actor, order in preferences.items():
        label(actor)
        if (type(capacities[actor]) is not int or capacities[actor] < 0
                or type(order) not in (tuple, list)):
            raise ValueError("invalid capacity or ordering")
        ranks[actor] = {label(peer): i for i, peer in enumerate(order)}
        if (len(ranks[actor]) != len(order) or actor in order
                or not ranks[actor].keys() <= preferences.keys()):
            raise ValueError("expected strict rankings of known peers")
    signals = tuple(signals)
    for signal in signals:
        if type(signal) is not Signal or (signal.scope == scope and
                (signal.actor not in ranks or signal.other not in ranks)):
            raise ValueError("invalid signal or unknown participant")
    edges = tuple((a, b) for a, b in combinations(sorted(ranks), 2)
                  if capacities[a] and capacities[b] and b in ranks[a] and a in ranks[b]
                  and pair_status(scope, a, b, signals) == "mutual-interest")
    if len(edges) > MAX_EDGES:
        raise ValueError(f"exact search limited to {MAX_EDGES} eligible edges")

    partners = {p: set() for p in ranks}
    selected, stable, witnesses = [], [], []
    count = 0

    def prefers(p, q):
        return (len(partners[p]) < capacities[p]
                or any(ranks[p][q] < ranks[p][old] for old in partners[p]))

    def visit(i):
        nonlocal count
        if i == len(edges):
            count += 1
            for a, b in edges:
                if b not in partners[a] and prefers(a, b) and prefers(b, a):
                    if explain:
                        witnesses.append((tuple(selected), (a, b)))
                    return
            stable.append(tuple(selected))
            return
        visit(i + 1)
        a, b = edges[i]
        if len(partners[a]) < capacities[a] and len(partners[b]) < capacities[b]:
            partners[a].add(b)
            partners[b].add(a)
            selected.append((a, b))
            visit(i + 1)
            selected.pop()
            partners[b].remove(a)
            partners[a].remove(b)

    visit(0)
    return Search(edges, count, tuple(stable), tuple(witnesses))
