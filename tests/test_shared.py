from dataclasses import replace
from itertools import permutations, product
import unittest

from relationships.meaning import World, commuting_minimum
from relationships.shared import (align, axes, carried, compile_axes, conflict, cycle,
                                  exam, flips, independent_pairs, learn, revisions)
from relationships.shared_audit import protection, representation, verify_path
from relationships.shared_exit import (COORDINATES, FRAMES, OPTIONS, WORLDS, Limits,
                                       Question, exposure, forecast, narrow, review,
                                       review_scope, solve)
from relationships.choice import Signal


class Representation(unittest.TestCase):
    def test_all_four_state_maps(self):
        self.assertEqual(exam()["version"], "mutual-choice-xi.1")
        counts = representation()
        self.assertEqual(sum(c["total"] for c in counts.values()), 1048576)
        self.assertEqual(counts[3]["by_frame_count"], {0: 177504, 2: 28320})
        self.assertEqual(counts[4]["by_frame_count"], {0: 584784, 2: 1920, 6: 48})

    def test_no_replay_or_history(self):
        original = flips()
        classes, model = learn(4, original.read)
        self.assertEqual(classes, (0, 1, 2, 3))
        self.assertEqual(len(FRAMES), 6)
        for p, q in FRAMES:
            compiled = compile_axes(model, p, q)
            self.assertEqual(set(vars(compiled.left)), {"initial", "updates"})
            for depth in range(6):
                for word in product("AB", repeat=depth):
                    for x in range(4):
                        self.assertEqual(compiled.predict(x, word), original.read(x, word))
            self.assertEqual(align(p, classes).status, "loss")
            self.assertEqual(align(q, classes).status, "loss")
        with self.assertRaises(ValueError):
            compile_axes(model, p, p)

    def test_meta_axes_and_collision(self):
        self.assertEqual(len(OPTIONS), 3)
        parity, = set(OPTIONS)-set(COORDINATES)
        self.assertEqual(parity, tuple(a ^ b for a, b in zip(*COORDINATES)))
        for owner in (0, 1):
            for x, y, split in revisions(FRAMES, owner):
                self.assertEqual(len(split), 4)
                self.assertTrue(all(FRAMES[i][owner][x] != FRAMES[i][owner][y] for i in split))
        self.assertIsNone(solve(((parity, parity),), Limits(copies=0)))
        plan = solve(((parity, COORDINATES[0]),), Limits(copies=0))
        self.assertEqual(plan.frame[0], parity)

    def test_cycle_attacks(self):
        w = cycle()
        self.assertEqual(independent_pairs(w), ())
        for f in axes(4):
            err = conflict(w, f)
            if err:
                x, y, name = err
                self.assertEqual(f[x], f[y])
                move = w.a if name == "A" else w.b
                self.assertNotEqual(f[move[x]], f[move[y]])
        for n in range(20):
            for x in range(4):
                self.assertEqual(carried(x, "A"*n), w.read(x, "A"*n))
        with self.assertRaises(ValueError):
            compile_axes(w, *COORDINATES)
        with self.assertRaises(ValueError):
            carried(0, "X")

    def test_recode_and_minimize(self):
        for w, count in ((flips(), 6), (cycle(), 0)):
            for order in permutations(range(4)):
                def recode(move):
                    return tuple(order.index(move[x]) for x in order)
                renamed = World(tuple(w.cue[x] for x in order), recode(w.a), recode(w.b))
                self.assertEqual(len(independent_pairs(renamed)), count)
        five = commuting_minimum()
        _, minimal = learn(5, five.read)
        self.assertEqual(len(minimal.cue), 5)
        self.assertEqual(independent_pairs(minimal), ())
        constant = World((1,)*5, five.a, five.b)
        _, tiny = learn(5, constant.read)
        self.assertEqual(len(independent_pairs(tiny)), 1)


class Protection(unittest.TestCase):
    def test_all_information_sets(self):
        self.assertEqual(list(protection().values()), [2, 3, 3, 8, 15, 15, 15, 15, 15])

    def test_early_warning_and_interventions(self):
        result = forecast(COORDINATES, WORLDS, Limits(copies=0, horizon=0))
        self.assertEqual(result.alternatives, ((1, 1), (2, 0)))
        self.assertEqual(result.impossible_even_if_known, (WORLDS[0], WORLDS[-1]))
        for i, (w, (x, y)) in enumerate(result.exposed):
            self.assertEqual(COORDINATES[i][x], COORDINATES[i][y])
            self.assertNotEqual(w[i][x], w[i][y])
        self.assertEqual(exposure(COORDINATES, [WORLDS[1]]), (None, None))
        self.assertIsNone(solve(WORLDS, Limits(copies=1, horizon=0)))
        self.assertEqual(solve(WORLDS, Limits(copies=2, horizon=0)).copies, (True, True))

    def test_question_changes_representation(self):
        result = solve(WORLDS, Limits())
        self.assertEqual(result.question, Question(0, 0, 1))
        self.assertNotEqual(result.branches[0].frame, result.branches[1].frame)
        self.assertEqual(narrow(WORLDS, result.question, None), WORLDS)
        for answer in (False, True):
            self.assertEqual(len(narrow(WORLDS, result.question, answer)), 2)
        with self.assertRaises(ValueError):
            narrow(WORLDS[:1], result.question, True)
        for bad in ((), ((None, None),)):
            with self.assertRaises(ValueError):
                solve(bad, Limits())

    def test_no_leveling_down(self):
        # Picking parity on one side and a nonessential axis on the other
        # would make both pay 2 even though one supplement suffices.
        self.assertIsNone(solve(WORLDS[:1], Limits(copies=2, gap=0)))
        self.assertIsNone(solve(WORLDS, Limits(gap=0)))
        self.assertIsNone(solve(WORLDS, Limits(caps=(1, 1))))
        self.assertIsNone(solve(WORLDS, Limits(spent=(3, 3))))
        self.assertIsNone(solve(WORLDS, Limits(verified=(False, False))))
        self.assertIsNone(solve(WORLDS, Limits(willing_to_answer=(False, False))))
        self.assertEqual(solve(WORLDS, Limits(verified=(True, False))).question.owner, 1)
        self.assertEqual(solve(WORLDS, Limits(willing_to_answer=(False, True))).question.owner, 1)

    def test_branch_burdens_and_prior_costs(self):
        for caps in product(range(4), repeat=2):
            for spent in ((0, 0), (1, 0), (0, 2), (2, 1)):
                for gap in range(4):
                    limits = Limits(caps=caps, spent=spent, gap=gap, horizon=2)
                    plan = solve(WORLDS, limits)
                    if plan:
                        verify_path(plan, WORLDS, limits)
        with self.assertRaises(ValueError):
            Limits(verified=(None, True))
        with self.assertRaises(ValueError):
            Limits(caps=(True, 3))

    def test_scope_is_not_blanket_consent(self):
        limits = Limits()
        scope = review_scope(WORLDS, limits, "play", "1")
        signals = tuple(Signal(scope, x, y, "yes", True, True, False)
                        for x, y in (("A", "B"), ("B", "A")))
        def status(s=signals, cases=WORLDS, lim=limits, rnd="1"):
            return review(cases, lim, "play", rnd, s)
        self.assertEqual(status(), "question review")
        self.assertEqual(status(rnd="2"), "unresolved")
        self.assertEqual(status(cases=WORLDS[:2]), "unresolved")
        self.assertEqual(status(lim=replace(limits, spent=(1, 0))), "unresolved")
        for signal in signals:
            self.assertEqual(status(signals+(replace(signal, choice="withdraw"),)), "closed")
            self.assertEqual(status(signals+(replace(signal, pressure=True),)), "blocked")
            self.assertEqual(status(signals+(replace(signal, exit_available=None),)), "unresolved")
        self.assertEqual(status(signals[:1]), "unresolved")
