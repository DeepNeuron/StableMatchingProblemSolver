from collections import Counter
from dataclasses import replace
from itertools import product
from pathlib import Path
import unittest
from unittest.mock import patch

from relationships.choice import Scope
from relationships.desire import Past, Growth, exam, histories, observe, bounds, reciprocal
from relationships.forecast import generate, run, fit
from relationships.observatory import check_in
from relationships.oracle import masses, cells, risk


class OriginTests(unittest.TestCase):
    def test_equal_current_distinct_genesis(self):
        w = [Past(-1,2,False,0), Past(-1,2,True,0), Past(-1,0,True,2)]
        self.assertEqual({p.current for p in w}, {1})
        self.assertEqual(len({p.release() for p in w}),1)
        self.assertTrue(all(p.release().renews and not p.release().exposed for p in w))
        self.assertEqual([p.flipped for p in w], [False,False,True])
        self.assertNotEqual(w[1].response, w[2].response)  # a retained trace separates
        self.assertTrue(Past(1,0,True,2).shaped)
        self.assertFalse(Past(1,0,True,2).flipped)

    def test_conditional_support(self):
        self.assertEqual(observe(initial=-1,current=1)["exposed"],"unresolved")
        reading = dict(initial=-1,current=1,exposed=True)
        self.assertEqual(observe(**reading)["flipped"], "unresolved")
        self.assertEqual(observe(**reading,without=-1)["flipped"],"yes")
        self.assertEqual(observe(**reading,without=1)["shaped"],"no")
        self.assertEqual(observe(initial=1,current=8)["shaped"],"inconsistent")
        with self.assertRaises(ValueError):
            observe(initial=1,current=True)

    def test_state_changing_queries(self):
        plan = exam()["origin"]
        # Exhaust all action paths. An adaptive strategy picks a path in this tree.
        def walk(p, path):
            x, record = p.current, []
            for move in path:
                record.append((x, x+move > 0))
                x = max(-3,min(3,x+move))
            return tuple(record)
        worlds = histories()
        self.assertEqual(len(worlds),250)
        for path in product(plan["queries"], repeat=plan["depth"]):
            by_score = {}
            for p in worlds:
                seen = walk(p,path)
                self.assertEqual(by_score.setdefault(p.current,seen),seen)
        self.assertTrue(any(p.flipped and p.response < 0 for p in worlds))

    def test_flip_from_sign(self):
        for p in histories():
            self.assertEqual(p.flipped, (p.current>0) ^ (p.without>0))
            self.assertFalse(p.flipped and not p.shaped)
            self.assertFalse(p.shaped and not p.exposed)

    def test_joint_count_oracle(self):
        # Enumerate all assignment tables by explicit binary populations.
        for n in range(8):
            seen = {}
            for row in product(range(4),repeat=n):
                freq = Counter(row)
                key = (freq[1]+freq[3],freq[2]+freq[3])
                seen.setdefault(key,set()).add(freq[3])
            for (a,b),counts in seen.items():
                low,high = bounds(n,a,b)
                self.assertEqual(counts,set(range(low,high+1)))
        self.assertEqual(bounds(100,50,50),(0,50))
        with self.assertRaises(ValueError):
            bounds(12,13,11)

    def test_pin(self):
        with patch.object(Path,"read_bytes",return_value=b"{}"):
            with self.assertRaisesRegex(ValueError,"pin mismatch"):
                exam()


def gain():
    return Growth("chosen",frozenset({"old"}),frozenset({"old","chosen"}),
                  True,True,True,True,True)


class ReciprocityTests(unittest.TestCase):
    def test_one_way_and_lost_option(self):
        a = gain()
        self.assertTrue(reciprocal(a,a))
        borrowed = replace(a,retained=a.solo)
        self.assertFalse(reciprocal(a,borrowed))
        bigger = replace(a,retained=frozenset({"chosen","more","lots"}))
        self.assertEqual(bigger.result(),"lost-option")
        self.assertFalse(reciprocal(bigger,a))
        common_opportunity = replace(a,solo=a.retained)
        self.assertFalse(reciprocal(a,common_opportunity))

    def test_no_compensation(self):
        a = gain()
        for field in ("authorship","refusal","exit","viability","recovery"):
            self.assertFalse(reciprocal(a,replace(a,**{field:False})))
            self.assertIsNone(reciprocal(a,replace(a,**{field:None})))
        self.assertIsNone(reciprocal(replace(a,retained=None),a))
        with self.assertRaises(ValueError):
            replace(a,exit=1)

    def test_observed_flourishing_stays_separate(self):
        a = gain()
        r = check_in(Scope("friendship","practice","3"),"A","B",
                     {"B":{"option_access":"supported"},"peer":{"option_access":"impaired"}},
                     consent=True,self_report="negative")
        self.assertEqual(r["observer_dependence"]["option_access"]["fraction"],1)
        self.assertEqual(r["self_report"],"negative")
        self.assertTrue(reciprocal(a,a))  # this says nothing about the report

    def test_every_teaching_mask(self):
        universe = range(3)
        sets = [frozenset(x for x in universe if i & (1<<x)) for i in range(8)]
        for s,t,u in product(sets,repeat=3):
            old = frozenset(map(str,s))
            after = frozenset(map(str,s | (t & u)))
            for goal in universe:
                result = replace(gain(),goal=str(goal),solo=old,retained=after).result()
                self.assertEqual(result=="expanded",goal not in s and goal in t and goal in u)


class PredictionTests(unittest.TestCase):
    def test_reversal_only_changes_proxy(self):
        rows = generate(123,300)
        for shift, key in (("lineage_shift","G"),("pilot_shift","P")):
            altered = generate(123,300,shift)
            for a,b in zip(rows,altered):
                self.assertEqual((a.a,a.b),(b.a,b.b))
                self.assertEqual({k for k in a.evidence if a.evidence[k]!=b.evidence[k]},{key})

    def test_prediction_does_not_read_outcome(self):
        rows = generate(51,100)
        plan = exam()["forecast"]
        for mask in plan["before"]:
            self.assertNotIn("P",mask)
            f = fit(rows, mask, plan["prior_weight"])
            x = rows[0]
            y = replace(x, a=replace(gain(),refusal=False), b=gain(),
                        evidence=dict(x.evidence,P=not x.evidence["P"]))
            self.assertEqual(f(x),f(y))

    def test_exact_distribution(self):
        rows = list(masses())
        self.assertEqual(len(rows),1024)
        self.assertAlmostEqual(sum(w for _,w,_ in rows),1)
        self.assertTrue(all(0<=p<=1 for _,_,p in rows))
        self.assertLessEqual(risk("HGESKP"),risk("HGESK"))
        self.assertGreater(risk("G","G"),risk(""))
        self.assertGreater(risk("P","P"),risk(""))
        self.assertEqual(risk("HESK","GP"),risk("HESK"))
        # Noisy independent consistency check against the analytic event rate.
        self.assertAlmostEqual(sum(x.target for x in generate(991,20000))/20000,
                               cells("")[()][1], delta=.015)

    def test_report(self):
        r = run()
        for holdout in r["holdouts"].values():
            self.assertEqual(len(holdout["scores"]),12)
            for v in holdout["scores"].values():
                self.assertEqual(sum(cell["n"] for cell in v["bins"] if cell),2048)
                self.assertTrue(0 <= v["brier"] <= 1)
