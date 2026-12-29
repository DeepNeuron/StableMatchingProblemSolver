"""Render the synthetic return planner with precomputed Python decisions."""
from dataclasses import replace
from itertools import product
import json
from pathlib import Path

from .choice import Scope
from .recovery import Agency
from .return_option import ALL, OUTAGES, SITES, VERSIONS, frontier
from .sovereignty import Request, Transition, infer, review


def stories():
    x = Transition(-1, 2, 1, 0, True, True, True)
    cases = [
        ("A change of mind", x,
         "The earlier agent prefers A as a destination but values the experience of changing. The later agent prefers B even with a free route back."),
        ("The same preference twice", replace(x,before=1,journey=0),
         "Both agents rank B above A. The two answers alone cannot establish a change of preference."),
        ("A costly return", replace(x,after=-1,cost=3),
         "Restoring A is attractive before costs. Remove the return cost and the refusal disappears in this model."),
        ("An unavailable route", replace(x,return_available=False),
         "The agent says no to a hypothetical offer. A real option was absent."),
        ("Pressure at entry", replace(x,free_entry=False),
         "The later preference supplies no evidence that the earlier decision was free."),
        ("Pressure at review", replace(x,free_review=False),
         "The later answer was given under pressure. Respect refusal even while the interpretation is unresolved.")
    ]
    return [dict(label=label, note=note, before=w.before, after=w.after, value=w.journey,
                 cost=w.cost, entry=w.before+w.journey, decline=w.after+w.cost,
                 qualifies=w.qualifies, strong=w.strong) for label,w,note in cases]


def plans():
    out = {}
    for cap, mode, slots in product(range(9), OUTAGES, range(5)):
        items = []
        options = frontier(cap, mode, permitted=ALL, slots=slots)
        for keep, plan in sorted(options.items(), key=lambda kv: sorted(kv[0])):
            variants = []
            for i in (None, *range(4)):
                p = plan if i is None else plan.erase(frozenset({i}))
                variants.append(dict(copies=[[s in c for s in SITES] for c in p.copies],
                                     menu=p.menu(mode), cost=p.cost))
            items.append(dict(label=" + ".join(str(i+1) for i in sorted(keep)) or "No records",
                              variants=variants))
        out[f"{cap}/{mode}/{slots}"] = items
    return out


def reviews():
    now = Scope("studio", "origin", "3")
    clear = Agency(True, True, True, True, True)
    yes = Request("A", now, "yes")
    scenarios = [
        ("Decline for now", [replace(yes,reply="no")], clear, True),
        ("Request a review", [yes], clear, True),
        ("Withdraw after asking", [yes, replace(yes,reply="withdraw")], clear, True),
        ("Only an earlier request", [replace(yes,scope=Scope("studio","origin","1"))], clear, True),
        ("A partner requests it", [replace(yes,actor="B")], clear, True),
        ("Practical feasibility unknown", [yes], clear, None),
        ("Lost ability to refuse", [yes], replace(clear,refusal_available=False), True)]
    return [dict(label=label, outcomes=[review("A",now,rs,agency,recoverable=ready,feasible=f)
                                       for ready in (False,True)]) for label,rs,agency,f in scenarios]


def render():
    here = Path(__file__).parent
    template = (here/"sovereignty_lab.html").read_text(encoding="utf-8")
    style = (here/"attachment_lab.html").read_text(encoding="utf-8").split("<style>")[1].split("</style>")[0]
    data = dict(stories=stories(), plans=plans(), reviews=reviews(), fields=VERSIONS,
                count=infer(entry_yes=True, return_no=True)["compatible"])
    return template.replace("/*SHARED*/", style).replace("/*DATA*/null", json.dumps(data))


if __name__ == "__main__":
    print(render())
