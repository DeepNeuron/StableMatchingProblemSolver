"""Exact controls, including an unrestricted decoder of pooled observations."""
from collections import Counter, defaultdict
from itertools import combinations, product
import json

from .choice import Signal
from .emergence import (Bench, Design, Limits, Participant, PORTS, allowed, exam, exchange,
                        feasible, fit, group_for, partitions, plan, priors, tables, transfer)
from .recovery import Agency

# Declared synthetic conditions. None are inferred from performance.
CLEAR = Agency(True, True, True, True, True)


def signals(design, round_id="1"):
    return tuple(Signal(design.scope(round_id,"A","B",retention=keep),a,b,"yes",True,True,False)
                 for keep in (False,True) for a,b in (("A","B"),("B","A")))


def blind_success(ports, xs):
    """Count optimal exact vector guesses, grouped by all available information.

    This oracle knows the challenge family, selected port, local reading and
    every pooled reading on the indicated fixed subset. It may guess any vector.
    """
    classes = defaultdict(Counter)
    for p, t in product(priors(), tables()):
        evidence = (p, tuple(t[i] for i in ports))
        truth = tuple(p.one + (x-1)*(p.one-t[p.port]) for x in xs)
        classes[evidence][truth] += 1
    return sum(max(c.values()) for c in classes.values())


def pooled(xs):
    # After fixed probing the two evidence classes factor because the two
    # (prior, complementary table) pairs vary independently in the full grid.
    results = {s:blind_success(s,xs) for n in range(5) for s in combinations(PORTS,n)}
    costs = {}
    for left,right in product(results,repeat=2):
        count = results[left]*results[right]
        k = len(left) + len(right)
        costs[k] = max(costs.get(k,0), count)
    return costs


def disclosure():
    p = exam()["sovereignty"]
    spaces = (p["minimum_indistinguishable_ports"],p["maximum_probes_per_direction"],
              p["maximum_disclosed_readings_per_teacher"])
    counts = Counter()
    for k,q,d in product(*spaces):
        learner, teacher = Limits(k,4,4), Limits(1,q,d)
        options = [s for s in partitions() if allowed(s,learner,teacher)]
        if bool(options) != feasible(len(PORTS),k,q,d):
            raise AssertionError((k,q,d))
        if options:
            counts["feasible"] += 1
        elif k <= min(q,d):
            counts["partition_gap"] += 1
        else:
            counts["limits_conflict"] += 1
    return dict(counts)


def calibration():
    xs = exam()["unseen_inputs"]
    limit = Limits(1,1,1)
    design = Design(plan(limit,limit),plan(limit,limit))
    yes = signals(design)
    counts = Counter()
    for a,b,ta,tb in product(priors(), priors(), tables(), tables()):
        x,y = Bench(ta),Bench(tb)
        r = exchange(Participant("A",a,limit,CLEAR),Participant("B",b,limit,CLEAR),
                     x,y,design,"1",yes)
        if r.models is None or x.probes != [b.port] or y.probes != [a.port]:
            raise AssertionError((r.status,x.probes,y.probes))
        x.disconnect()
        y.disconnect()
        ma,mb = r.models
        counts["worlds"] += 1
        counts["both_after_exit"] += (transfer(ma,a,tb[a.port],xs)
                                      and transfer(mb,b,ta[b.port],xs))
        counts["predictions"] += 2*len(xs)
        # Informed pool receives both requests before allocating its two probes.
        # Compute directly from measured differences, without fitting via exchange.
        za = Bench(tb).measure((a.port,))[a.port]
        zb = Bench(ta).measure((b.port,))[b.port]
        ac,bc = a.one,b.one
        matched = True
        for x_test in xs:
            ac += a.one-za
            bc += b.one-zb
            step = x_test - 1
            matched &= (ac == a.one + step*(a.one-tb[a.port]) and
                        bc == b.one + step*(b.one-ta[b.port]))
        counts["informed_pool"] += matched

        # The same information is available from independent replacement benches.
        substitute_a = fit(a,Bench(tb).measure((a.port,)))
        substitute_b = fit(b,Bench(ta).measure((b.port,)))
        counts["substitutes"] += (transfer(substitute_a,a,tb[a.port],xs)
                                  and transfer(substitute_b,b,ta[b.port],xs))
    return dict(counts)


def subsets():
    """Audit what the group reply determines by grouping all compatible tables."""
    checked = 0
    for partition in partitions():
        for port in PORTS:
            group = group_for(partition,port)
            observations = defaultdict(list)
            for t in tables():
                observations[tuple(t[i] for i in group)].append(t)
            for compatible in observations.values():
                known = {i for i in PORTS if len({t[i] for t in compatible}) == 1}
                if known != set(group):
                    raise AssertionError((group,known))
                checked += 1
    return checked


def report():
    return dict(exchange=calibration(), best_fixed_pool=pooled(exam()["unseen_inputs"]),
                budgets=disclosure(), reply_classes=subsets())


if __name__ == "__main__":
    print(json.dumps(report(), indent=2))
