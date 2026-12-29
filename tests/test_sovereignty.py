from dataclasses import replace
from itertools import combinations, product
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch

from relationships.choice import Scope
from relationships.recovery import Agency
from relationships.return_option import (ALL, OUTAGES, SITES, VERSIONS, Layout, frontier,
                                         layouts, observe, profile, reconstruct)
from relationships.sovereignty import Request, Transition, exam, infer, review, worlds
from relationships.sovereignty_audit import report


class PreferenceTests(TestCase):
    def test_observational_collision(self):
        change = Transition(-1, 2, 1, 0, True, True, True)
        stable = replace(change, before=1, journey=0)
        cost = replace(change, after=-1, cost=3)
        self.assertTrue(change.strong)
        self.assertTrue(stable.qualifies)
        self.assertFalse(stable.strong)
        for x in (cost, replace(change, free_entry=False), replace(change, free_review=False),
                  replace(change, return_available=False)):
            self.assertTrue(x.entry_yes and x.return_no)
            self.assertFalse(x.qualifies)
        self.assertFalse(replace(cost, cost=0).return_no)

    def test_independent_utilities(self):
        for x in worlds():
            # Compare option values directly, assigning the old profile value 10.
            entry = 10 + x.before + x.journey > 10
            self.assertEqual(x.entry_yes, entry)
            self.assertEqual(x.return_no, 10 + x.after > 10 - x.cost)
            passes = (entry and x.free_entry and x.free_review and x.return_available and
                      all(10 + x.after > 10 - c for c in (0,1,3,100)))
            self.assertEqual(x.qualifies, passes)
            if x.strong:
                self.assertGreaterEqual(x.journey, 2)

    def test_evidence(self):
        weak = dict(entry_yes=True, return_no=True)
        self.assertEqual(infer(**weak)["strong"], "unresolved")
        better = dict(**weak, cost=0, free_entry=True, free_review=True, return_available=True)
        self.assertEqual(infer(**better)["qualifies"], "yes")
        self.assertEqual(infer(**better)["strong"], "unresolved")
        self.assertEqual(infer(**better, before=-1)["strong"], "yes")
        self.assertEqual(infer(**better, after=0)["strong"], "inconsistent")
        with self.assertRaises(ValueError):
            infer(entry_yes=1)
        with self.assertRaises(ValueError):
            Transition(-1, 2, 1, 0, True, None, True)

    def test_frozen(self):
        r = report()
        self.assertEqual((r["worlds"], r["same_reports"]["compatible"],
                          r["qualifies"], r["strong"]), (2400,1120,84,18))
        self.assertEqual(r["storage"]["minimum"]["single"],
                         {"early":3, "origin":5, "middle":3, "all":7})
        with patch.object(Path, "read_bytes", return_value=b"{}"):
            with self.assertRaisesRegex(ValueError, "pin mismatch"):
                exam()


class ReturnTests(TestCase):
    def test_exam_alignment(self):
        p = exam()["memory"]
        self.assertEqual(tuple(p["locations"]), SITES)
        self.assertEqual({k: tuple(frozenset(x) for x in v) for k,v in p["failures"].items()},
                         OUTAGES)
        self.assertEqual([v.split()[-1] for v in VERSIONS], sum(p["overwritten"], []))
        self.assertEqual(sum(1 for _ in layouts()), 4096)

    def test_all_maximal_sets(self):
        for b, mode in product(exam()["memory"]["budgets"], OUTAGES):
            plans = frontier(b, mode, permitted=ALL)
            n = min(len(ALL), {"single":(b+1)//2, "shared":min(1,b), "online":b}[mode])
            self.assertEqual(set(plans), {frozenset(c) for c in combinations(ALL,n)})
            for fields, plan in plans.items():
                self.assertLessEqual(plan.cost, b)
                self.assertLessEqual(plan.local, 1)
                self.assertEqual(plan.guaranteed(mode), fields)
                self.assertEqual(plan.cost, max(0, 2*n-1) if mode == "single" else n)

    def test_extended_capacity(self):
        for slots, budget in product(range(5), range(9)):
            for mode in ("single", "shared"):
                plans = frontier(budget, mode, permitted=ALL, slots=slots)
                required = (8-slots if mode == "single" else 4 if slots == 4 else 9)
                self.assertEqual(ALL in plans, required <= budget)
                self.assertTrue(all(p.local <= slots for p in plans.values()))

    def test_each_option_separately_vs_same_layout(self):
        plans = list(frontier(5, "single", permitted=ALL).values())
        for k in ("early", "origin", "middle"):
            self.assertTrue(any(k in s.menu("single") for s in plans))
        self.assertFalse(any(len(s.menu("single")) == 3 for s in plans))

    def test_portable_profiles(self):
        plan = frontier(7, "single", permitted=ALL)[ALL]
        for h, lost in product(product((False,True), repeat=4), OUTAGES["single"]):
            for k in ("early", "origin", "middle"):
                view = observe(h, plan, lost, early=k=="early")
                self.assertEqual(reconstruct(view,k), profile(h,k))
            with self.assertRaises(ValueError):
                reconstruct(view,"early")
        self.assertEqual(plan.menu("shared"), ())

    def test_version_and_deletion(self):
        plan = frontier(7, "single", permitted=ALL)[ALL]
        h = (False,False,True,False)
        view = observe(h,plan,frozenset())
        self.assertNotEqual(reconstruct(view,"origin"), reconstruct(view,"middle"))
        reduced = plan.erase(frozenset({0}))
        self.assertEqual(reduced.menu("single"), ("middle",))
        self.assertEqual(reconstruct(observe(h,reduced,frozenset()), "origin"),
                         (None,False,False))
        self.assertEqual(observe(h,reduced,frozenset()),
                         observe((True,*h[1:]),reduced,frozenset()))
        allowed = ALL - {0}
        for s in frontier(7, "single", permitted=allowed).values():
            self.assertFalse(s.copies[0])

    def test_same_projection_different_experience(self):
        h = (False, False, False, False)
        other = (False, False, True, False)
        self.assertEqual(profile(h,"origin"), profile(other,"origin"))
        self.assertNotEqual(profile(h,"middle"), profile(other,"middle"))

    def test_invalid_inputs(self):
        with self.assertRaises(ValueError):
            frontier(-1, "single", permitted=ALL)
        with self.assertRaises(ValueError):
            frontier(7, "shared", permitted=frozenset({True}))
        with self.assertRaises(ValueError):
            Layout((frozenset({"partner"}),)*4)


class StandingTests(TestCase):
    now = Scope("studio", "origin", "3")
    yes = Request("A", now, "yes")
    clear = Agency(True,True,True,True,True)

    def evaluate(self, requests, **changes):
        opts = dict(agency=self.clear, recoverable=True, feasible=True)
        return review("A", self.now, requests, **(opts | changes))

    def test_stale_wrong_person_wrong_target(self):
        for r in (replace(self.yes, actor="B"),
                  replace(self.yes, scope=Scope("studio","origin","1")),
                  replace(self.yes, scope=Scope("studio","middle","3"))):
            self.assertEqual(self.evaluate([r]), "unresolved")
            self.assertEqual(self.evaluate([self.yes, replace(r,reply="no")]), "review-only")

    def test_refusal_and_new_choice(self):
        for reply, verdict in (("withdraw","declined"), ("no","declined"),
                               ("unknown","unresolved"), ("pause","paused")):
            r = replace(self.yes,reply=reply)
            for order in ([r,self.yes],[self.yes,r]):
                self.assertEqual(self.evaluate(order), verdict)
        earlier_no = Request("A", Scope("studio","origin","2"), "no")
        self.assertEqual(self.evaluate([earlier_no,self.yes]), "review-only")

    def test_data_alone_never_suffices(self):
        self.assertEqual(self.evaluate([]), "unresolved")
        for key in ("recoverable","feasible"):
            self.assertEqual(self.evaluate([self.yes], **{key:False}), "blocked")
            self.assertEqual(self.evaluate([self.yes], **{key:None}), "unresolved")
        for k in self.clear.__dataclass_fields__:
            for flag, status in ((False,"blocked"),(None,"unresolved")):
                self.assertEqual(self.evaluate([self.yes], agency=replace(self.clear, **{k:flag})),
                                 status)
