from collections import Counter
from dataclasses import replace
from itertools import combinations, permutations, product
from pathlib import Path
import unittest
from unittest.mock import patch

from relationships.__main__ import market
from relationships.choice import Scope, Signal, pair_status, solve
from relationships.dialogue import Round, review
from relationships.observatory import check_in, fingerprint

S = Scope("collaboration", "read draft", "1")


def yes(a, b, scope=S):
    return Signal(scope, a, b, "yes", True, True, False)


def everyone(names, scope=S):
    return tuple(yes(a, b, scope) for a, b in permutations(names, 2))


class ChoiceTests(unittest.TestCase):
    def test_complete_gate_truth_table(self):
        for choice, free, exit_ok, pressure in product(
                ("yes", "no", "pause", "withdraw", "unknown"), *[(True, False, None)] * 3):
            first = Signal(S, "a", "b", choice, free, exit_ok, pressure)
            allowed = choice == "yes" and free is True and exit_ok is True and pressure is False
            for second in (yes("b", "a"), yes("a", "b")):
                self.assertEqual(pair_status(S, "a", "b", [first, second]) == "mutual-interest",
                                 allowed and second.actor == "b")

    def test_scope_is_specific(self):
        for other in (replace(S, context="romance"), replace(S, step="publish"), replace(S, round_id="2")):
            self.assertEqual(pair_status(other, "a", "b", everyone("ab")), "unresolved")

    def test_withdrawal_is_not_outvoted(self):
        for actor, peer in permutations("ab"):
            for choice in ("no", "withdraw", "pause"):
                signals = everyone("ab") + (Signal(S, actor, peer, choice),) + everyone("ab")
                result = solve(S, {"a":["b"], "b":["a"]}, {"a":1, "b":1}, signals)
                self.assertEqual(result.stable, ((),))

    def test_distinct_no_solution_and_empty_solution(self):
        sample = market(Path(__file__).resolve().parents[1] / "examples/circle.json")
        self.assertEqual(sample["stable"], ())
        self.assertEqual(len(sample["witnesses"]), 4)
        empty = solve(S, {"a":["b"], "b":[]}, {"a":1, "b":1}, everyone("ab"))
        self.assertEqual(empty.stable, ((),))

    def test_capacity_and_isolation(self):
        prefs = {"a": ["b", "c", "d"], "b":["a"], "c":["a"], "d":["a"]}
        result = solve(S, prefs, dict(a=2, b=0, c=1, d=1), everyone("abcd"))
        self.assertEqual(result.stable, ((("a","c"), ("a","d")),))

    def test_both_stable_marriage_solutions(self):
        prefs = dict(a=["x","y"], b=["y","x"], x=["b","a"], y=["a","b"])
        result = solve(S, prefs, dict.fromkeys(prefs, 1), everyone(prefs))
        self.assertEqual(set(result.stable), {(("a","x"),("b","y")), (("a","y"),("b","x"))})

    def test_malformed_and_oversized(self):
        with self.assertRaises(ValueError):
            replace(yes("a","b"), pressure=0)
        for bad in (["b","b"], ["a"], ["x"]):
            with self.assertRaises(ValueError):
                solve(S, {"a":bad,"b":[]}, dict(a=1, b=1), ())
        names = "abcdefg"
        with self.assertRaises(ValueError):
            solve(S, {p: sorted(set(names)-{p}) for p in names}, dict.fromkeys(names,1), everyone(names))

    def test_all_four_person_strict_complete_profiles(self):
        # Independent unit-capacity oracle. Any two unpaired people would block,
        # so a stable graph must be one of the three perfect matchings.
        people = "abcd"
        signals = everyone(people)
        orders = [list(permutations(q for q in people if q != p)) for p in people]
        counts = Counter()
        for profile in product(*orders):
            pref = dict(zip(people, profile))
            expected = set()
            for mate in "bcd":
                x, y = sorted(set("bcd") - {mate})
                partners = {"a":mate, mate:"a", x:y, y:x}
                better = {p: pref[p][:pref[p].index(partners[p])] for p in people}
                if not any(a in better[b] and b in better[a] for a, b in combinations(people,2)):
                    expected.add((("a",mate), (x,y)))
            result = solve(S, pref, dict.fromkeys(people,1), signals, explain=True)
            self.assertEqual(set(result.stable), expected)
            counts[len(expected)] += 1
            self.assertEqual(result.feasible_count, 10)
            self.assertEqual(len(result.witnesses), 10-len(expected))
        self.assertEqual(counts, {0:48, 1:1098, 2:150})


class DialogueTests(unittest.TestCase):
    def test_common_step_only_and_no_carryover(self):
        edit = replace(S, step="edit")
        turns = (Round("1", ("edit", "read draft"), everyone("ab")+(yes("a","b",edit),)),
                 Round("2", ("read draft",)))
        result = review(S.context, "a", "b", turns)
        self.assertEqual(result["1"]["options"], ("read draft",))
        self.assertEqual(result["2"]["state"], "hold")

    def test_exit_beats_future_offers(self):
        for actor in "ab":
            turns = (Round("0", (), exits=(actor,)), Round("1", (S.step,), everyone("ab")))
            self.assertEqual(review(S.context, "a", "b", turns),
                             {"0":{"state":"ended", "options":()}})

    def test_out_of_scope_offer(self):
        with self.assertRaises(ValueError):
            review("romance", "a", "b", (Round("1", (S.step,), everyone("ab")),))


class ObservatoryTests(unittest.TestCase):
    def test_observer_disagreement_is_not_a_vote(self):
        views = {"x":{"refusal":"supported"}, "y":{"refusal":"impaired"}, "z":{}}
        r = check_in(S,"a","b",views, consent=True, self_report="positive")
        self.assertEqual(r["observer_dependence"]["refusal"],
                         dict(disagree=[("x","y")], comparable=1, possible=3, fraction=1))
        self.assertIsNone(r["observer_dependence"]["recovery"]["fraction"])
        self.assertTrue(r["observers"]["y"]["discordance_flag"])
        self.assertEqual(r["self_report"], "positive")

    def test_optional_reporting(self):
        self.assertIsNone(fingerprint({}, consent=False))
        with self.assertRaises(ValueError):
            fingerprint({"truth":[None]*3}, consent=False)
        with self.assertRaises(ValueError):
            check_in(S,"a","b",{}, consent=False, self_report="negative")

    def test_perturbation_and_release(self):
        r = fingerprint({"boundaries":["observed","absent","observed"]}, consent=True)
        self.assertEqual(r["comparisons"]["boundaries.under_change"], "violates-expectation")
        self.assertEqual(r["comparisons"]["boundaries.after_release"], "matches-expectation")
        self.assertEqual(r["comparisons"]["truth.under_change"], "unresolved")

    def test_exam_drift(self):
        with patch.object(Path, "read_bytes", return_value=b'{}'):
            with self.assertRaisesRegex(ValueError, "pin mismatch"):
                fingerprint({}, consent=True)


class PlaygroundTests(unittest.TestCase):
    def test_demo_uses_the_engine(self):
        from relationships.playground import SCENARIOS, make_case, circles, render
        for scenario in SCENARIOS:
            rows = make_case(scenario)[-1]
            self.assertEqual(len(rows), 75)
            self.assertEqual([k for k,v in rows.items() if v == "mutual-interest"],
                             ["yes/yes/clear"])
        self.assertEqual(len(circles()), 8)
        self.assertNotIn("/*DATA*/null", render())
