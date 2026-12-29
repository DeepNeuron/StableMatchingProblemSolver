"""Generate a standalone teaching example using the frozen panel and §17 review."""
from itertools import product
import json
from pathlib import Path

from .attachment import assess, protocol
from .continuity import Snapshot, Substitute, review_exit
from .dialogue import Round


def readings():
    # All partial observations of the fixed (1,1) total-cost collision.
    results = {}
    keys = protocol()["channels"]
    for selections in product((0,1), repeat=5):
        for kind, value in (("dependency",1), ("penalty",0)):
            row = (1, value, 1, value, bool(value))
            evidence = {k:v for k,v,seen in zip(keys,row,selections) if seen}
            results[kind+"".join(map(str,selections))] = assess(evidence)
    return results


def continuity():
    rows = {}
    for substitute, offer, risk, charged in product(Substitute, (False,True), (False,True), range(7)):
        s = Snapshot(tick=100, capacity=10, protected=2, reserve=3, minimum=2,
                     history=(1,)*99, outstanding=charged, imminent_catastrophe=True,
                     feasible=True, substitute=substitute, risk_cleared=risk, offered=offer,
                     commitment=True, causal_review=False)
        pair = review_exit("collaboration", "A", "B", [Round("1", (), exits=("B",))], s)
        r = pair["continuity"]
        key = f"{substitute.name}/{int(offer)}/{int(risk)}/{charged}"
        rows[key] = [pair["personal"]["1"]["state"], r.last_provider, r.route,
                     r.available, r.candidate_units, r.commitment_review]
    return rows


def render():
    template = Path(__file__).with_name("attachment_lab.html").read_text(encoding="utf-8")
    data = json.dumps({"evidence": readings(), "support": continuity()}, separators=(",",":"))
    return template.replace("/*DATA*/null", data.replace("<", r"\u003c"))


if __name__ == "__main__":
    print(render())
