from dataclasses import replace
from fractions import Fraction
from itertools import product
import unittest

from relationships.choice import Signal
from relationships.surprise import (KEYS, best_hits, demonstrate, estimate, evaluate, execute,
                                    improvement, observations, response, scope, score, stage)
from relationships.surprise_audit import audit, earliest
from relationships.surprise_reserve import ACTIONS, Protection, Reserve, assess, mutual


class Prediction(unittest.TestCase):
    def test_independent_audit(self):
        r = audit()
        self.assertEqual(r["forecasts"], dict(transitions=83521, split=20560,
                         also_lower_actual_hits=4908,
                         raw_loss=dict(better=15484, same=380, worse=4696)))
        self.assertEqual(r["stability"], dict(tested=63, all_paths_safe=26))
        self.assertEqual(r["trajectory"]["steps"], 384)

    def test_same_action_different_scores(self):
        for keys in KEYS:
            first, last = stage(keys, 0), stage(keys, 6)
            self.assertEqual(first.average("regret"), Fraction(1, 256))
            self.assertEqual(last.average("regret"), 0)
            self.assertEqual(first.average("hits"), Fraction(7, 8))
            self.assertEqual(last.average("hits"), Fraction(3, 4))
            self.assertIsNone(first.conditional)
            self.assertEqual(last.conditional, 1)
            self.assertGreater(last.average("loss"), first.average("loss"))
            self.assertLess(last.average("loss"), stage(keys, 6, learning=False).average("loss"))
            for t in range(6):
                self.assertTrue(improvement(stage(keys, t), stage(keys, t+1)))
                self.assertFalse(improvement(stage(keys, t, variation=False),
                                             stage(keys, t+1, variation=False)))

    def test_more_information_control(self):
        for rows in product(product(range(4), repeat=2), repeat=3):
            self.assertGreaterEqual(best_hits(rows, True), best_hits(rows, False))
        for truth in range(17):
            self.assertEqual(score(truth, truth).hits, score(truth, truth).ceiling)
            for q in range(17):
                self.assertLessEqual(score(truth, q).hits, score(truth, q).ceiling)

    def test_noisy_demonstrations_and_abstention(self):
        mixed = evaluate((0, 1), (None, 0), (True, True))
        self.assertEqual((mixed.evaluated, mixed.correct), (1, 0))
        self.assertGreater(mixed.average("regret"), stage((0, 1), 2).average("regret"))
        self.assertEqual(estimate(None, True), 8)
        self.assertEqual(estimate(0, True), 4)
        with self.assertRaises(ValueError):
            evaluate((0,), (), (True,))
        for invalid in (-1, 17, True, 0.5):
            with self.assertRaises(ValueError):
                score(invalid, 2)
        with self.assertRaises(ValueError):
            response(0, -1)
        with self.assertRaises(ValueError):
            stage(KEYS[0], 1, learning=None)

    def test_same_trace_different_sources(self):
        for key, varied in product((0, 1), (False, True)):
            free = observations("responsive", key, varied)
            noise = observations("coin", key, varied)
            gate = observations("controller", key, varied)
            self.assertEqual(free, gate)
            self.assertEqual(tuple(map(sum, zip(*free))), tuple(map(sum, zip(*noise))))
            self.assertNotEqual(free, noise)
            self.assertEqual(best_hits(free, True), 256)
            self.assertEqual(best_hits(noise, True), best_hits(noise, False))
            for mode, token in product(range(4), range(16)):
                default = execute("responsive", key, mode, token, varied)
                other = 1-default
                self.assertEqual(execute("controller", key, mode, token, varied), default)
                self.assertEqual(execute("controller", key, mode, token, varied, other), default)
                self.assertEqual(execute("responsive", key, mode, token, varied, other), other)

    def test_permission_is_specific_and_revocable(self):
        review = scope("demo", "one", "B", 0)
        signals = tuple(Signal(review, a, b, "yes", True, True, False)
                        for a, b in (("A", "B"), ("B", "A")))
        def refuse():
            self.fail("read without permission")
        def check(s=signals, recipient="B", context=0, rnd="one", read=refuse):
            return demonstrate("demo", rnd, recipient, context, s, read)
        self.assertEqual(check(read=lambda: 0), ("observed", 0))
        self.assertEqual(check(read=lambda: None), ("unresolved", None))
        self.assertEqual(check(rnd="two"), ("unresolved", None))
        self.assertEqual(check(recipient="A"), ("unresolved", None))
        self.assertEqual(check(context=1), ("unresolved", None))
        for s in signals:
            self.assertEqual(check(signals+(replace(s, choice="withdraw"),)), ("closed", None))
            self.assertEqual(check(signals+(replace(s, pressure=True),)), ("blocked", None))


class Commitments(unittest.TestCase):
    def test_exact_earliest_witness(self):
        for cap in range(1, 41):
            r = Reserve(cap, 3)
            path = r.first_failure()
            self.assertEqual(len(path), 2*cap-1)
            self.assertEqual(r.trace(path)[-1], -1)
        r = Reserve(4, 3)
        self.assertEqual(r.trace(r.first_failure()), (4, 2, 3, 1, 2, 0, 1, -1))
        self.assertIsNone(Reserve(4, 2).first_failure())
        self.assertIsNone(Reserve(0, 1).first_failure())
        self.assertEqual(earliest(0, 2), 1)

    def test_direct_small_words(self):
        for cap, cost in product(range(4), range(5)):
            r = Reserve(cap, cost)
            first = next((n for n in range(1, 6) if any(
                r.trace(word)[-1] < 0 for word in product(ACTIONS, repeat=n))), None)
            self.assertEqual(first, earliest(cap, cost))

    def test_asymmetry_and_unknown(self):
        safe = Protection(Reserve(4, 2), True, True, True, True)
        before = tuple(stage(keys, 0) for keys in KEYS)
        after = tuple(stage(keys, 6) for keys in KEYS)
        self.assertTrue(assess(before, after, (safe, safe))["qualifies"])
        self.assertFalse(assess(before, (after[0], before[1]), (safe, safe))["qualifies"])
        for change in (dict(reserve=Reserve(4, 3)), dict(authored=False), dict(refusal=False),
                       dict(independent_exit=False), dict(commitment_preserved=False)):
            fragile = replace(safe, **change)
            for sides in ((safe, fragile), (fragile, safe)):
                self.assertEqual(mutual(*sides), "breach possible")
                self.assertFalse(assess(before, after, sides)["qualifies"])
        for key in vars(safe):
            unknown = replace(safe, **{key: None})
            self.assertEqual(mutual(unknown, safe), "unresolved")
            self.assertFalse(assess(before, after, (safe, unknown))["qualifies"])
        with self.assertRaises(ValueError):
            Reserve(True, 1)
        with self.assertRaises(ValueError):
            Reserve(4, 2).advance((-1, False), (0, 0))
