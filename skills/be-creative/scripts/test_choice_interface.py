"""Declared finite choice models; not a creative-performance benchmark."""
import itertools
import unittest
from choice_interface import analyze


TRIANGLE = {"A": ["p", "q"], "B": ["q", "r"], "C": ["p", "r"]}


class ChoiceInterfaceTests(unittest.TestCase):
    def test_pairwise_compatibility_does_not_give_common_choice(self):
        r = analyze(TRIANGLE, {w: ["same"] for w in TRIANGLE})
        self.assertEqual(r["common_actions"], [])
        self.assertEqual(r["observations"]["same"]["conflict"], ["A", "B", "C"])
        self.assertFalse(r["observation_policy_feasible"])

    def test_two_label_menu_is_sufficient_with_informed_encoder(self):
        r = analyze(TRIANGLE)
        self.assertEqual(r["minimum_menu_size"], 2)
        self.assertIsNone(r["observation_policy_feasible"])
        for w, a in r["informed_encoder"].items():
            self.assertIn(a, TRIANGLE[w])

    def test_one_bit_observation_without_full_world_identity(self):
        r = analyze(TRIANGLE, {"A": ["left"], "B": ["left"], "C": ["right"]})
        self.assertTrue(r["observation_policy_feasible"])
        self.assertEqual(r["observation_policy"], {"left": "q", "right": "p"})

    def test_shared_erasure_destroys_guarantee(self):
        r = analyze(TRIANGLE, {"A": ["left", "lost"], "B": ["left", "lost"], "C": ["right", "lost"]})
        self.assertFalse(r["observation_policy_feasible"])
        self.assertIsNone(r["observation_policy"])
        self.assertEqual(r["observations"]["lost"]["conflict"], ["A", "B", "C"])
        self.assertEqual(r["observations"]["left"]["common_actions"], ["q"])

    def test_overlap_can_be_harmless(self):
        r = analyze({"A": ["p", "q"], "B": ["q"]}, {"A": ["x", "y"], "B": ["y"]})
        self.assertTrue(r["observation_policy_feasible"])
        self.assertEqual(r["minimum_menu_size"], 1)

    def test_uncovered_world_requires_new_mechanism(self):
        r = analyze({"A": ["p"], "B": []})
        self.assertEqual(r["uncovered_worlds"], ["B"])
        self.assertIsNone(r["minimum_menu_size"])
        self.assertIsNone(r["informed_encoder"])

    def test_minimal_conflict_drops_irrelevant_world(self):
        r = analyze({**TRIANGLE, "D": ["p", "q", "r"]}, {w: ["same"] for w in (*TRIANGLE, "D")})
        self.assertEqual(r["observations"]["same"]["conflict"], ["A", "B", "C"])

    def test_invalid_and_incomplete_signals_rejected(self):
        for s in ({"A": ["x"]}, {"A": ["x"], "B": ["x"], "C": []}, {"A": "x", "B": ["x"], "C": ["x"]}):
            with self.subTest(s=s), self.assertRaises(ValueError):
                analyze(TRIANGLE, s)

    def test_empty_model_and_duplicate_labels_rejected(self):
        for a in ({}, {"A": ["p", "p"]}, {"A": [True]}, {"A": "p"}):
            with self.subTest(a=a), self.assertRaises(ValueError):
                analyze(a)

    def test_declared_search_bound(self):
        with self.assertRaises(ValueError):
            analyze({"A": [str(i) for i in range(17)]})

    def test_all_343_nonempty_action_set_models_against_assignment_oracle(self):
        subsets = [list(s) for k in range(1, 4) for s in itertools.combinations("pqr", k)]
        for sets in itertools.product(subsets, repeat=3):
            a = dict(zip("ABC", sets))
            # Directly enumerate complete world-conditioned assignments,
            # not the implementation's subset/hitting-set search.
            oracle = min(len(set(choice)) for choice in itertools.product(*sets))
            r = analyze(a)
            self.assertEqual(r["minimum_menu_size"], oracle)
            self.assertTrue(all(v in a[k] for k, v in r["informed_encoder"].items()))


    def test_all_9261_two_label_models_against_decoder_oracle(self):
        subsets = [list(s) for k in range(1, 4) for s in itertools.combinations("pqr", k)]
        outcomes = [["x"], ["y"], ["x", "y"]]
        for sets in itertools.product(subsets, repeat=3):
            a = dict(zip("ABC", sets))
            for labels in itertools.product(outcomes, repeat=3):
                s = dict(zip("ABC", labels))
                oracle = any(all(d[label] in a[w] for w in a for label in s[w])
                             for vals in itertools.product("pqr", repeat=2)
                             for d in [dict(zip("xy", vals))])
                r = analyze(a, s)
                self.assertEqual(r["observation_policy_feasible"], oracle)
                if oracle:
                    self.assertTrue(all(r["observation_policy"][label] in a[w]
                                        for w in a for label in s[w]))


if __name__ == "__main__":
    unittest.main()
