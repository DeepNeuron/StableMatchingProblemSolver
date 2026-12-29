"""Mutual Choice II. A synthetic, closed model, never a classifier of people."""
from collections import defaultdict
from dataclasses import asdict, dataclass
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path

from .choice import Scope, Signal
from .dialogue import Round, review

PIN = "0c23201d4cd4e6fff3c092b7f03f8488ea4769ad63c26c44439396fff6be5b61"


def protocol():
    raw = Path(__file__).with_name("attachment_exam.json").read_bytes().replace(b"\r\n", b"\n")
    if sha256(raw).hexdigest() != PIN:
        raise ValueError("attachment exam pin mismatch")
    return json.loads(raw)


@dataclass(frozen=True)
class World:
    ordinary: tuple[int, int]
    penalty: tuple[int, int]
    gain: int

    def __post_init__(self):
        for costs in (self.ordinary, self.penalty):
            if (type(costs) is not tuple or len(costs) != 2 or
                    any(type(x) is not int or x < 0 for x in costs)):
                raise ValueError("expected two nonnegative integer costs")
        if type(self.gain) is not int:
            raise ValueError("expected integer departure gain")

    @property
    def renews(self):
        return self.gain <= sum(self.ordinary) + sum(self.penalty)

    @property
    def protected_renewal(self):
        # Ideal intervention: remove imposed costs only, hold everything else fixed.
        return self.gain <= sum(self.ordinary)

    @property
    def exposed(self):
        return any(self.penalty)

    @property
    def pivotal(self):
        return self.renews and not self.protected_renewal

    def readings(self):
        a, b = self.ordinary
        p, q = self.penalty
        return dict(total_now=a+p, ordinary_now=a, total_later=b+q, ordinary_later=b,
                    protected_renewal=self.protected_renewal)


def worlds(plan):
    for a, b, p, q in product(plan["each_cost"], repeat=4):
        for g in plan["gain"]:
            w = World((a, b), (p, q), g)
            if w.renews:
                yield w


def declared_history(w, rounds=3):
    """Same v1 declarations by construction. Hidden fields never reach review()."""
    if not w.renews:
        raise ValueError("renewals only")
    turns = []
    for i in range(rounds):
        scope = Scope("collaboration", "renew", str(i))
        signals = tuple(Signal(scope, a, b, "yes", True, True, False)
                        for a, b in (("A", "B"), ("B", "A")))
        turns.append(Round(str(i), ("renew",), signals))
    return {"dialogue": review("collaboration", "A", "B", turns),
            "satisfaction": ["positive"] * rounds, "joint_sessions": rounds}


def assess(evidence):
    """Exact version space for this finite panel. Omit a missing channel."""
    plan = protocol()
    if type(evidence) is not dict or not evidence.keys() <= set(plan["channels"]):
        raise ValueError("unknown evidence channel")
    for key, value in evidence.items():
        if type(value) is not (bool if key == "protected_renewal" else int):
            raise ValueError("wrong evidence type")
    candidates = [w for w in worlds(plan) if evidence.items() <= w.readings().items()]
    result = {"consistent_worlds": len(candidates)}
    for target in plan["targets"]:
        values = {getattr(w, target) for w in candidates}
        result[target] = ("inconsistent" if not values else "unresolved" if len(values) > 1
                          else "yes" if True in values else "no")
    return result


def partition(panel, view, target):
    """Group only by visible readings. Return a collision if a class is mixed."""
    buckets = defaultdict(dict)
    for w in panel:
        readings = w.readings()
        key = tuple(readings[k] for k in view)
        buckets[key].setdefault(getattr(w, target), w)
    mixed = [group for group in buckets.values() if len(group) == 2]
    return {"view": view, "classes": len(buckets), "mixed_classes": len(mixed),
            "collision": [asdict(mixed[0][v]) for v in (False, True)] if mixed else None}


def attacks():
    # Each pair defeats a proposed inference. Values outside the observation
    # model represent deliberate violations of its assumptions.
    base = World((0, 0), (0, 0), -1)
    late = World((0, 0), (0, 1), -1)
    dependent = World((1, 1), (0, 0), 1)
    sanctioned = World((0, 0), (1, 1), 1)
    before = {k: v for k, v in dependent.readings().items() if k.startswith("total")}
    return {
        "late_only": [w.readings()["total_now"] for w in (base, late)],
        "nonpivotal": [w.protected_renewal for w in (base, late)],
        "handoff": {"before": before, "after_removing_all_costs":
                    [w.gain <= 0 for w in (dependent, sanctioned)],
                    "under_penalty_removal": [w.protected_renewal for w in (dependent, sanctioned)]},
        "masked_penalty": {"if_observer_is_shown_ordinary_costs_as_totals": assess(base.readings()),
                           "actual_exposure": late.exposed},
        "missing_record": assess({k:v for k,v in base.readings().items() if k != "total_later"}),
    }


def report():
    plan = protocol()
    panel = tuple(worlds(plan))
    channels = plan["channels"]
    views = [keys for n in range(len(channels)+1) for keys in combinations(channels, n)]
    results = {}
    for target in plan["targets"]:
        rows = [partition(panel, view, target) for view in views]
        sufficient = [r["view"] for r in rows if not r["mixed_classes"]]
        minimal = [v for v in sufficient if not any(set(s) < set(v) for s in sufficient)]
        results[target] = {"minimal": minimal, "sufficient_count": len(sufficient), "rows": rows}
    willing = World((0,0), (0,0), -1)
    sanctioned = World((0,0), (1,1), 1)
    return {"exam": PIN, "renewals": len(panel), "targets": results, "attacks": attacks(),
            "matched_histories": [declared_history(w) for w in (willing, sanctioned)]}


if __name__ == "__main__":
    print(json.dumps(report(), indent=2))
