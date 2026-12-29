"""Generate Mutual Choice VIII as one self-contained offline file."""
from dataclasses import replace
from itertools import product
import json
from pathlib import Path

from .emergence import (Bench, Design, Limits, Participant, Prior, after_exit, exam, exchange,
                        plan)
from .emergence_audit import CLEAR, calibration, pooled, signals


def experiments():
    # Ari and Noor each need an instrument in the other workshop.
    limits = Limits(1,1,1)
    a = Participant("A", Prior(1,3), limits, CLEAR)
    b = Participant("B", Prior(3,2), limits, CLEAR)
    design = Design(plan(limits,limits),plan(limits,limits))
    cases = [
        ("Reciprocal teaching", "both",
         "Both can predict independently. Each retains the old observation and one reading from the other workshop."),
        ("Only Ari learns", "one",
         "An asymmetric retention failure leaves only Ari able to solve the new cases. A gain for one cannot establish reciprocity."),
        ("Live assistance only", "live",
         "Both had access to live help. Neither kept a working model, so both lose the ability when the connection closes."),
        ("Noor declines retention", "veto",
         "Permission to measure did not include permission to keep the selected reading. Neither bench was opened."),
        ("Ari loses control", "control",
         "Both models still work. Ari no longer controls their use. The agency requirement fails."),
        ("Unknown freedom to exit", "unknown",
         "The predictions work but the evidence about Noor’s exit is incomplete. The sovereignty claim stays unresolved.")
    ]
    result = []
    for title,mode,note in cases:
        x,y = Bench((1,0,1,0)),Bench((0,1,0,1))
        entries = signals(design)
        if mode == "veto":
            entries += (replace(entries[-1],choice="no"),)
        r = exchange(a,b,x,y,design,"1",entries)
        x.disconnect()
        y.disconnect()
        if mode in ("one","live"):
            r = replace(r,models=(r.models[0] if mode=="one" else None,None))
        pa = replace(CLEAR,participant_control=False) if mode=="control" else CLEAR
        pb = replace(CLEAR,exit_available=None) if mode=="unknown" else CLEAR
        status = after_exit(r,a,b,1,0,pa,pb)
        models = r.models or (None,None)
        curves = [[m.predict(t) for t in range(6)] if m else None for m in models]
        result.append(dict(label=title,note=note,curves=curves,probes=len(x.probes)+len(y.probes),
                           status=status))
    return result


def groups():
    rows = {}
    for k,q,d in product(range(1,5), repeat=3):
        limit = Limits(k,q,d)
        layout = plan(limit,limit)
        rows[f"{k}/{q}/{d}"] = layout
    return rows


def render():
    here = Path(__file__).parent
    style = (here/"attachment_lab.html").read_text(encoding="utf-8").split("<style>")[1].split("</style>")[0]
    template = (here/"emergence_lab.html").read_text(encoding="utf-8")
    data = dict(cases=experiments(),groups=groups(),scores=calibration(),fixed=pooled(exam()["unseen_inputs"]))
    return template.replace("/*SHARED*/",style).replace("/*DATA*/null",json.dumps(data))


if __name__ == "__main__":
    print(render())
