from collections import Counter, defaultdict
from dataclasses import replace
from functools import lru_cache
from itertools import product
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch

from relationships.dialogue import Round, review
from relationships.emergence import (Bench, Design, Limits, Participant, Prior, PORTS,
    after_exit, exam, exchange, feasible, fit, group_for, partitions, plan, priors, tables, transfer)
from relationships.emergence_audit import CLEAR, report, signals


SINGLE = ((0,), (1,), (2,), (3,))
PAIRS = ((0,1), (2,3))
D = Design(SINGLE,SINGLE)
LIMIT = Limits(1,1,1)
TA, TB = (1,0,1,0), (0,1,0,1)
A = Participant("A", Prior(1,3), LIMIT, CLEAR)
B = Participant("B", Prior(3,2), LIMIT, CLEAR)


def run_exchange(a=A,b=B,d=D,yes=None):
    x,y = Bench(TA),Bench(TB)
    result = exchange(a,b,x,y,d,"1",signals(d) if yes is None else yes)
    x.disconnect()
    y.disconnect()
    return result, x, y


class EmergenceTests(TestCase):
    def test_frozen_design(self):
        r = report()
        self.assertEqual(r["exchange"], {"worlds":16384, "both_after_exit":16384,
            "informed_pool":16384, "substitutes":16384, "predictions":131072})
        self.assertEqual(r["best_fixed_pool"][2], 6400)
        self.assertEqual(r["best_fixed_pool"][8], 16384)
        self.assertEqual(r["budgets"], {"feasible":27,"partition_gap":3,"limits_conflict":34})
        self.assertEqual(r["reply_classes"], 296)
        with patch.object(Path,"read_bytes",return_value=b"{}"):
            with self.assertRaisesRegex(ValueError,"pin mismatch"):
                exam()

    def test_both_sides_needed(self):
        for p in priors():
            # Even full access to the learner's own bench cannot tell these apart.
            zero, one = fit(p,{p.port:0}), fit(p,{p.port:1})
            self.assertEqual(zero.predict(1),one.predict(1))
            self.assertNotEqual(zero.predict(2),one.predict(2))
            for v in (0,1):
                # The teacher sees the same port and measurement for different local priors.
                answers = {fit(Prior(p.port,x),{p.port:v}).predict(2) for x in (2,3)}
                self.assertEqual(len(answers),2)

    def test_fixed_pool_joint_oracle(self):
        # Independent joint enumeration, without multiplying marginal counts.
        for left in range(3):
            right = 2-left
            groups = defaultdict(Counter)
            for a,b,x,y in product(priors(),priors(),tables(),tables()):
                # At x=2 the target is one-to-one in the missing bit given the prior.
                groups[a,b,x[:left],y[:right]][2*a.one-y[a.port],2*b.one-x[b.port]] += 1
            self.assertEqual(sum(max(g.values()) for g in groups.values()), (6144,6400,6144)[left])

    def test_adaptive_minimum(self):
        # Try every next port and allow a different strategy on each result.
        @lru_cache(None)
        def cost(group, possible):
            if len({tuple(t[i] for i in group) for t in possible}) == 1:
                return 0
            costs = []
            for i in PORTS:
                children = [tuple(t for t in possible if t[i]==b) for b in (0,1)]
                if all(children):
                    costs.append(1+max(cost(group,s) for s in children))
            return min(costs)
        for group in {g for p in partitions() for g in p}:
            self.assertEqual(cost(group,tables()),len(group))

    def test_cut_live_relay_and_one_way(self):
        r,x,y = run_exchange()
        self.assertEqual((x.probes,y.probes),([3],[1]))
        self.assertEqual(after_exit(r,A,B,1,0,CLEAR,CLEAR),"both-independent-in-model")
        for m in r.models:
            self.assertEqual(set(vars(m)),{"intercept","slope"})
        def relay():
            return fit(A.prior,y.measure((1,))).predict(4)
        with self.assertRaises(RuntimeError):
            relay()
        for pair in ((r.models[0],None),(None,r.models[1])):
            one_way = replace(r,models=pair)
            self.assertEqual(after_exit(one_way,A,B,1,0,CLEAR,CLEAR),"incomplete-transfer")
        self.assertEqual(r.models[0].predict(4),9)
        self.assertEqual(r.models[1].predict(4),8)

    def test_retained_information(self):
        for p,t in product(priors(),tables()):
            m = fit(p,Bench(t).measure(PORTS))
            self.assertEqual(2*p.one - m.predict(2), t[p.port])
            # The final two parameters depend on no other instrument.
            for j in PORTS:
                changed = tuple(1-x if i==j else x for i,x in enumerate(t))
                self.assertEqual(fit(p,Bench(changed).measure(PORTS)) == m, j != p.port)

    def test_false_lesson_and_wrong_law(self):
        r,*_ = run_exchange()
        ma = r.models[0]
        other = fit(A.prior,{1:0})
        self.assertEqual(other.predict(1),ma.predict(1))
        self.assertFalse(transfer(other,A.prior,1,(2,3,4)))
        curved = lambda x: ma.predict(x)+x*(x-1)
        self.assertEqual([curved(i) for i in (0,1)],[1,3])
        self.assertTrue(all(curved(i)!=ma.predict(i) for i in exam()["unseen_inputs"]))

    def test_gap_and_all_layouts(self):
        self.assertEqual(len(set(partitions())),15)
        self.assertFalse(feasible(4,3,3,3))
        self.assertTrue(feasible(4,3,4,4))
        self.assertTrue(feasible(6,3,3,3))
        for parts in partitions():
            for p,t in product(priors(),tables()):
                answer = Bench(t).measure(group_for(parts,p.port))
                m = fit(p,answer)
                self.assertTrue(transfer(m,p,t[p.port],(2,3,4,5)))
                self.assertEqual(m,fit(p,{p.port:t[p.port]}))


class SovereigntyTests(TestCase):
    def assert_unused(self,**kwargs):
        r,x,y = run_exchange(**kwargs)
        self.assertIsNone(r.models)
        self.assertEqual((x.probes,y.probes),([],[]))

    def test_independent_limits(self):
        wide = Limits(2,1,1)
        generous = Limits(1,2,2)
        a,b = replace(A,limits=wide),replace(B,limits=generous)
        layout = Design(plan(wide,generous),plan(generous,wide))
        self.assertEqual(layout,Design(PAIRS,SINGLE))
        r,x,y = run_exchange(a,b,layout)
        self.assertEqual(r.status,"trained")
        self.assertEqual((x.probes,y.probes),([3],[0,1]))
        self.assert_unused(a=a,b=b,d=D)
        self.assert_unused(a=a,b=B,d=layout)
        self.assert_unused(a=a,b=b,d=layout,yes=signals(D))
        self.assert_unused(a=b,b=a,d=layout,yes=signals(layout))
        # A private port outside the oversized group cannot excuse that group.
        self.assert_unused(a=A,b=B,d=Design(((1,),(0,2,3)),SINGLE))

    def test_pressure_withdrawal_or_ambiguous_entry(self):
        yes = signals(D)
        self.assert_unused(yes=yes[:1])
        self.assert_unused(yes=yes[:2])  # sharing alone
        self.assert_unused(yes=yes[2:])  # retention alone
        self.assert_unused(yes=signals(D,"0"))
        for side in yes:
            for edit in (dict(pressure=True),dict(free_to_decline=None),
                         dict(choice="withdraw"),dict(choice="no"),dict(exit_available=False)):
                self.assert_unused(yes=yes+(replace(side,**edit),))
        for field in CLEAR.__dataclass_fields__:
            for bad in (False,None):
                self.assert_unused(a=replace(A,evidence=replace(CLEAR,**{field:bad})))
                self.assert_unused(b=replace(B,evidence=replace(CLEAR,**{field:bad})))

    def test_exit_and_current_agency(self):
        r,*_ = run_exchange()
        for actor in ("A","B"):
            closed = review("studio","A","B",[Round("2",(),exits=(actor,))])
            self.assertEqual(closed["2"]["state"],"ended")
            self.assertEqual(after_exit(r,A,B,1,0,CLEAR,CLEAR),"both-independent-in-model")
        for field in CLEAR.__dataclass_fields__:
            for flag,status in ((None,"unresolved"),(False,"agency-compromised")):
                e = replace(CLEAR,**{field:flag})
                self.assertEqual(after_exit(r,A,B,1,0,e,CLEAR),status)
                self.assertEqual(after_exit(r,A,B,1,0,CLEAR,e),status)
        self.assertEqual(after_exit(r,B,A,0,1,CLEAR,CLEAR),"unresolved")
        self.assertEqual(after_exit(r,A,B,None,0,CLEAR,CLEAR),"unresolved")

    def test_no_partial_read_for_unavailable_bench(self):
        x,y = Bench(TA),Bench(TB)
        x.disconnect()
        self.assertEqual(exchange(A,B,x,y,D,"1",signals(D)).status,"unavailable")
        self.assertFalse(y.probes)

    def test_invalid(self):
        with self.assertRaises(ValueError):
            Design(((0,1,2),(2,3)), SINGLE)
        with self.assertRaises(ValueError):
            Prior(False,3)
        with self.assertRaises(ValueError):
            Limits(1,True,2)
        with self.assertRaises(ValueError):
            Bench((0,1,1,True))
