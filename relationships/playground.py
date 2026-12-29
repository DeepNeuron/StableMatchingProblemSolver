"""Compile an offline interactive notebook from synthetic engine outputs."""
from itertools import permutations, product
import json
from pathlib import Path

from .choice import Scope, Signal, pair_status, solve
from .dialogue import review, Round
from .observatory import check_in, fingerprint

SCENARIOS = [
    ("Marriage", "Ash", "Sky", "Talk about moving cities", "Agree to move"),
    ("Romance", "River", "Jules", "Meet for coffee", "Plan a second date"),
    ("Friendship", "Kit", "Lou", "Take a walk", "Join a weekly group"),
    ("Collaboration", "Ari", "Nova · AI", "Review a draft", "Publish the draft"),
    ("Professional", "Sam", "Lee", "Discuss a role", "Accept an offer"),
    ("Agent peers", "Iris · AI", "Sol · AI", "Compare evidence", "Share a workspace"),
]


def make_case(case):
    context, a, b, step, other = case
    scope = Scope(context, step, "1")
    rows = {}
    for left, right, conditions in product(("yes", "pause", "no", "unknown", "exit"),
                                           ("yes", "pause", "no", "unknown", "exit"),
                                           ("clear", "pressure", "unknown")):
        exits = tuple(actor for actor, vote in ((a, left), (b, right)) if vote == "exit")
        signals = tuple(Signal(scope, x, y, vote, True, True,
                               {"clear": False, "pressure": True, "unknown": None}[conditions])
                        for x, y, vote in ((a, b, left), (b, a, right)) if vote != "exit")
        turn = Round("1", (step, other), signals, exits)
        result = review(context, a, b, [turn])["1"]
        rows["/".join([left, right, conditions])] = ("ended" if exits else
            "mutual-interest" if result["options"] else pair_status(scope, a, b, signals))
    return [*case, rows]


def circles():
    people = ("Ada", "Bo", "Cy")
    scope = Scope("friendship", "walk", "1")
    votes = [Signal(scope, a, b, "yes", True, True, False) for a, b in permutations(people, 2)]
    rows = {}
    for bits in product(range(2), repeat=3):
        rankings = {name: [people[(i+1)%3], people[(i+2)%3]][::1-2*bits[i]]
                    for i, name in enumerate(people)}
        out = solve(scope, rankings, dict.fromkeys(people, 1), votes, explain=True)
        rows["".join(map(str, bits))] = {"rankings": rankings, "stable": out.stable,
                                        "witnesses": out.witnesses}
    return rows


def render():
    data = {"cases": [make_case(case) for case in SCENARIOS], "circles": circles()}
    scope = Scope("collaboration", "review", "1")
    data["readings"] = {}
    for level in ("impaired", "supported", "unknown"):
        r = check_in(scope, "Nova", "Ari", {"Ari":{"refusal":"supported"},
                     "Reviewer":{"refusal":level}}, consent=True, self_report="positive")
        data["readings"][level] = r["observer_dependence"]["refusal"]["fraction"]
    data["fingerprints"] = {}
    for v in ("observed", "absent", None):
        trace = fingerprint({"boundaries":["observed", "absent", v]}, consent=True)
        data["fingerprints"][v or "unknown"] = trace["comparisons"]["boundaries.after_release"]
    template = Path(__file__).with_name("playground.html").read_text(encoding="utf-8")
    return template.replace("/*DATA*/null", json.dumps(data, ensure_ascii=False).replace("<", r"\u003c"))


if __name__ == "__main__":
    print(render())
