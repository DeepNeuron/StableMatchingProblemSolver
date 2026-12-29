from dataclasses import replace
from fractions import Fraction
from itertools import product
import unittest

from relationships.choice import Signal
from relationships.generativity import (
    RING, Discovery, challenge, discover, infer, intervene, learn, permitted,
    play, repair, scope, search, swap, transfer,
)
from relationships.generativity_audit import assignments, audit, closure, menus, panel


class Learner(unittest.TestCase):
    def test_relabel(self):
        for i in RING:
            board = tuple("VIOLET")
            self.assertEqual(infer(board, swap(board, i)), i)
            self.assertIsNone(infer(board, board))
        self.assertIsNone(infer("AAAAAA", tuple("AAAAAA")))

    def test_program_is_synthesized_locally(self):
        self.assertEqual(discover((0, 1)), Discovery(0, (0, 1, 0)))
        self.assertEqual(play(tuple("PLANET"), (0, 1, 0)), tuple("ALPNET"))
        self.assertFalse(transfer(Discovery(0, (0, 1))))
        for i in RING:
            self.assertIsNone(discover((i,)))
            self.assertIsNone(discover((i, (i+1) % 6), limit=1))
            self.assertTrue(intervene(i, i).qualifies)

    def test_unbounded_closure(self):
        for i, j in product(RING, repeat=2):
            destinations = {tuple(b.index(x) for x in RING) for b in search((i, j))}
            self.assertEqual(destinations, closure(i, j))
            self.assertEqual(len(destinations), 2 if i == j else 6 if (i-j) % 6 in (1, 5) else 4)

    def test_no_pressure_no_dependency(self):
        for i in RING:
            self.assertTrue(intervene(i, i, free=False).unexpected)
            for settings in (dict(free=False), dict(free=None), dict(portable=False),
                             dict(accept=False), dict(retain_old=False)):
                self.assertFalse(intervene(i, i, **settings).qualifies)
            refused = intervene(i, i, accept=False, retain_old=False)
            self.assertEqual(refused.retained, (i,))
            self.assertFalse(intervene(i, i, retain_old=False).kept)

    def test_scopes(self):
        f = scope("trial", "now", "B", "lesson", 3)
        signals = [Signal(f, a, b, "yes", True, True, False) for a, b in ("AB", "BA")]
        def fail():
            self.fail("unauthorized example")
        self.assertEqual(permitted(f, signals, lambda: 0), ("observed", 0))
        for other in (scope("trial", "now", "A", "lesson", 3),
                      scope("trial", "later", "B", "lesson", 3),
                      scope("trial", "now", "B", "lesson", 4),
                      scope("trial", "now", "B", "show")):
            self.assertEqual(permitted(other, signals, fail), ("unresolved", None))
        for s in signals:
            for extra in (replace(s, choice="withdraw"), replace(s, pressure=True),
                          replace(s, exit_available=False), replace(s, free_to_decline=None)):
                self.assertIsNone(permitted(f, signals+[extra], fail)[1])

    def test_forecast_manipulation(self):
        a = intervene(0, 0, prior=Fraction(0))
        b = intervene(0, 0, prior=Fraction(1))
        self.assertEqual(a.discovery, b.discovery)
        self.assertTrue(a.unexpected)
        self.assertFalse(b.unexpected)
        self.assertIsNone(intervene(0, 0, prior=None).unexpected)
        for p in (True, 0.33, Fraction(-1), Fraction(2)):
            with self.assertRaises(ValueError):
                learn(0, 1, prior=p)
        for bad in (-1, 6, True):
            with self.assertRaises(ValueError):
                intervene(0, bad, scheduler=True)

    def test_attribution_and_substitution(self):
        for i, m in product(RING, repeat=2):
            self.assertEqual(intervene(i, i), intervene(i, m, scheduler=True))
            self.assertEqual(intervene(i, i), learn(i, (i+1) % 6))
            self.assertTrue(intervene(i, (i+4) % 6).qualifies)
            self.assertFalse(intervene(i, (i+1) % 6).qualifies)

    def test_frozen_versus_informed(self):
        for i in RING:
            self.assertEqual(sum(intervene(i, m).unexpected for m in RING), 2)
            exact = intervene(i, i)
            self.assertTrue(exact.unexpected)
            self.assertFalse(intervene(i, i, prior=Fraction(1)).unexpected)
            # The same action can be demonstrated by a peer or by a substitute.
            before = "PLANET"
            m = infer(before, "".join(swap(before, i)))
            self.assertEqual(exact, intervene(i, m))

    def test_opportunity_cost(self):
        # Left-side challenge is lost by always teaching clockwise.
        self.assertIsNotNone(challenge(0, 5, 5))
        self.assertIsNone(challenge(0, 1, 5))
        self.assertIsNotNone(challenge(0, repair(0, 4), 5))
        for i, m, k in product(RING, repeat=3):
            if challenge(i, (m+1) % 6, k):
                self.assertTrue(challenge(i, repair(i, m), k))

    def test_exact_panel(self):
        wins = panel()
        self.assertEqual(menus(wins), [0, 2, 4, 5, 6, 6, 6])
        self.assertEqual(assignments(wins)[0, 6], 1)
        result = audit()
        self.assertEqual(result["outcomes"]["lottery/both"], 144)
        self.assertEqual(result["outcomes"]["informed/both"], 1296)
        self.assertEqual(result["followup"], dict(lottery=12, informed=36, repair=36,
                                                  gains=30, losses=6))
