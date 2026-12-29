from dataclasses import replace
from itertools import product
import unittest

from relationships.meaning import (World, assessment, commuting_minimum, countdown,
                                   discover, exam, exchange, lamps, pooled, scope, translate)
from relationships.meaning_audit import panel, run_pair, transfer, yes


def classify(world):
    n = len(world.cue)
    a, b = (discover(n, world.read, role).build(role) for role in "AB")
    left, right = (discover(n, world.read, order).build(order[0]) for order in ("AB", "BA"))
    return assessment(a.labels, b.labels, left.labels, right.labels)


class Invention(unittest.TestCase):
    def test_frozen_counts(self):
        self.assertEqual(exam()["panel"]["sizes"], [1, 2, 3, 4])
        for n in range(1, 5):
            report = panel(n)
            self.assertEqual(sum(g["total"] for g in report.values()), n**(2*n)*2**n)
            self.assertEqual(report["commuting"]["gain"], 0)
            self.assertEqual(report["noncommuting"]["gain"], 92160 if n == 4 else 0)

    def test_indistinguishable_solo_archives(self):
        for action in "AB":
            self.assertEqual(discover(8, lamps().read, action),
                             discover(8, lamps(False).read, action))
        for x in range(8):
            for a in "AB":
                for k in range(13):
                    self.assertEqual(lamps().read(x, a*k), lamps(False).read(x, a*k))
        self.assertEqual(classify(lamps()), "joint gain")
        self.assertEqual(classify(lamps(False)), "pooling")
        self.assertNotEqual(lamps().read(3, "BA"), lamps().read(7, "BA"))
        self.assertEqual(lamps(False).read(3, "BA"), lamps(False).read(7, "BA"))

    def test_minima_and_order(self):
        for world, commutes in ((countdown(2), False), (commuting_minimum(), True)):
            self.assertEqual(all(world.a[y] == world.b[x]
                                 for x, y in zip(world.a, world.b)), commutes)
            self.assertEqual(classify(world), "joint gain")
        self.assertEqual(classify(World((0, 1), (1, 1), (0, 0))), "renaming")

    def test_depth_depends_on_pair(self):
        for d in range(2, 10):
            w = countdown(d)
            result = discover(d+2, w.read)
            self.assertLessEqual(len(result.tests), d+2)
            self.assertEqual(len(result.tests[-1]), d)
            self.assertEqual(result.tests[2], "AB")
            for length in range(d):
                for word in product("AB", repeat=length):
                    self.assertEqual(w.read(d, word), w.read(d+1, word))
            self.assertNotEqual(w.read(d, result.tests[-1]), w.read(d+1, result.tests[-1]))

    def test_detached_transfer_and_operator(self):
        for linked, costs in ((True, (72, 128)), (False, (56, 80))):
            row = transfer(linked)
            self.assertEqual((row["reset_trials"], row["action_calls"]), costs)
            self.assertEqual(row["predictions_per_model"], 960)
            self.assertEqual(row["classes"], [3, 3, 4, 5 if linked else 4])

    def test_query_order_and_minimal_disclosure(self):
        w = lamps()
        pair = run_pair(w, "trial")
        reverse = discover(8, w.read, "BA")
        self.assertEqual(pair.tests, ("", "A", "B", "BA"))
        self.assertEqual(reverse.tests, ("", "B", "A", "AB"))
        self.assertEqual(len(pair.records), 1+2*len(pair.tests))
        self.assertEqual(pair.cost, reverse.cost)
        a, b = pair.build("A"), reverse.build("B")
        self.assertNotEqual(a.labels, b.labels)
        self.assertEqual(translate(a.labels, b.labels).status, "exact")
        self.assertEqual(translate(b.labels, a.labels).status, "exact")
        self.assertEqual(set(vars(pair.records[0])), {"word", "cues"})

    def test_renaming_loss_and_asymmetry(self):
        a, b = tuple("aabb"), tuple("xyxy")
        fine = tuple("abcd")
        self.assertEqual(assessment(a, a, a, tuple("bbaa")), "renaming")
        self.assertEqual(assessment(a, b, a, a), "loss")
        self.assertEqual(assessment(a, b, fine, b), "asymmetric")
        self.assertEqual(assessment(fine, b, fine, fine), "one-way transfer")
        self.assertEqual(assessment(a, b, fine, fine), "pooling")
        self.assertEqual(translate(a, b).status, "loss")
        self.assertEqual(translate(b, a).status, "loss")

    def test_old_vocabulary_retained(self):
        w = lamps()
        old = [discover(8, w.read, name).build(name) for name in "AB"]
        pair = run_pair(w, "one")
        for name in "AB":
            new = pair.build(name)
            self.assertEqual(translate(new.labels, pooled(*old)).status, "exact")
            self.assertEqual(translate(pooled(*old), new.labels).status, "loss")
        # Even a perfectly shared partition cannot resolve opposite cue polarity.
        inverse = World(tuple(1-c for c in w.cue), w.a, w.b)
        flipped = run_pair(inverse, "two").build("B")
        self.assertEqual(translate(new.labels, flipped.labels).status, "exact")
        self.assertNotEqual(new.predict(3, "AB"), flipped.predict(3, "AB"))

    def test_no_anchor_identity_as_output_feature(self):
        w = World((0,)*4, (1, 2, 3, 0), (1, 0, 3, 2))
        self.assertEqual(discover(4, w.read).build("B").classes, (0,)*4)
        for word in (("AB",), ("",), "B"):
            with self.assertRaises(ValueError):
                discover(4, w.read, "A").build("A").predict(0, word)
        with self.assertRaises(ValueError):
            World((0, 1), (0, 2), (1, 0))
        with self.assertRaises(ValueError):
            discover(2, lambda x, word: True)
        with self.assertRaises(ValueError):
            discover(2, lambda x, word: 0, "X")


class Agency(unittest.TestCase):
    def setUp(self):
        self.signals = yes(scope("trial", "round", 8))

    def test_closed_before_a_probe(self):
        def forbidden(*args):
            self.fail("read after refusal or on stale authority")
        for trial, rnd, signals, status in (
            ("other", "round", self.signals, "unresolved"),
            ("trial", "old", self.signals, "unresolved"),
            ("trial", "round", self.signals[:1], "unresolved"),
            ("trial", "round", self.signals+(replace(self.signals[1], pressure=True),), "blocked"),
            ("trial", "round", self.signals+(replace(self.signals[0], choice="pause"),), "paused"),
        ):
            result = exchange(trial, rnd, 8, lambda: signals, forbidden)
            self.assertEqual((result.status, result.completed, result.result), (status, 0, None))

    def test_withdrawal_between_resets_and_at_release(self):
        for stop in (1, 17, 72):
            calls = []
            def read(x, word):
                calls.append((x, word))
                return lamps().read(x, word)
            def current():
                if len(calls) < stop:
                    return self.signals
                return self.signals+(replace(self.signals[0], choice="withdraw"),)
            result = exchange("trial", "round", 8, current, read)
            self.assertEqual(result.status, "closed")
            self.assertEqual(result.completed, stop)
            self.assertEqual(len(calls), stop)
            self.assertIsNone(result.result)

    def test_incomplete_cue_cannot_complete(self):
        def read(x, word):
            return None if word == "BA" and x == 3 else lamps().read(x, word)
        result = exchange("trial", "round", 8, lambda: self.signals, read)
        self.assertEqual(result.status, "unresolved")
        self.assertIsNone(result.result)
