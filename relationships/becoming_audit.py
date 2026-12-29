"""Finite design controls. Frequencies describe a grid, not a population."""
from itertools import product
import json

from .becoming import Studio, comparison
from .choice import Scope, Signal
from .disclosure import (Finding, Payoff, Source, Topic, agenda, best_replies,
                         equilibria, exam, route)


def game_rows():
    p = exam()["game"]
    return [Payoff(v,c,g,p["harm_if_misled"])
            for v,c,g in product(p["values"],p["costs"],p["net_false_payoffs"])]


def games():
    p = exam()["game"]
    rows = game_rows()
    cases = list(product(rows, repeat=2))
    truthful = [(a,b) for a,b in cases if ("truth","truth") in equilibria(a,b,"direct")]
    low = [(a,b) for a,b in truthful if max(a.cost,b.cost) <= p["cost_cap"]]
    n = p["belief_denominator"]
    beliefs = [(t,q,n-t-q) for t in range(n+1) for q in range(n+1-t)]
    return {"pairs":len(cases), "truth_nash":len(truthful), "also_low_cost":len(low),
            "also_robust":sum(a.robust() and b.robust() for a,b in low),
            "also_strict_silence":sum(a.cost>0 and b.cost>0 for a,b in truthful),
            "one_side":len(rows), "beliefs_per_mode":len(beliefs),
            "bluff_only_best":{mode:sum(best_replies(g,mode,w)==("false",)
                for g,w in product(rows,beliefs)) for mode in p["modes"]}}


def discovery():
    """Each case has one mutually invited, decisive topic. No answer enters ranking."""
    p = exam()["discovery"]
    names, slots = p["topics"],p["attention_slots"]
    result = {}
    for tag, score in (("underestimated",0),("calibrated",2),("tied",1)):
        result[tag] = {}
        for direction in p["directions"]:
            found = 0
            finding = Finding(direction)
            expected = {Finding.FIT: "consider-separate-invitation",
                        Finding.CONFLICT: "stop-this-step"}[finding]
            for key in names:
                # In the calibrated case A notices the topic's importance.
                relevance = (1, 1) if tag == "tied" else (score, 0)
                topics = [Topic(k, relevance if k == key else (1, 1), (True, True))
                          for k in names]
                selected = key in agenda(topics, slots)
                scope = Scope("project", key, "1")
                signals = tuple(Signal(scope, a, b, "yes", True, True, False)
                                for a,b in (("A","B"), ("B","A"))) if selected else ()
                outcome = route(scope, "A", "B", signals,
                                Source.VOLUNTARY if selected else Source.PRIVATE, finding)
                if outcome != (expected if selected else "unresolved"):
                    raise AssertionError((key, direction, outcome))
                found += selected
            result[tag][direction] = {"invited_in_time":found, "missed":len(names)-found}
    return result


def studios():
    p = exam()["geometry"]
    return [Studio(*row) for row in product(p["rounds"],p["solo_learning_costs"],
            p["exchange_costs"],p["retention"],p["retention"])]


def report():
    rows = [comparison(s) for s in studios()]
    return {"games":games(), "discovery":discovery(),
            "studio":{"cases":len(rows), "ahead_of_solo":sum(r["additional_goal_both"] for r in rows),
                      "ahead_of_stronger_controls":sum(r["joint_novelty_both"] for r in rows)}}


if __name__ == "__main__":
    print(json.dumps(report(),indent=2))
