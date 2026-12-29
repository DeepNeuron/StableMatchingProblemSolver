from dataclasses import replace
from fractions import Fraction as F
from itertools import product
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch

from relationships.attachment import World, declared_history
from relationships.continuity import Snapshot, Substitute, review_exit
from relationships.dialogue import Round
from relationships.interdependence import (Side, Split, bounded, exam, grid, minimum_budget,
                                            replay, splits, sustained)
from relationships.interdependence_audit import economics, recovery, responses
from relationships.recovery import Agency, Response, bounded_response, evaluate


class EconomicsTests(TestCase):
    def test_frozen_panels(self):
        self.assertEqual(economics(), dict(cases=1008, feasible=411, can_approach_zero=45,
                                           policies=47376, sustained=2978,
                                           pooled_false_positive=5014, plateau=3387))
        self.assertEqual(recovery(), dict(pairs=4096, deeper_and_higher=576,
                                          lower_area=84, faster=84))
        with patch.object(Path, "read_bytes", return_value=b"{}"):
            for name in ("interdependence", "recovery"):
                with self.assertRaisesRegex(ValueError, "pin mismatch"):
                    exam(name)

    def test_budget_and_symmetry(self):
        for cap, a, b in grid():
            self.assertEqual(minimum_budget(a, b), minimum_budget(b, a))
            for s in splits(cap):
                self.assertEqual(sustained(a, b, s), sustained(b, a, Split(s.joint, s.b, s.a)))

    def test_independent_geometric_sum(self):
        plan = exam()
        n = plan["replay_rounds"]
        budget = max(plan["budget"])
        for i, d, s in product(plan["initial_barriers_each"],
                               plan["new_friction_per_joint_unit_each"], splits(budget)):
            side = Side(i, d)
            rows = replay(side, side, budget, [s]*n)
            for t, pair in enumerate(rows):
                for x, p in zip(pair, (s.a, s.b)):
                    q = p+1
                    numerator = i + d*s.joint*sum(q**k for k in range(t))
                    self.assertEqual(x.barrier, F(numerator, q**t))
                    self.assertEqual(x.loss, x.premium + x.barrier)
                    self.assertEqual(x.stay, 11 + (s.joint+p)*t)

    def test_zero_and_limits(self):
        z = Side(0, 0)
        self.assertIsNone(minimum_budget(z, z))
        self.assertFalse(sustained(z, z, Split(1,1,1)))
        with self.assertRaises(ValueError):
            replay(z, z, 2, [Split(1,1,1)])
        for v in (True, -1, 0.5):
            with self.assertRaises(ValueError):
                Side(v, 0)

    def test_false_comfort(self):
        a, b, s = Side(4, 0), Side(1, 3), Split(1, 1, 1)
        (x,y), (u,v) = replay(a, b, 3, [s])
        self.assertLess(u.barrier + v.barrier, x.barrier + y.barrier)
        self.assertGreater(v.barrier, y.barrier)
        self.assertFalse(sustained(a, b, s))
        self.assertFalse(sustained(a, Side(1,1), s))  # plateau

    def test_finite_history_can_reverse(self):
        s = Split(1,1,1)
        a = Side(4, 1)
        n = exam()["replay_rounds"]
        x = replay(a, a, 3, [s]*(n+1))
        y = replay(a, a, 3, [s]*n + [Split(3,0,0)])
        self.assertEqual(x[:-1], y[:-1])
        self.assertLess(1, x[-1][0].barrier)
        self.assertLess(x[-1][0].barrier, x[-2][0].barrier)
        self.assertGreater(y[-1][0].barrier, y[-2][0].barrier)

    def test_two_definitions_of_cost(self):
        side = Side(4, 0)
        rows = replay(side, side, 3, [Split(1,1,1)]*8)
        self.assertEqual([x.loss for x,_ in rows[:4]], [5,4,4,F(9,2)])
        for t, (x, _) in enumerate(rows):
            self.assertEqual(x.barrier, F(4,2**t))
            self.assertLess(bounded(t).premium, bounded(t+1).premium)
            self.assertGreater(bounded(t).loss, bounded(t+1).loss)

    def test_identical_renewals(self):
        free = World((0,0), (0,0), -1)
        trapped = World((0,0), (2,0), 1)
        self.assertEqual(declared_history(free), declared_history(trapped))
        self.assertNotEqual(free.pivotal, trapped.pivotal)

    def test_exit_survives_last_provider_status(self):
        a = Side(4, 0)
        self.assertTrue(sustained(a, a, Split(1,1,1)))
        s = Snapshot(tick=10, capacity=10, protected=1, reserve=1, minimum=2,
                     history=(1,1), outstanding=0, imminent_catastrophe=True,
                     feasible=True, substitute=Substitute.ABSENT, risk_cleared=True,
                     offered=False, commitment=True, causal_review=False)
        for actor in ("A","B"):
            r = review_exit("studio", "A", "B", [Round("1", (), exits=(actor,))], s)
            self.assertEqual(r["personal"]["1"]["state"], "ended")
            self.assertEqual(r["continuity"].last_provider, "yes")
            self.assertEqual(r["continuity"].candidate_units, 0)


class ResponseTests(TestCase):
    before = Response(2, 2, 4)
    after = Response(3, 3, 2)
    ok = Agency(True, True, True, True, True)

    def test_finite_plus_residual(self):
        for x in responses():
            n = exam("recovery")["ticks"]
            self.assertEqual(sum(x.trace(n)) + x.remaining(n), x.area)
            self.assertGreaterEqual(x.area, x.peak)
            self.assertGreaterEqual(x.remaining(n), 0)

    def test_deeper_faster(self):
        for t in range(50):
            x, y = bounded_response(t), bounded_response(t+1)
            self.assertGreater(y.depth, x.depth)
            self.assertGreater(y.peak, x.peak)
            self.assertLess(y.area, x.area)
            self.assertGreater(y.area, 3)
        for x in responses():
            self.assertGreaterEqual(Response(10, 10, x.duration).area, 10)

    def test_same_reports(self):
        masked = Response(3, 6, 2, F(1,2))
        self.assertEqual(self.after.trace(12, reported=True), masked.trace(12, reported=True))
        self.assertLess(self.after.area, self.before.area)
        self.assertGreater(masked.area, self.before.area)
        self.assertEqual(evaluate(self.before, masked, masked, self.ok), "no-joint-improvement")

    def test_essential_evidence(self):
        def trial(agency):
            return evaluate(self.before, self.after, self.after, agency)
        self.assertEqual(trial(self.ok), "independent-improvement")
        for field in self.ok.__dataclass_fields__:
            self.assertEqual(trial(replace(self.ok, **{field:False})), "agency-compromised")
            self.assertEqual(trial(replace(self.ok, **{field:None})), "unresolved")
        self.assertEqual(evaluate(self.before, self.after, None, self.ok), "unresolved")
        self.assertEqual(evaluate(self.before, self.after, self.before, self.ok), "support-dependent")
        flat = Response(1, 1, 1)
        self.assertEqual(evaluate(self.before, flat, flat, self.ok), "no-joint-improvement")

    def test_recurring_shock(self):
        x = self.after
        train = x.trace(12, interval=2)
        self.assertEqual(train[2], x.trace(3)[2] + x.peak)
        self.assertGreater(sum(train), self.before.area)
        self.assertGreater(train[-1], x.trace(12)[-1])

    def test_reject_invalid_evidence(self):
        for data in ((True,2,1), (1,2,0), (-1,2,3), (1,1,2,2)):
            with self.assertRaises(ValueError):
                Response(*data)
        with self.assertRaises(ValueError):
            self.after.trace(2, interval=0)
        with self.assertRaises(ValueError):
            replace(self.ok, refusal_available=1)
