"""Render an offline explorer from the actual finite models."""
from dataclasses import asdict, replace
import json
from pathlib import Path

from .coupling import exam, gaps, meta, phase, refine, substitute
from .coupling_audit import fixture
from .interchange import join, repair, bridge, local_types


def example(rule, group):
    frame,packets,signals = fixture(rule)
    result = join(frame,packets,signals)
    layers = refine(rule)
    attempts = repair(result,"A","B")
    return dict(layers=layers, gap=gaps(rule), peers=len(group),
                attempts=[dict(**asdict(answer),word=word) for answer,word in attempts])


def render():
    exam()
    here = Path(__file__).parent
    style = (here/"attachment_lab.html").read_text(encoding="utf-8").split("<style>")[1].split("</style>")[0]
    template = (here/"coupling_lab.html").read_text(encoding="utf-8")
    groups = meta(3)
    cases = {sum(c<<x for x,c in enumerate(rule)):example(rule,group)
             for group in groups.values() for rule in group}
    frame,packets,signals = fixture((0,)+(1,)*7)
    reading = join(frame,packets,signals)
    x,a = local_types(reading,"A")
    y,b = local_types(reading,"B")
    partial = bridge(a[-1],b[-1],tuple((i,y.index(s)) for i,s in enumerate(x[:-1])))
    refusal = join(frame,packets,signals+(replace(signals[0],choice="withdraw"),))
    data = dict(cases=cases, total=len(groups), partial=partial.status, refusal=refusal.status,
                controls={n:dict(**substitute(n),rule=phase(n)) for n in range(2,7)})
    return template.replace("/*SHARED*/",style).replace("/*DATA*/null",json.dumps(data,separators=(",",":")))


if __name__ == "__main__":
    print(render())
