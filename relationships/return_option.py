"""A toy two-edit history. Layouts contain location names, never people's records."""
from dataclasses import dataclass
from itertools import product

# First edit overwrites pace and feedback. The second overwrites pace again
# and the original workspace. Current values need no extra copies.
VERSIONS = ("original pace", "original feedback", "middle pace", "original workspace")
SITES = ("local", "left", "right")
REQUIRED = {"early": (0, 1), "origin": (0, 1, 3), "middle": (2, 3)}
ALL = frozenset(range(len(VERSIONS)))
OUTAGES = {"online": (frozenset(),),
           "single": (frozenset(), frozenset({"left"}), frozenset({"right"})),
           "shared": (frozenset(), frozenset({"left"}), frozenset({"right"}),
                      frozenset({"left", "right"}))}


def validate_versions(ids):
    if type(ids) is not frozenset or any(type(i) is not int or i not in ALL for i in ids):
        raise ValueError("explicit set of version ids required")


@dataclass(frozen=True)
class Layout:
    copies: tuple[frozenset[str], ...]

    def __post_init__(self):
        if type(self.copies) is not tuple or len(self.copies) != len(VERSIONS) or any(
                type(c) is not frozenset or not c.issubset(SITES) for c in self.copies):
            raise ValueError("invalid layout")

    @property
    def cost(self):
        return sum(map(len, self.copies))

    @property
    def local(self):
        return sum("local" in c for c in self.copies)

    def erase(self, ids):
        validate_versions(ids)
        return Layout(tuple(frozenset() if i in ids else c for i, c in enumerate(self.copies)))

    def guaranteed(self, threat):
        # One fixed layout must serve all allowed outages. No replanning after loss.
        return frozenset(i for i, c in enumerate(self.copies)
                         if all(c - lost for lost in OUTAGES[threat]))

    def menu(self, threat):
        have = self.guaranteed(threat)
        return tuple(k for k, need in REQUIRED.items() if have.issuperset(need))


def layouts():
    choices = [frozenset(site for site, bit in zip(SITES, bits) if bit)
               for bits in product((False, True), repeat=len(SITES))]
    return (Layout(row) for row in product(choices, repeat=len(VERSIONS)))


def frontier(budget, threat, *, permitted, slots=1):
    """One least-cost example for each inclusion-maximal guaranteed set.

    Plans assume design-time consent to the listed copies on the stated
    sites. This is an ex ante comparison, never a way to recreate erased bits.
    """
    validate_versions(permitted)
    if type(budget) is not int or budget < 0 or threat not in OUTAGES:
        raise ValueError("invalid budget or threat")
    if type(slots) is not int or slots < 0:
        raise ValueError("invalid local capacity")
    best = {}
    for plan in layouts():
        if plan.local > slots or plan.cost > budget:
            continue
        if any(c and i not in permitted for i, c in enumerate(plan.copies)):
            continue
        keep = plan.guaranteed(threat)
        if keep not in best or plan.cost < best[keep].cost:
            best[keep] = plan
    return {k: plan for k, plan in best.items() if not any(k < x for x in best)}


def profile(history, target):
    """Ground truth for synthetic tests. The two new final settings are fixed."""
    p0, f0, p1, w0 = history
    if target in ("early", "origin"):
        return p0, f0, w0
    if target == "middle":
        return p1, True, w0
    raise ValueError("unknown target")


@dataclass(frozen=True)
class View:
    early: bool
    current: tuple[bool, bool, bool]
    records: tuple[bool | None, ...]


def observe(history, plan, lost, *, early=False):
    """Return only synthetic values available at this stage, with gaps as None."""
    if type(early) is not bool:
        raise ValueError("explicit stage required")
    if type(history) is not tuple or len(history) != 4 or any(type(v) is not bool for v in history):
        raise ValueError("expected four synthetic bits")
    if type(lost) is not frozenset or not lost.issubset(SITES):
        raise ValueError("unknown unavailable site")
    current = (history[2], True, history[3]) if early else (True, True, True)
    records = tuple(v if (not early or i < 2) and c - lost else None
                    for i, (v, c) in enumerate(zip(history, plan.copies)))
    return View(early, current, records)


def reconstruct(view, target):
    """Project settings from the surviving view only. No change is applied."""
    if view.early != (target == "early"):
        raise ValueError("wrong stage for target")
    current = view.current
    p0, f0, p1, w0 = view.records
    if target == "early":
        return p0, f0, current[2]
    if target == "origin":
        return p0, f0, w0
    if target == "middle":
        return p1, current[1], w0
    raise ValueError("unknown target")
