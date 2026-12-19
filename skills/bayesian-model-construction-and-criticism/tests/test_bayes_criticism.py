import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
import bayes_criticism as bc


class FiberTests(unittest.TestCase):
    def test_example_envelope_exact(self):
        out = bc.fiber({"groups": [
            {"prior": "1/2", "likelihood": "1/4", "targets": ["0", "1"]},
            {"prior": "1/2", "likelihood": "3/4", "targets": ["1/3", "2/3"]},
        ]})
        self.assertEqual(out["status"], "EXACT_CONDITIONAL_ENVELOPE")
        self.assertEqual(out["evidence"], "1/2")
        self.assertEqual(out["posterior_class_masses"], ["1/4", "3/4"])
        self.assertEqual((out["lower"], out["upper"]), ("1/4", "3/4"))

    def test_single_class_collapses_to_target_range(self):
        out = bc.fiber({"groups": [{"prior": "1", "likelihood": "2", "targets": ["-1", "5"]}]})
        self.assertEqual((out["lower"], out["upper"]), ("-1", "5"))

    def test_zero_evidence_rejected(self):
        with self.assertRaises(ValueError):
            bc.fiber({"groups": [{"prior": "1", "likelihood": "0", "targets": ["1"]}]})

    def test_prior_masses_must_sum_to_one(self):
        with self.assertRaises(ValueError):
            bc.fiber({"groups": [{"prior": "1/3", "likelihood": "1", "targets": ["1"]}]})

    def test_floats_rejected(self):
        with self.assertRaises(ValueError):
            bc.fiber({"groups": [{"prior": 0.5, "likelihood": "1", "targets": ["1"]}]})


class BridgeTests(unittest.TestCase):
    def test_example_exact(self):
        out = bc.bridge({"n": 1000, "mean": "1", "tau": "1/50"})
        self.assertEqual(out["observable_posterior_mean"], "1000/1001")
        self.assertEqual(out["training_bayes_factor"], "1")
        self.assertEqual(out["plus_target_mean"], "1000/1001")
        self.assertEqual(out["minus_target_mean"], "-1000/1001")

    def test_nonpositive_tau_rejected(self):
        with self.assertRaises(ValueError):
            bc.bridge({"n": 10, "mean": "0", "tau": "0"})


class ContrastTests(unittest.TestCase):
    def test_example_distinguishable(self):
        out = bc.contrast({"A": [[1, -3], [1, -1], [1, 1], [1, 3]],
                           "d": [1, -1, -1, 1],
                           "variance": ["1/30"] * 4})
        self.assertEqual(out["status"], "DISTINGUISHABLE")
        self.assertEqual(out["noncentrality_squared"], "120")
        self.assertEqual(out["nuisance_rank"], 2)

    def test_shift_inside_nuisance_span_has_no_signal(self):
        out = bc.contrast({"A": [[1], [1]], "d": [1, 1], "variance": ["1", "1"]})
        self.assertEqual(out["status"], "NO_NUISANCE_FREE_SIGNAL")
        self.assertEqual(out["noncentrality_squared"], "0")

    def test_nonpositive_variance_rejected(self):
        with self.assertRaises(ValueError):
            bc.contrast({"A": [[1]], "d": [1], "variance": ["0"]})


if __name__ == "__main__":
    unittest.main()
