#!/usr/bin/env python3
"""Local deterministic tests for the exact linear identifiability helper."""
import unittest
from sympy import Matrix, Rational

from rowspace_target import solve


class RowSpaceTests(unittest.TestCase):
    def test_overlap_complete(self):
        out = solve({"matrix": [[1,1,0],[0,1,1],[1,0,1]],
                     "target": [1,1,1], "observations": [5,8,7]})
        self.assertTrue(out["identifiable"])
        self.assertEqual(out["recovery_weights"], ["1/2", "1/2", "1/2"])
        self.assertEqual(out["recovered_target"], "10")

    def test_incomplete(self):
        A = Matrix([[1,1,0],[0,1,1]])
        t = Matrix([1,1,1])
        out = solve({"matrix": [[1,1,0],[0,1,1]], "target": [1,1,1]})
        self.assertFalse(out["identifiable"])
        v = Matrix([Rational(x) for x in out["ambiguity_vector"]])
        self.assertEqual(A*v, Matrix([0,0]))
        self.assertNotEqual((t.T*v)[0], 0)

    def test_identity(self):
        out = solve({"matrix": [[1,0],[0,1]], "target": [4,3], "observations": [6,7]})
        self.assertTrue(out["identifiable"])
        self.assertEqual(out["recovered_target"], "45")

    def test_fractional(self):
        out = solve({"matrix": [["1/3", "1/2"]], "target": ["2/3", 1], "observations": [6]})
        self.assertTrue(out["identifiable"])
        self.assertEqual(out["recovery_weights"], ["2"])
        self.assertEqual(out["recovered_target"], "12")

    def test_zero_target(self):
        out = solve({"matrix": [[0,0]], "target": [0,0], "observations": [0]})
        self.assertTrue(out["identifiable"])
        self.assertEqual(out["recovered_target"], "0")

    def test_inconsistent_redundant_data(self):
        out = solve({"matrix": [[1],[1]], "target": [1], "observations": [2,3]})
        self.assertTrue(out["identifiable"])
        self.assertFalse(out["observations_consistent"])
        self.assertEqual(out["status"], "INCONSISTENT_DATA")
        self.assertNotIn("recovered_target", out)

    def test_zero_map_inconsistent_data(self):
        out = solve({"matrix": [[0,0]], "target": [0,0], "observations": [4]})
        self.assertEqual(out["status"], "INCONSISTENT_DATA")
        self.assertNotIn("recovered_target", out)

    def test_ambiguous_branch_validates_data(self):
        for data in [[], [True], [0.2], ["1/0"]]:
            with self.assertRaises((ValueError, TypeError, ZeroDivisionError)):
                solve({"matrix": [[1,1]], "target": [1,0], "observations": data})

    def test_ambiguous_consistent_witnesses(self):
        out = solve({"matrix": [[1,1]], "target": [1,0], "observations": [3]})
        x = Matrix([Rational(v) for v in out["compatible_state"]])
        y = Matrix([Rational(v) for v in out["alternative_state"]])
        self.assertEqual(Matrix([[1,1]])*x, Matrix([3]))
        self.assertEqual(Matrix([[1,1]])*y, Matrix([3]))
        self.assertNotEqual(x[0],y[0])

    def test_ambiguous_inconsistent_data(self):
        out = solve({"matrix": [[1,1],[2,2]], "target": [1,0], "observations": [3,7]})
        self.assertFalse(out["identifiable"])
        self.assertEqual(out["status"], "INCONSISTENT_DATA")
        self.assertNotIn("compatible_state", out)

    def test_nonfinite_and_nonobject(self):
        for v in ["1/0", "nan", "oo", False, 0.5]:
            with self.assertRaises((ValueError, TypeError, ZeroDivisionError)):
                solve({"matrix": [[v]], "target": [1]})
        with self.assertRaises(ValueError):
            solve([])

    def test_invalid_matrix(self):
        with self.assertRaises(ValueError):
            solve({"matrix": [[1,2],[1]], "target": [1,2]})
        with self.assertRaises(ValueError):
            solve({"matrix": [[1,2]], "target": [0.3,1]})

    def test_invalid_observation_size(self):
        with self.assertRaises(ValueError):
            solve({"matrix": [[1,2]], "target": [1,2], "observations": [1,2]})

    def test_redundant_rows(self):
        out = solve({"matrix": [[1,1],[2,2]], "target": [2,2], "observations": [4,8]})
        self.assertTrue(out["identifiable"])
        self.assertEqual(out["recovered_target"], "8")


if __name__ == "__main__":
    unittest.main()
