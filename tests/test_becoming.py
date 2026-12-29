from dataclasses import replace
from itertools import product
from fractions import Fraction
from pathlib import Path
import unittest
from unittest.mock import patch

from relationships.becoming import Studio, comparison, dimension, studio_example
from relationships.becoming_audit import game_rows, report, studios
from relationships.choice import Scope, Signal
from relationships.disclosure import (Finding, Payoff, Perspective, Source, Topic, agenda,
    audit, best_replies, equilibria, exam, route)


class GameTests(unittest.TestCase):
    def test_equilibrium_criteria(self):
        for a,b in product(game_rows(),repeat=2):
            for mode in ("direct","conditional"):
                eq = equilibria(a,b,mode)
                self.assertIn(("pass","pass"),eq)
                self.assertEqual(("truth","truth") in eq, min(a.margin(),b.margin())>=0)

    def test_uncertainty_trap(self):
        g = Payoff(6,1,4)
        for mode in ("direct","conditional"):
            for peer in ((1,0,0),(0,1,0),(0,0,1)):
                self.assertNotIn("false",best_replies(g,mode,peer))
            self.assertEqual(best_replies(g,mode,(1,0,1)), ("false",))
            self.assertFalse(g.robust())

    def test_exact_witness_against_robustness(self):
        for g in game_rows():
            k = g.cost+g.harm
            for mode in ("direct","conditional"):
                if not g.robust():
                    witness = (k+1,0,g.false_gain*(k+1)-1)
                    self.assertEqual(best_replies(g,mode,witness),("false",))
                else:
                    for t in range(11):
                        for p in range(11-t):
                            self.assertNotEqual(best_replies(g,mode,(t,p,10-t-p)),("false",))

    def test_worst_credible_temptation(self):
        self.assertEqual(Payoff(6,1,4).worst_bluff(), (Fraction(7,8), (3,0,5)))
        for g in game_rows():
            gap, witness = g.worst_bluff()
            self.assertEqual(gap == 0, g.robust())
            for mode in ("direct", "conditional"):
                def gain(w):
                    truth, _, bluff = [sum(x*y for x,y in zip(row,w)) for row in g.matrix(mode)]
                    return max(0, Fraction(bluff-max(truth,0), sum(w)))
                self.assertEqual(gain(witness), gap)
                for t in range(11):
                    for p in range(11-t):
                        self.assertLessEqual(gain((t,p,10-t-p)), gap)

    def test_belief_error_and_later_drift(self):
        easy = Payoff(6,1,1)
        costly = replace(easy,cost=4)
        a = Perspective(easy,easy,1,(9,1,0))
        self.assertTrue(audit(a,a)["low_cost_both"])
        for b in (replace(a,actual=costly),replace(a,felt=costly)):
            r = audit(a,b)
            self.assertTrue(r["truth_equilibrium_both"])
            self.assertFalse(r["low_cost_both"])
        later = replace(a,actual=replace(easy,false_gain=8))
        self.assertFalse(audit(a,later)["truth_equilibrium_both"])

    def test_protection_and_cost_floor(self):
        # If no report is expected, release protection changes a loss to a tie.
        g = Payoff(6,1,0)
        self.assertEqual(best_replies(g,"direct",(0,1,0)),("pass",))
        self.assertEqual(best_replies(g,"conditional",(0,1,0)),("truth","pass"))
        self.assertLess(Payoff(6,0,7).margin(),0)
        for bad in ((True,0,0),(-1,1,2),(0,0,0)):
            with self.assertRaises(ValueError):
                best_replies(g,"direct",bad)

    def test_pin(self):
        with patch.object(Path,"read_bytes",return_value=b"{}"):
            with self.assertRaisesRegex(ValueError,"pin mismatch"):
                exam()


def yes(step="discuss medium", tick="1"):
    return tuple(Signal(Scope("studio",step,tick),a,b,"yes",True,True,False)
                 for a,b in (("A","B"),("B","A")))


class RoutingTests(unittest.TestCase):
    def test_incidental_does_not_unlock_anything(self):
        for f in Finding:
            self.assertEqual(route(yes()[0].scope,"A","B",yes(),Source.INCIDENTAL,f),
                             "hold-scope-and-contain")
            for src in (Source.PRIVATE,Source.INCIDENTAL):
                self.assertIsNone(studio_example(Studio(2,4,1),src,f,discussion=yes(),
                                                 exchange=yes("exchange","2")))

    def test_scope_and_refusal(self):
        s = Studio(2,4,1)
        def attempt(topic, exchange, f=Finding.FIT):
            return studio_example(s,Source.VOLUNTARY,f,discussion=topic,exchange=exchange)
        step = yes("exchange","2")
        self.assertTrue(attempt(yes(),step)["joint_novelty_both"])
        for f in (Finding.UNKNOWN,Finding.CONFLICT):
            self.assertIsNone(attempt(yes(),step,f))
        self.assertIsNone(attempt(yes(),yes()))
        self.assertIsNone(attempt(yes()[:1],step))
        self.assertIsNone(attempt(yes(),step+(replace(step[0],choice="withdraw"),)))
        self.assertIsNone(attempt(yes()+(replace(yes()[1],pressure=True),),step))

    def test_topic_priority_is_not_permission(self):
        x = Topic("rare",(2,0),(True,True))
        y = Topic("usual",(1,1),(True,True))
        self.assertEqual(agenda([y,x],1),("rare",))
        self.assertEqual(agenda([y,replace(x,invited=(False,True))],1),("usual",))
        # Priority can crowd out other topics. The rule isn't strategy-proof.
        self.assertNotIn("rare",agenda([x,replace(y,relevance=(3,1))],1))
        self.assertEqual(agenda([x,y],0),())

    def test_positive_negative_symmetry(self):
        r = report()["discovery"]
        for mode,n in (("calibrated",6),("underestimated",0),("tied",2)):
            self.assertEqual([v["invited_in_time"] for v in r[mode].values()],[n,n])


class GeometryTests(unittest.TestCase):
    def test_counts_do_not_give_dimension(self):
        sparse = [frozenset()] + [frozenset({x}) for x in ("sound","light","touch")]
        square = [frozenset(),frozenset({"sound"}),frozenset({"light"}),frozenset({"sound","light"})]
        self.assertEqual(dimension(sparse),1)
        self.assertEqual(dimension(square),2)

    def test_time_and_retention(self):
        witness = Studio(2,4,1)
        r = comparison(witness)
        self.assertEqual((r["solo"],r["pooled"],r["double_time"],r["after"]),
                         ((1,1),2,(2,2),(3,3)))
        self.assertTrue(r["joint_novelty_both"])
        self.assertFalse(comparison(replace(witness,rounds=3))["joint_novelty_both"])
        self.assertFalse(comparison(replace(witness,keep_a=False))["additional_goal_both"])

    def test_schedule_oracle(self):
        # Explicit progress per tick, without using the model's time threshold.
        def walk(t,c,keep):
            remaining, axes = c, 1
            for _ in range(t):
                if remaining:
                    remaining -= 1
                    if remaining==0:
                        axes += 1
                elif axes==2 and keep:
                    axes += 1
            return axes
        for s in studios():
            t,e,c = s.rounds,s.exchange_cost,s.solo_cost
            r = comparison(s)
            after = tuple(walk(t,e,k) for k in (s.keep_a,s.keep_b))
            self.assertEqual(after,r["after"])
            self.assertEqual(r["joint_novelty_both"],min(after)>max(2,walk(2*t,c,True)))
            self.assertEqual(r["additional_goal_both"],min(after)==3 and walk(t,c,True)<3)
