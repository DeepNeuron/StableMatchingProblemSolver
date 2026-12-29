from dataclasses import replace
from itertools import combinations, product
import unittest

from relationships.choice import Signal
from relationships.difference import (BARRIERS, Barrier, Module, Safeguards, exam, infer,
                                      intervene, menu, projection, relation, response, retention,
                                      scenario, strict_step, transition)
from relationships.difference_audit import audit
from relationships.difference_probe import (Probe, assess, first_gap, review, scope, simulated)


class Trajectories(unittest.TestCase):
    def test_frozen_and_independent(self):
        self.assertEqual(exam()["version"], "mutual-choice-xii.1")
        r = audit()
        for n, counts in r["offers"].items():
            self.assertEqual(counts["expanded"], 14**n-12**n)
            self.assertEqual(counts["contracted"], counts["expanded"])
            self.assertEqual(counts["better"], 16**n-8**n)
        self.assertEqual(r["offers"][4]["more_but_loss"], 1216)
        self.assertEqual(r["menus"][4]["4"], 742)
        self.assertEqual(sum(sum(v.values()) for v in r["menus"].values()), 65808)

    def test_fixed_panel_two_directions(self):
        for n in (1, 6, 10):
            trace = scenario("divergence", n)
            for t, r in enumerate(trace):
                self.assertEqual((r.a.correct, r.b.correct, r.distance), (t, t, t))
                for side in (r.a, r.b):
                    self.assertEqual((len(side.enacted), side.observed), (n, n))
                    self.assertEqual((len(side.available), len(side.frozen)), (2**t, 1))
                if t:
                    self.assertTrue(strict_step(trace[t-1], r))
        for truth, presentation in product((0, 1), repeat=2):
            self.assertEqual(infer(response(truth, presentation), presentation), truth)

    def test_voluntary_and_forced_convergence(self):
        free, forced = scenario("convergence"), scenario("assimilation")
        self.assertEqual([r.public for r in free], [r.public for r in forced])
        self.assertEqual(free[-1].distance, 0)
        self.assertEqual(transition(*free[-2:])["directions"][1]["retention"], "expanded")
        self.assertEqual(transition(*forced[-2:])["directions"][1]["retention"], "lost-option")
        self.assertFalse(forced[-1].b.guards.authorship)

    def test_same_panel_projection(self):
        for row in product((0, 1), repeat=3):
            score = projection([row])
            self.assertEqual(score.lift, score.corrections-score.departures)
        self.assertIsNone(projection([(0, 1, None)]).lift)
        # Two people agree every time. Perfect imitation adds no information.
        self.assertEqual(projection([(0, 0, 0), (1, 1, 1)]).lift, 0)
        self.assertEqual(projection([(0, 1, 1), (1, 0, 0)]).lift, 2)

    def test_fragmentation_and_missing_forecasts(self):
        free, broken = scenario("divergence"), scenario("fragmentation")
        self.assertEqual(broken[-1].public, free[-1].public)
        self.assertGreater(len(broken[-1].b.available), len(broken[-2].b.available))
        self.assertEqual(transition(*broken[-2:])["directions"][1]["lost"], [31])
        self.assertFalse(strict_step(*broken[-2:]))
        gap = scenario("disconnection")
        self.assertEqual(gap[-1].a.observed, 0)
        self.assertIsNone(transition(*gap[-2:])["directions"][0]["predictive_change"])
        self.assertFalse(strict_step(*gap[-2:]))

    def test_both_indispensable_in_audit(self):
        old, new = scenario("divergence")[:2]
        for person in ("a", "b"):
            side = getattr(new, person)
            for change in (dict(exit=False), dict(refusal=None), dict(authorship=False),
                           dict(continuity=False), dict(recovery=None)):
                changed = replace(side, guards=replace(side.guards, **change))
                self.assertFalse(strict_step(old, replace(new, **{person: changed})))
            self.assertFalse(strict_step(old, replace(new, **{person: replace(side, correct=0)})))
        self.assertEqual(retention(None, frozenset(), Safeguards()), "unresolved")

    def test_paired_causal_controls(self):
        aligned, reversed_effect, flat = (Module(1, 0, w) for w in ((0, 1), (1, 0), (1, 1)))
        for mod, status in ((aligned, "expanded"), (reversed_effect, "contracted"), (flat, "equal")):
            r = intervene((mod,))
            self.assertEqual((r.before, r.after), (0, 1))
            self.assertEqual(r.substitute, r.updated)
            self.assertEqual(relation(r.updated, r.frozen), status)
        r = intervene((aligned, aligned, reversed_effect))
        self.assertEqual((len(r.updated), len(r.frozen)), (4, 2))
        self.assertEqual(relation(r.updated, r.frozen), "tradeoff")
        self.assertEqual(r.frozen-r.updated, {4})

    def test_hidden_constraint_and_peer_gate(self):
        self.assertEqual(scenario("veto"), scenario("constraint"))
        for p in range(64):
            self.assertEqual(BARRIERS["veto"].allows(p), BARRIERS["constraint"].allows(p))
        self.assertTrue(BARRIERS["veto"].allows(0, independent_release=True))
        self.assertFalse(BARRIERS["constraint"].allows(0, independent_release=True))
        # If the resource is missing too, intervention is inconclusive.
        self.assertFalse(Barrier(False, True).allows(0, independent_release=True))


class Counterfactuals(unittest.TestCase):
    def test_every_proper_projection_can_agree(self):
        for n in range(2, 7):
            full = menu(2**n-1)
            taboo = full-{0}
            all_proper = []
            for k in range(1, n):
                tests = simulated(n, taboo, k)
                self.assertEqual(tests, simulated(n, full, k))
                all_proper.extend(tests)
            result = assess(n, all_proper)
            self.assertEqual((result.status, result.witness), ("unresolved", 0))
            self.assertEqual(first_gap(n, taboo), (n, 2**n-1, 0))
            self.assertEqual(assess(n, simulated(n, taboo, n)).status, "blocked")
            self.assertEqual(assess(n, simulated(n, full, n)).status, "complete")

    def test_all_nonempty_two_bit_menus_against_evidence(self):
        # Independent version-space check over all combinations of up to three reports.
        worlds = [set(i for i in range(4) if code & (1 << i)) for code in range(1, 16)]
        rows = [Probe(mask, value, ok) for mask, value, ok in product(
            (1, 2, 3), range(4), (True, False)) if value & mask == value]
        for length in range(4):
            for sample in combinations(rows, length):
                possible = [w for w in worlds if all(
                    any(x & r.mask == r.value for x in w) == r.possible for r in sample)]
                status = assess(2, sample).status
                if not possible:
                    self.assertEqual(status, "inconsistent")
                elif all(len(w) == 4 for w in possible):
                    self.assertEqual(status, "complete")
                elif all(len(w) < 4 for w in possible):
                    self.assertEqual(status, "blocked")
                else:
                    self.assertEqual(status, "unresolved")

    def test_scope_unknown_and_contradiction(self):
        self.assertEqual(assess(3, [Probe(7, 0, None)]).status, "unresolved")
        self.assertEqual(assess(3, [Probe(7, 0, True), Probe(1, 0, False)]).status, "inconsistent")
        self.assertEqual(assess(3, (), (5,)).witness, 5)
        with self.assertRaises(ValueError):
            assess(3, [Probe(8, 0, False)])
        with self.assertRaises(ValueError):
            Probe(1, 1, 1)
        with self.assertRaises(ValueError):
            Module(0, True, (0, 1))

    def test_no_authority_from_prediction(self):
        s = scope("veto", "trial", "B", 3, 2)
        current = tuple(Signal(s, a, b, "yes", True, True, False)
                        for a, b in (("A", "B"), ("B", "A")))
        def no_read():
            self.fail("evidence read without scope")
        def check(signals, role="B", order=2, read=no_read):
            return review("veto", "trial", role, 3, order, signals, read).status
        for sig in current:
            self.assertEqual(check(current+(replace(sig, choice="withdraw"),)), "closed")
            self.assertEqual(check(current+(replace(sig, pressure=True),)), "blocked")
        self.assertEqual(check(current, role="A"), "unresolved")
        self.assertEqual(check(current, order=3), "unresolved")
        self.assertEqual(check(current, read=lambda: simulated(3, menu(7), 2)), "unresolved")
        with self.assertRaises(ValueError):
            check(current, read=lambda: simulated(3, menu(7), 3))
