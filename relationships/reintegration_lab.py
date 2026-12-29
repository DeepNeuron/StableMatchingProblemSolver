"""Render an offline lab from the Python models. No personal or live observations."""
import json
from pathlib import Path

from .reintegration import (Candidate, MENUS, NONE, OLD, OUTCOMES, assess, closest,
                            cuts, edges, exam, learn, recover, reversals)
from .reintegration_routes import path


def decisions():
    # Each action is tried once in the middle period. At review the agent
    # endorses two comparisons that leave two legal positions for the craft.
    rules = (1,0,2,0)
    w = learn(((2,4),(1,0),(3,3),(0,1)), rules, rules)
    integrated = recover(w,2)
    cases = [
        ("Before the change", Candidate(OUTCOMES,OLD,OLD,NONE),
         "The old model predicts shared authorship from co-design. The new craft is still unknown."),
        ("During the change", Candidate((4,3,2,1,0),w.facts,w.facts,w.lessons),
         "Ari tries each action. Publishing now teaches a craft, the outcome Ari values most during this period."),
        ("Reintegrated", integrated,
         "Ari recovers all six old comparisons. Rehearsing now leads to shared authorship. Ari acts on that discovery."),
        ("Archive only", Candidate(integrated.order,w.facts,OLD,w.lessons),
         "Ari recalls every revised prediction but acts on the old model. All old choices return, yet the new knowledge is idle.")
    ]
    rows = []
    for label, c, note in cases:
        r = assess(w,c)
        rows.append(dict(label=label, note=note, predictions=c.apply, order=c.order,
                         recall=r["recall"], use=r["use"], values=r["values"],
                         exact=r["exact"], changed=len(r["changed_menus"]),
                         choices=[c.choose(menu) for menu in MENUS]))
    return rows


def comparisons():
    # Same remembered suggestions through every case, different current endorsements.
    rows = []
    for first, second in ((False,False),(True,False),(False,True),(True,True)):
        rules = (2 if first else 0, 0, 0, 1 if second else 0)
        positions = cuts(edges(rules))
        distance, order = closest(rules)
        rows.append(dict(positions=positions, distance=distance, order=order,
                         reversed=reversals(order)))
    return rows


def routes():
    rows = []
    for name, graph in (("Independent controls", {(2,3),(2,0),(0,3)}),
                        ("Reset required", {(2,1),(1,0),(0,3)}),
                        ("Locked together", {(2,0),(0,2)})):
        rows.append(dict(name=name, links=sorted(graph),
                         paths=[path(frozenset(graph),continuous=v) for v in (False,True)]))
    return rows


def render():
    p = exam()
    here = Path(__file__).parent
    style = (here/"attachment_lab.html").read_text(encoding="utf-8").split("<style>")[1].split("</style>")[0]
    template = (here/"reintegration_lab.html").read_text(encoding="utf-8")
    data = dict(outcomes=p["former"]+[p["new_outcome"]], actions=p["actions"],
                menus=MENUS, stories=decisions(), geometry=comparisons(), routes=routes())
    return template.replace("/*SHARED*/",style).replace("/*DATA*/null",json.dumps(data))


if __name__ == "__main__":
    print(render())
