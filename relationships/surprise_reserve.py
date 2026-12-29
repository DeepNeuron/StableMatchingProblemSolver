"""Check commitments for every action path, independently for each recipient."""
from collections import deque
from dataclasses import dataclass

from .surprise import bounded, flag

ACTIONS = ((0, 0), (0, 1), (1, 0), (1, 1))


@dataclass(frozen=True)
class Reserve:
    capacity: int
    startup: int

    def __post_init__(self):
        if any(type(x) is not int or x < 0 for x in (self.capacity, self.startup)):
            raise ValueError("nonnegative whole units required")

    @property
    def safe(self):
        return self.startup <= 2 and self.capacity >= max(0, self.startup-1)

    def advance(self, state, action):
        balance, previous = state
        if type(balance) is not int or not 0 <= balance <= self.capacity:
            raise ValueError("invalid balance or previous breach")
        flag(previous)
        x, y = action
        joint = bool(bounded(x, 1) * bounded(y, 1))
        charge = self.startup if joint and not previous else 0
        return min(self.capacity, balance + 2 - x - charge), joint

    def trace(self, path):
        state = (self.capacity, False)
        levels = [state[0]]
        for action in path:
            state = self.advance(state, action)
            levels.append(state[0])
            if state[0] < 0:
                break
        return tuple(levels)

    def first_failure(self):
        """BFS in (remaining units, previous joint activity) for a shortest path."""
        initial = self.capacity, False
        queue = deque([initial])
        parents = {initial: None}
        while queue:
            s = queue.popleft()
            for action in ACTIONS:
                nxt = self.advance(s, action)
                if nxt in parents:
                    continue
                parents[nxt] = s, action
                if nxt[0] < 0:
                    path = []
                    while parents[nxt] is not None:
                        nxt, a = parents[nxt]
                        path.append(a)
                    return tuple(reversed(path))
                queue.append(nxt)
        return None


@dataclass(frozen=True)
class Protection:
    reserve: Reserve | None
    authored: bool | None
    refusal: bool | None
    independent_exit: bool | None
    commitment_preserved: bool | None

    def status(self):
        checks = (self.authored, self.refusal, self.independent_exit,
                  self.commitment_preserved, self.reserve.safe if self.reserve is not None else None)
        if any(v is not None and type(v) is not bool for v in checks):
            raise ValueError("evidence must be explicit or unknown")
        if False in checks:
            return "breach possible"
        return "unresolved" if None in checks else "protected in model"


def mutual(a, b):
    results = a.status(), b.status()
    for status in ("breach possible", "unresolved"):
        if status in results:
            return status
    return "protected in model"


def assess(before, after, protections):
    """One panel per recipient, evaluated on the same ordered contexts.

    Only the mechanism's examiner can provide the true-law scores. A result
    here grants no permission and cannot recover omitted safety facts.
    """
    from .surprise import improvement
    if any(len(values) != 2 for values in (before, after, protections)):
        raise ValueError("two separate directions required")
    trend = tuple(improvement(a, b) for a, b in zip(before, after))
    status = mutual(*protections)
    return dict(directions=trend, protection=status,
                qualifies=all(trend) and status == "protected in model")
