"""Generate an offline lab from the history panel, option tests and forecast runs."""
from dataclasses import replace
from itertools import product
import json
from pathlib import Path

from .desire import Growth, observe, reciprocal
from .forecast import run
from .oracle import scores


def render():
    histories = {}
    for flag, without in product((None,True,False), (None,-1,0,1)):
        histories[f"{flag}/{without}"] = observe(initial=-1,current=1,exposed=flag,without=without)
    win = Growth("goal",frozenset({"old"}),frozenset({"old","goal"}),True,True,True,True,True)
    rows = [win,replace(win,retained=win.solo),replace(win,refusal=False),
            replace(win,retained=None),replace(win,solo=win.retained)]
    outcomes = {f"{i}/{j}":[a.result(),b.result(),reciprocal(a,b)]
                for i,a in enumerate(rows) for j,b in enumerate(rows)}
    report = run()["holdouts"]
    samples = {k:{m:round(r["brier"],5) for m,r in v["scores"].items()} for k,v in report.items()}
    data = dict(histories=histories, outcomes=outcomes, samples=samples, exact=scores())
    here = Path(__file__).parent
    template = (here / "desire_lab.html").read_text(encoding="utf-8")
    style = (here / "attachment_lab.html").read_text(encoding="utf-8").split("<style>")[1].split("</style>")[0]
    return template.replace("/*SHARED*/",style).replace("/*DATA*/null",json.dumps(data))


if __name__ == "__main__":
    print(render())
