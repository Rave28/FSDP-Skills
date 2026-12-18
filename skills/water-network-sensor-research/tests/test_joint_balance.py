import itertools
import sys
import unittest
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from joint_balance import bounds


class JointBalance(unittest.TestCase):
    def test_shared_cut(self):
        result = bounds(4, 4, 1, 1, 0, 0, 3)
        self.assertEqual(result["loss_a"], (0, 7))
        self.assertEqual(result["loss_b"], (0, 7))
        self.assertEqual(result["total_loss"], (6, 8))

    def test_inconsistent(self):
        self.assertIsNone(bounds(-2, 0, 1, 1, 0, 0, 0))
        with self.assertRaises(ValueError):
            bounds(1, 1, -1, 0, 0, 0, 0)

    def test_fraction_and_zero(self):
        result = bounds("1/2", "1/2", "1/2", "1/2", 0, 0, "1/4")
        self.assertEqual(result["total_loss"], (0, 1))
        self.assertEqual(result["feasible_cut"], (Fraction(-1, 4), Fraction(1, 4)))

    def test_against_direct_integer_worlds(self):
        # With integer inputs every extremizing cut and nuisance value can be
        # integral by the piecewise-affine endpoint construction.
        for ra, rb, ma, mb, ea, eb, cmax in itertools.product(
            range(-1, 3), range(-1, 3), range(2), range(2),
            range(2), range(2), range(2)
        ):
            worlds = []
            for c, a, b, aerr, berr in itertools.product(
                range(-cmax, cmax+1), range(ma+1), range(mb+1),
                range(-ea, ea+1), range(-eb, eb+1)
            ):
                la, lb = ra-a-aerr-c, rb-b-berr+c
                if min(la, lb) >= 0:
                    worlds.append((la, lb, la+lb))
            result = bounds(ra, rb, ma, mb, ea, eb, cmax)
            if not worlds:
                self.assertIsNone(result)
            else:
                for i, key in enumerate(("loss_a", "loss_b", "total_loss")):
                    self.assertEqual(result[key],
                                     (min(w[i] for w in worlds), max(w[i] for w in worlds)))


if __name__ == "__main__":
    unittest.main()
