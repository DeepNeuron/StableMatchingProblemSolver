from dataclasses import replace
from itertools import combinations, permutations, product
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch

from relationships.recovery import Agency
from relationships.reintegration import (Candidate, Learning, MENUS, NEW, NONE, OLD, OUTCOMES,
    PAIRS, assess, closest, cuts, edges, exam, insert, learn, recover,
    review_candidate, scope_for, targets)
from relationships.reintegration_audit import audit
from relationships.sovereignty import Request


class IntegrationTests(TestCase):
    def setUp(self):
        self.trials = ((2,4),(0,1),(3,3),(1,0))
        self.rules = (1,0,2,0)
        self.w = learn(self.trials, self.rules, self.rules)
        self.c = recover(self.w, 2)

    def test_three_policies(self):
        # Baseline sees its original four outcomes. The intermediate agent
        # favors the new craft, and the integrated agent values co-authorship.
        a = Candidate(OUTCOMES, OLD, OLD, NONE)
        b = Candidate((4,3,2,1,0), self.w.facts, self.w.facts, self.rules)
        self.assertEqual([s.choose(OLD) for s in (a,b,self.c)], [0,2,1])
        self.assertEqual(self.c.apply, b.apply)
        self.assertEqual(self.c.remembered, b.remembered)
        self.assertTrue(assess(self.w,self.c)["exact"])
        self.assertFalse(assess(self.w,b)["values"])
        self.assertEqual(targets(self.w), {"values":(1,2), "top":(), "all_menus":()})

    def test_archive_only(self):
        archive = replace(self.c, apply=OLD)
        r = assess(self.w,archive)
        self.assertTrue(r["recall"] and r["memory"] and r["values"])
        self.assertEqual(r["changed_menus"], ())
        self.assertFalse(r["exact"])
        for loss in (replace(self.c, recall=OLD), replace(self.c, remembered=NONE)):
            self.assertFalse(assess(self.w, loss)["exact"])

    def test_compensating_changes(self):
        facts = (1,0,2,3)
        w = Learning(facts, NONE, NONE)
        c = Candidate((1,0,2,3,4), facts, facts, NONE)
        r = assess(w,c)
        self.assertEqual(r["changed_menus"], ())
        self.assertTrue(r["use"])
        self.assertFalse(r["values"])

    def test_top_choice_masks_change(self):
        w = Learning((0,2,1,3), NONE, NONE)
        self.assertTrue(targets(w)["top"])
        self.assertFalse(targets(w)["all_menus"])
        self.assertIn((1,2), assess(w, recover(w, 4))["changed_menus"])

    def test_rehearsal_and_missing_evidence(self):
        self.assertEqual(learn(reversed(self.trials), self.rules,self.rules), self.w)
        self.assertIsNone(learn(self.trials[:3], NONE, NONE))
        self.assertIsNone(learn((*self.trials,(0,2)), NONE, NONE))
        with self.assertRaises(ValueError):
            Learning(OLD, NONE, self.rules)
        with self.assertRaises(ValueError):
            Learning((1,1,2,3), NONE, NONE)
        with self.assertRaises(ValueError):
            self.c.choose((False,1))
        with self.assertRaises(ValueError):
            self.c.choose(())

    def test_crossing_and_memory(self):
        # speed > craft > authorship forces at least three old reversals.
        joined = (2,0,0,1)
        w = Learning(OLD, joined, joined)
        self.assertEqual(cuts(edges(joined)), ())
        self.assertEqual(closest(joined)[0], 3)
        for part in ((2,0,0,0), (0,0,0,1)):
            other = replace(w, endorsed=part)
            k = targets(other)["values"][0]
            c = recover(other, k)
            self.assertEqual(c.remembered, joined)
            self.assertTrue(assess(other,c)["exact"])
        self.assertIsNone(closest((3,0,0,0)))
        self.assertEqual(closest((2,2,1,1))[0], 4)
        with self.assertRaises(ValueError):
            recover(w, 2)

    def test_intervals_against_direct_orders(self):
        # Include old-old edges, self-edges, duplicates and the empty list.
        pairs = tuple(product(OUTCOMES, repeat=2))
        for es in ((), *combinations(pairs,2), *((p,p) for p in pairs)):
            self.assertEqual(cuts(es), tuple(k for k in range(5) if
                all(insert(k).index(i)<insert(k).index(j) for i,j in es)))

    def test_pair_and_menu_equivalence(self):
        for f in permutations(OUTCOMES,4):
            for k in range(5):
                c = Candidate(insert(k), f, f, NONE)
                same = lambda menu: c.choose(menu) == min(menu)
                self.assertEqual(all(map(same, PAIRS)), all(map(same, MENUS)))

    def test_frozen_panel(self):
        r = audit()
        self.assertEqual(r["panel"], {"worlds":30720,"values":5760,"top":1632,"all_menus":336})
        self.assertEqual(r["minimum_old_reversals_per_rule_set"],
                         {"0":48,"1":12,"2":12,"3":8,"4":1,"inconsistent":175})
        with patch.object(Path,"read_bytes",return_value=b"{}"):
            with self.assertRaisesRegex(ValueError, "pin mismatch"):
                exam()


class AuthorityTests(TestCase):
    def test_scope_and_original(self):
        rules = (1,0,2,0)
        w = Learning((1,0,4,3), rules, rules)
        c = recover(w, 1)
        yes = Request("A",scope_for(w,c,"7"),"yes")
        ok = Agency(True,True,True,True,True)

        def attempt(candidate=c, reqs=(yes,), model=w, known=True, agency=ok):
            return review_candidate("A","7",reqs,agency,model,candidate,
                                    original_known=known, feasible=True)

        self.assertEqual(attempt(), "review-only")
        self.assertEqual(attempt(reqs=()), "unresolved")
        self.assertEqual(attempt(recover(w,2)), "unresolved")
        self.assertEqual(attempt(model=replace(w,endorsed=NONE)), "unresolved")
        self.assertEqual(attempt(reqs=(replace(yes, actor="B"),)), "unresolved")
        self.assertEqual(attempt(reqs=(yes, replace(yes,reply="withdraw"))), "declined")
        self.assertEqual(attempt(known=None), "unresolved")
        self.assertEqual(attempt(known=False), "blocked")
        self.assertEqual(attempt(agency=replace(ok,authorship=False)), "blocked")
        stale = replace(c,apply=OLD)
        self.assertEqual(attempt(stale,(Request("A",scope_for(w,stale,"7"),"yes"),)), "blocked")


class RouteTests(TestCase):
    def test_routes(self):
        from relationships.reintegration_routes import audit as route_audit, path
        self.assertEqual(route_audit(), dict(continuous=2048, interrupted=1024, unreachable=1024))
        reset = frozenset({(2,0),(0,3)})
        self.assertEqual(path(reset,continuous=False),(2,0,3))
        self.assertIsNone(path(reset,continuous=True))
        self.assertEqual(path(reset | {(2,3)},continuous=True),(2,3))
        with patch.object(Path,"read_bytes",return_value=b"{}"):
            with self.assertRaisesRegex(ValueError, "pin mismatch"):
                route_audit()

    def test_endpoint_cannot_authorize_route(self):
        from relationships.reintegration_routes import path
        w = Learning(OLD,NONE,NONE)
        c = recover(w,4)
        req = Request("A",scope_for(w,c,"1"),"yes")
        ok = Agency(True,True,True,True,True)
        self.assertTrue(assess(w,c)["exact"])
        available = path(frozenset({(2,0),(0,3)}),continuous=True) is not None
        self.assertEqual(review_candidate("A","1",[req],ok,w,c,original_known=True,
                                          feasible=available), "blocked")
