"""Generate the offline Mutual Choice IV playground."""
from itertools import product
import json
from pathlib import Path

from .becoming import Studio, comparison
from .choice import Scope, Signal
from .disclosure import Finding, Payoff, Perspective, Source, Topic, agenda, audit, route


def games():
    clear = Payoff(6,1,1)
    easy = Perspective(clear,clear,1,(10,0,0))
    rows = {}
    for i,(actual,felt) in enumerate(((clear,clear), (Payoff(6,4,1),clear),
            (clear,Payoff(6,4,1)),(Payoff(6,1,4),Payoff(6,1,4)),
            (Payoff(6,0,7),Payoff(6,0,7)))):
        for j,weights in enumerate(((10,0,0),(1,9,0),(5,0,5),(0,10,0))):
            for mode in ("direct","conditional"):
                b = Perspective(actual,felt,1,weights)
                r = audit(easy,b,mode)
                bside = r["sides"][1]
                rows[f"{i}/{j}/{mode}"] = dict(cost=r["low_cost_both"],
                    eq=r["truth_equilibrium_both"],robust=r["no_bluff_all_mixtures"],
                    gap=str(felt.worst_bluff()[0]),
                    replies=bside["felt_best_replies"],
                    values=[actual.cost,felt.cost,actual.false_gain],
                    totals=[sum(x*w for x,w in zip(row,weights))/10 for row in felt.matrix(mode)])
    return rows


def topics():
    rows = {}
    scope = Scope("project","learning goals","1")
    agreed = tuple(Signal(scope,a,b,"yes",True,True,False) for a,b in (("A","B"),("B","A")))
    for priority,answer in product(("low","high","pass","accident"),("fit","conflict")):
        key = "learning goals"
        cards = [Topic(k,(1,1),(True,True)) for k in ("working hours","location")]
        cards.append(Topic(key,(2 if priority=="high" else 0,0),(True,priority!="pass")))
        discussion = agenda(cards,2)
        source = (Source.INCIDENTAL if priority=="accident" else
                  Source.VOLUNTARY if key in discussion else Source.PRIVATE)
        finding = Finding.FIT if answer=="fit" else Finding.CONFLICT
        status = route(scope,"A","B",agreed if source is Source.VOLUNTARY else (),source,finding)
        rows[priority+"/"+answer] = [discussion,status]
    return rows


def render():
    here = Path(__file__).parent
    template = (here/"becoming_lab.html").read_text(encoding="utf-8")
    style = (here/"attachment_lab.html").read_text(encoding="utf-8").split("<style>")[1].split("</style>")[0]
    studios = {}
    for t,c,e,k in product(range(1,6),range(1,7),range(1,4),range(2)):
        r = comparison(Studio(t,c,e,True,bool(k)))
        studios[f"{t}/{c}/{e}/{k}"] = [r["solo"][0],r["pooled"],r["double_time"][0],
                                        *r["after"],r["joint_novelty_both"]]
    data = json.dumps(dict(games=games(),topics=topics(),studios=studios),separators=(",",":"))
    return template.replace("/*SHARED*/",style).replace("/*DATA*/null",data)


if __name__ == "__main__":
    print(render())
