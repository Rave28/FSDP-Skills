"""Reconciliation regression and finite exact checks supporting the analytic reference."""
import hashlib, itertools, math, unittest
from fractions import Fraction as F
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

class TestRecoveredAndFastExchange(unittest.TestCase):
    def test_historical_reference_present_and_linked(self):
        p=ROOT/'references/constrained-empirical-law-rate.md'
        self.assertTrue(p.is_file())
        self.assertEqual(hashlib.sha256(p.read_bytes()).hexdigest(),'adb45b2c20bdd2453a2439c6e9c787a2923a8795fbdcdc0c9ff42c0a3c8008f8')
        self.assertIn('references/constrained-empirical-law-rate.md',(ROOT/'SKILL.md').read_text())
        self.assertIn('references/grouped-large-deviations.md',(ROOT/'SKILL.md').read_text())
        self.assertIn('references/fast-exchange-limit.md',(ROOT/'SKILL.md').read_text())
    def test_rational_uniform_bound_from_exponential_lower_surrogate(self):
        # For 0<r<=1, 0<=1-r<=exp(-r)<=1/(1+r).
        # Thus a^n-(1-r)^n bounds the actual positive discrepancy.
        for r in (F(1,100),F(1,20),F(1,4),F(1,2),F(1)):
            a=1/(1+r);b=1-r
            for n in range(61):self.assertLessEqual(a**n-b**n,r)
    def test_fixed_ratio_path_nonvanishing_discrepancy(self):
        # Finite positive Taylor sum gives a strict lower bound on exp(1).
        exp_lower=sum(F(1,math.factorial(k)) for k in range(4))
        self.assertEqual(exp_lower,F(8,3))
        self.assertEqual(F(1,2)-1/exp_lower,F(1,8))
    def test_uniform_order_constraint_count(self):
        # The restored lower-bound bridge uses the exact parking count.
        for m in range(1,7):
            count=sum(all(v<=j for j,v in enumerate(sorted(word),1)) for word in itertools.product(range(1,m+1),repeat=m))
            self.assertEqual(count,(m+1)**(m-1))
