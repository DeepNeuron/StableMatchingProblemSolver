"""Reproduce the frozen IX design with an independent marginal counter."""
from collections import Counter, defaultdict
from itertools import permutations, product
import json

from .choice import Signal
from .coupling import (discriminate, counts, exam, gaps, instrument, meta, panel,
                       phase, refine, rules, size, substitute)
from .interchange import Frame, Packet, bridge, join, local_types


def fixture(rule, names=None):
    n = size(rule)
    people = names if names is not None else tuple("ABCDEF"[:n])
    frame = Frame(people, tuple((p+"0",p+"1") for p in people), "one", "panel")
    signals = tuple(Signal(frame.scope(),a,b,"yes",True,True,False)
                    for a,b in permutations(people,2))
    packets = []
    for i,p in enumerate(people):
        rows = tuple((f"take-{(3*x+1)%len(rule)}",frame.alphabet[i][(x>>i)&1],cue)
                     for x,cue in enumerate(rule))
        packet = Packet(frame.scope(),p,rows[i:]+rows[:i])
        packets.append(Packet.decode(packet.encode()))
    return frame,tuple(packets),signals


def translation_demo(rule):
    frame,packets,signals = fixture(rule)
    reading = join(frame,packets,signals)
    if reading.rule != rule or reading.evidence != packets:
        raise AssertionError("interchange changed the observations")
    x,a = local_types(reading,"A")
    y,b = local_types(reading,"B")
    anchors = tuple((i,y.index(state)) for i,state in enumerate(x))
    return (bridge(a[0],b[-1],anchors), bridge(a[-1],b[-1],anchors),
            bridge(a[-1],b[-1],anchors[:-1]), join(frame,packets,signals[:-1]))


def direct(n):
    # Independent of mask counting and its pruning. Sum both completions
    # of each partial setting directly, keeping every table in the comparison.
    buckets = defaultdict(list)
    edges = [(x,x+(1<<i)) for i in range(n) for x in range(1<<n) if not (x>>i)&1]
    for code,values in enumerate(rules(n)):
        rule = values[::-1]
        buckets[bytes(rule[x]+rule[y] for x,y in edges)].append(code)
    return tuple(sorted(r for group in buckets.values() if len(group)>1 for r in group))


def observer(n):
    result = panel(n)
    pair = tuple(sorted(sum(v<<x for x,v in enumerate(phase(n,b))) for b in (0,1)))
    if direct(n) != pair or result["unresolved_before_full"] != pair:
        raise AssertionError("unexpected top-order collision")
    view = counts(phase(n),n-1)
    first = discriminate(n,n-1,view)
    x = first["probe"]
    if first["remaining"]!=2 or first["worst_remaining"]!=1 or any(
            discriminate(n,n-1,view,((x,b),))["remaining"]!=1 for b in (0,1)):
        raise AssertionError("probe failed")
    return dict(**result, chosen_probe=x)


def transfer(n):
    trials = static_errors = 0
    words = []
    for length in range(n+1,2*n+1):
        for word in product(range(n),repeat=length):
            delta = 0
            for a in word:
                delta ^= 1<<a
            words.append((word,delta))
    for rule in rules(n):
        model = instrument(rule)
        for x,cue in enumerate(rule):
            for word,delta in words:
                truth = rule[x^delta]
                if model.predict(x,word) != truth:
                    raise AssertionError((rule,x,word))
                trials += 1
                static_errors += cue != truth
    histogram = Counter(map(len,meta(n).values()))
    return dict(transfers=trials, errors=0, static_errors=static_errors,
                meta_classes=sum(histogram.values()), by_class_size=dict(histogram))


def audit():
    design = exam()
    observers = {n:observer(n) for n in design["observer_panel"]["sizes"]}
    controls = {}
    for n in design["substitution"]["sizes"]:
        r = substitute(n)
        replacement = join(*fixture(phase(n),tuple("UVWXYZ"[:n])))
        if not (r["same_proper_views"] and r["aligned_matches"] and r["shifted_is_rival"]
                and r["anchor"]==(0,1) and r["passive_events"]==1<<n
                and r["intervention_disagreements"]==n*(1<<n)
                and replacement.rule==phase(n)):
            raise AssertionError(r)
        controls[n] = r
    concepts = {n:transfer(n) for n in design["concepts"]["sizes"]}
    example = (0,)+(1,)*7
    statuses = [v.status for v in translation_demo(example)]
    if statuses != ["loss","exact","unresolved","unresolved"]:
        raise AssertionError(statuses)
    return dict(observers=observers, substitution=controls, concepts=concepts,
                types=[len(set(layer)) for layer in refine(example)],
                gaps=gaps(example), translations=statuses)


if __name__ == "__main__":
    print(json.dumps(audit(),indent=2))
