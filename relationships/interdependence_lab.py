"""Build the standalone lab from exact, synthetic Python trajectories."""
from dataclasses import replace
from fractions import Fraction
import json
from pathlib import Path

from .interdependence import Side, Split, bounded, exam, minimum_budget, replay
from .recovery import Agency, Response, bounded_response, evaluate


def economic_cases():
    n = exam()["replay_rounds"]
    s = Split(1, 1, 1)
    clean, drag = Side(4, 0), Side(4, 1)
    cases = [
        ("Shared skills travel", clean, clean, [s]*n,
         "Each learns something they keep. The practical barrier halves each round. The growing premium eventually dominates the total loss."),
        ("A lasting dependency", drag, drag, [s]*n,
         "Each joint project adds friction. Both barriers keep falling toward one unit. Neither approaches zero."),
        ("One person loses ground", clean, Side(1, 3), [s]*n,
         "In round one the sum falls from five to four. B’s barrier doubles. The pair average would conceal it."),
        ("Support disappears", drag, drag, [s]*4 + [Split(3,0,0)]*(n-4),
         "The first four rounds match A lasting dependency. From round five all effort goes into the project. Both barriers reverse."),
        ("Growth with a ceiling", None, None, [],
         "A separate diminishing-returns model. The premium climbs toward three. Even the total loss keeps falling toward three.")
    ]
    rows = []
    for label, a, b, policy, note in cases:
        path = (replay(a, b, 3, policy) if policy else
                [(bounded(t), bounded(t)) for t in range(n+1)])
        series = [[float(x.premium), float(x.barrier), float(y.barrier),
                   float(x.loss), float(y.loss)] for x,y in path]
        rows.append(dict(label=label, series=series, note=note,
                         minimum=minimum_budget(a,b) if a else None))
    return rows


def recovery_cases():
    n = exam("recovery")["ticks"]
    before = Response(2,2,4)
    after = Response(3,3,2)
    muted = Response(3,6,2,Fraction(1,2))
    ok = Agency(True, True, True, True, True)
    cases = [
        ("Faster recovery", after, after, ok,
         "A stronger initial response decays faster. Total disruption falls from eight to six and the modeled gain travels with the person."),
        ("A muted report", muted, muted, ok,
         "The report matches Faster recovery at every tick. Underlying disruption is twice as large. Reports alone cannot distinguish these worlds."),
        ("Dependent on a partner", after, before, ok,
         "The benefit disappears without partner-controlled support. Continued access and a freely chosen relationship are separate questions."),
        ("Warnings suppressed", after, after, replace(ok, warning_preserved=False),
         "The curve looks good but the individual loses access to a warning signal. The agency check fails."),
        ("Depth blunted", Response(1,1,2), Response(1,1,2), ok,
         "A smaller shock accompanied by reduced depth fails the stated goal."),
        ("Authorship unknown", after, after, replace(ok, authorship=None),
         "It is unclear whose goal the change serves. The conclusion stays open.")
    ]
    notes = {"independent-improvement":"Improvement survives",
             "support-dependent":"Support-dependent",
             "agency-compromised":"Agency check failed",
             "no-joint-improvement":"Combined goal missed", "unresolved":"Unresolved"}
    rows = []
    for label, x, independent, agency, note in cases:
        variants = []
        for y in (x, independent):
            curves = [before.trace(n), y.trace(n), y.trace(n, reported=True)]
            variants.append(dict(depth=y.depth, peak=y.peak, area=y.area,
                                 series=[list(map(float, v)) for v in zip(*curves)]))
        rows.append(dict(label=label, variants=variants, note=note,
                         result=notes[evaluate(before,x,independent,agency)]))
    return rows


def render():
    here = Path(__file__).parent
    template = (here/"interdependence_lab.html").read_text(encoding="utf-8")
    style = (here/"attachment_lab.html").read_text(encoding="utf-8").split("<style>")[1].split("</style>")[0]
    frontier = []
    for t in range(9):
        r = bounded_response(t)
        frontier.append(list(map(float, (1+t, Fraction(4,2**t), r.depth, r.duration, r.area))))
    data = json.dumps(dict(economics=economic_cases(), recovery=recovery_cases(), frontier=frontier),
                      separators=(",", ":"))
    return template.replace("/*SHARED*/",style).replace("/*DATA*/null",data)


if __name__ == "__main__":
    print(render())
