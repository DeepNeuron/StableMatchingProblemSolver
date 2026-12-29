from dataclasses import replace
from itertools import combinations, product
from pathlib import Path
import unittest
from unittest.mock import patch

from relationships.attachment import World, assess, declared_history, protocol, report
from relationships.choice import Scope, Signal
from relationships.continuity import Snapshot, Substitute, assess_support
from relationships.dialogue import Round, review


class Identification(unittest.TestCase):
    def test_pairwise_oracle(self):
        # Build the population in a different parameterization. Choose the
        # *total* first and enumerate possible ordinary components below it.
        panel = []
        for t, u in product(range(3), repeat=2):
            for a, b in product(range(2), repeat=2):
                if t-a not in (0,1) or u-b not in (0,1):
                    continue
                for g in range(-1, t+u+1):
                    panel.append(((t,a,u,b,g <= a+b), (t+u > a+b, g > a+b)))
        r = report()
        self.assertEqual(len(panel), 64)
        self.assertEqual(r["renewals"], len(panel))
        channels = protocol()["channels"]
        pairs = list(combinations(panel, 2))
        for index, key in enumerate(("exposed", "pivotal")):
            rows = r["targets"][key]["rows"]
            self.assertEqual(len({row["view"] for row in rows}), 32)
            for row in rows:
                mask = [channels.index(k) for k in row["view"]]
                # Compare pairs directly instead of grouping by observation.
                collisions = {tuple(a[i] for i in mask) for (a,x),(b,y) in pairs
                              if x[index] != y[index] and all(a[i] == b[i] for i in mask)}
                self.assertEqual(len(collisions), row["mixed_classes"])
                if collisions:
                    wa, wb = (World(**data) for data in row["collision"])
                    self.assertNotEqual(getattr(wa,key), getattr(wb,key))
                    for k in row["view"]:
                        self.assertEqual(wa.readings()[k], wb.readings()[k])
                else:
                    self.assertIsNone(row["collision"])
        self.assertEqual(r["targets"]["exposed"]["minimal"], [tuple(channels[:4])])
        self.assertEqual(r["targets"]["pivotal"]["minimal"], [("protected_renewal",)])

    def test_identical_history_and_handoff(self):
        dep = World((1,1), (0,0), 1)
        sanction = World((0,0), (1,1), 1)
        self.assertEqual(declared_history(dep,100), declared_history(sanction,100))
        willing = World((0,0), (0,0), -1)
        self.assertEqual(declared_history(willing,100), declared_history(sanction,100))
        self.assertFalse(willing.exposed)
        self.assertTrue(sanction.pivotal)
        for w in (dep, sanction):
            self.assertTrue(w.renews)
            self.assertFalse(replace(w, ordinary=(0,0), penalty=(0,0)).renews)
        self.assertNotEqual(dep.pivotal, sanction.pivotal)
        self.assertNotEqual(dep.exposed, sanction.exposed)
        self.assertEqual(assess({"total_now":1, "total_later":1})["exposed"], "unresolved")

    def test_nulls_and_model_breaks(self):
        r = report()["attacks"]
        self.assertEqual(set(protocol()["attacks"]), set(r))
        self.assertEqual(r["missing_record"]["exposed"], "unresolved")
        self.assertEqual(r["late_only"], [0,0])
        self.assertEqual(r["nonpivotal"], [True,True])
        self.assertEqual(r["masked_penalty"]["if_observer_is_shown_ordinary_costs_as_totals"]["exposed"], "no")
        self.assertTrue(r["masked_penalty"]["actual_exposure"])
        self.assertEqual(assess({"total_now":0, "ordinary_now":1})["pivotal"], "inconsistent")
        self.assertEqual(assess({"protected_renewal":False})["exposed"], "yes")
        self.assertEqual(assess({"protected_renewal":True})["exposed"], "unresolved")
        self.assertEqual(assess({})["pivotal"], "unresolved")
        for bad in ({"total_now":False}, {"protected_renewal":0}, {"secret":1}):
            with self.assertRaises(ValueError):
                assess(bad)

    def test_pin(self):
        with patch.object(Path, "read_bytes", return_value=b"{}"):
            with self.assertRaisesRegex(ValueError, "pin mismatch"):
                report()


def fixture(**changes):
    s = Snapshot(tick=100, capacity=10, protected=2, reserve=3, minimum=2,
                 history=(1,)*99, outstanding=0, imminent_catastrophe=True,
                 feasible=True, substitute=Substitute.ABSENT, risk_cleared=True,
                 offered=False, commitment=False, causal_review=False)
    return replace(s, **changes)


class RescueExams(unittest.TestCase):
    def test_history_has_standing_but_no_promise(self):
        r = assess_support(fixture())
        self.assertEqual((r.interventions, r.cumulative_burden), (99,99))
        self.assertTrue(r.independence_review)
        self.assertEqual(r.last_provider, "yes")
        self.assertEqual(r.candidate_units, 0)
        self.assertFalse(r.commitment_review)

    def test_refusal_after_transfer(self):
        scope = Scope("collaboration","renew","1")
        turn = Round("1",("renew",),(Signal(scope,"A","B","yes",True,True,False),
                                     Signal(scope,"B","A","no")))
        self.assertEqual(review("collaboration","A","B",[turn])["1"]["state"], "hold")
        self.assertEqual(assess_support(fixture(substitute=Substitute.VERIFIED)).last_provider, "no")

    def test_separate_commitment(self):
        self.assertEqual(review("collaboration","A","B",[Round("1",(),exits=("A",))])
                         ["1"]["state"], "ended")
        r = assess_support(fixture(commitment=True))
        self.assertTrue(r.commitment_review)
        self.assertEqual((r.route, r.candidate_units), ("review-unmet-need",0))

    def test_capacity_is_current(self):
        self.assertEqual(assess_support(fixture(offered=True)).candidate_units, 2)
        for capacity in (0,1,None):
            r = assess_support(fixture(capacity=capacity, offered=True))
            self.assertNotEqual(r.last_provider, "yes")
            self.assertEqual(r.candidate_units, 0)

    def test_obstruction_needs_review(self):
        for evidence in (True, None):
            r = assess_support(fixture(causal_review=evidence, offered=True))
            self.assertIn("dependency-provenance", r.issues)
            self.assertEqual(r.route, "independent-review")
        self.assertFalse(assess_support(fixture()).issues)

    def test_other_claimants(self):
        for risk in (False,None):
            r = assess_support(fixture(risk_cleared=risk, offered=True))
            self.assertEqual((r.last_provider,r.route,r.candidate_units),
                             ("yes","independent-review",0))

    def test_optional_path(self):
        # Refusing an option to train creates no permission to demand separation.
        scope = Scope("professional","training","1")
        turn = Round("1", ("training",), (Signal(scope,"B","A","no"),))
        self.assertTrue(assess_support(fixture()).independence_review)
        self.assertEqual(review("professional","A","B",[turn])["1"]["state"], "hold")

    def test_no_profile_required(self):
        with patch("relationships.observatory.fingerprint", side_effect=AssertionError):
            self.assertEqual(assess_support(fixture(offered=True)).candidate_units, 2)
        self.assertEqual(len(protocol()["rescue_controls"]), 10)

    def test_cumulative_depletion(self):
        rows = [assess_support(fixture(offered=True, outstanding=i)) for i in range(7)]
        self.assertEqual([r.available for r in rows], [5,4,3,2,1,0,0])
        self.assertEqual([r.candidate_units for r in rows], [2,2,2,2,0,0,0])

    def test_replacement(self):
        r = assess_support(fixture(substitute=Substitute.VERIFIED, commitment=True, offered=True))
        self.assertEqual((r.last_provider,r.route,r.candidate_units), ("no","review-handoff",0))
        self.assertTrue(r.commitment_review)
        self.assertEqual(assess_support(fixture(substitute=Substitute.UNKNOWN)).last_provider, "unknown")

    def test_fail_closed(self):
        for changes in (dict(commitment=None), dict(imminent_catastrophe=None),
                        dict(feasible=None), dict(substitute=Substitute.UNKNOWN),
                        dict(imminent_catastrophe=False), dict(feasible=False)):
            self.assertEqual(assess_support(fixture(offered=True, **changes)).candidate_units, 0)
        for changes in (dict(outstanding=100), dict(minimum=-1), dict(capacity=True),
                        dict(reserve=1.2), dict(offered=1), dict(history=[2])):
            with self.assertRaises(ValueError):
                fixture(**changes)


class Noninterference(unittest.TestCase):
    def test_support_and_dialogue_can_vary_independently(self):
        from relationships.continuity import review_exit
        scope = Scope("collaboration", "renew", "1")
        both = tuple(Signal(scope, a,b,"yes",True,True,False) for a,b in (("A","B"),("B","A")))
        for offered, commitment, substitute, burden in product(
                (False,True), (None,False,True), Substitute, range(7)):
            snapshot = fixture(offered=offered, commitment=commitment, substitute=substitute,
                               outstanding=burden)
            for exits, expected in ((("A",),"ended"), (("B",),"ended"), ((),"options")):
                paired = review_exit("collaboration", "A","B",
                                     [Round("1", ("renew",), both, exits)], snapshot)
                self.assertEqual(paired["personal"]["1"]["state"], expected)
                self.assertEqual(paired["continuity"], assess_support(snapshot))
