"""Exact finite audit. Compare storage optimization with indistinguishable histories."""
from functools import lru_cache
from itertools import product
import json

from .return_option import OUTAGES, REQUIRED, Layout, layouts, observe, profile, reconstruct
from .sovereignty import exam, infer, worlds


@lru_cache(maxsize=None)
def distinguish(visible, target):
    """Does identical surviving evidence always mean identical target settings?

    Exhaust all four independent old bits. No reference to the optimizer's
    list of required versions. Also check the decoder on every history.
    """
    plan = Layout(tuple(frozenset({"local"}) if bit else frozenset() for bit in visible))
    classes = {}
    complete = True
    for h in product((False, True), repeat=4):
        view = observe(h, plan, frozenset(), early=target == "early")
        truth = profile(h, target)
        classes.setdefault(view, set()).add(truth)
        recovered = reconstruct(view, target)
        if any(v is not None and v != w for v, w in zip(recovered, truth)):
            raise AssertionError("wrong field")
        complete &= None not in recovered
    unique = all(len(values) == 1 for values in classes.values())
    if unique != complete:
        raise AssertionError("decoder and observation classes disagree")
    return unique


def storage():
    p = exam()["memory"]
    rows = [s for s in layouts() if s.local <= p["local_capacity"]]
    results = {}
    for mode, losses in OUTAGES.items():
        minimum = dict.fromkeys((*REQUIRED, "all"))
        for s in rows:
            views = [tuple(bool(c - lost) for c in s.copies) for lost in losses]
            known = tuple(k for k in REQUIRED if all(distinguish(v, k) for v in views))
            if known != s.menu(mode):
                raise AssertionError((s, mode, known))
            if len(known) == len(REQUIRED):
                known += ("all",)
            for k in known:
                if minimum[k] is None or s.cost < minimum[k]:
                    minimum[k] = s.cost
        results[mode] = minimum
    return dict(within_local_limit=len(rows), minimum=results)


def report():
    w = worlds()
    return dict(worlds=len(w), same_reports=infer(entry_yes=True, return_no=True),
                qualifies=sum(x.qualifies for x in w), strong=sum(x.strong for x in w),
                storage=storage())


if __name__ == "__main__":
    print(json.dumps(report(), indent=2))
