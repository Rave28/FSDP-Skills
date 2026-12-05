"""Development fixtures, not behavioral evaluation of an agent."""
import sys
import unittest
from pathlib import Path
import sympy as s
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from common_reading_envelope import analyze, x, h


class CommonReadingEnvelopeTests(unittest.TestCase):
    def test_interior_critical_parameter_is_needed(self):
        out = analyze([(1,1),(2,2),(3,'5/2')], [0,2], 4)
        self.assertEqual(out['candidate_parameters'], [0,1,2])
        vals=out['candidate_values']
        self.assertTrue(vals[1] > max(vals[0], vals[2]) or vals[1] < min(vals[0], vals[2]))
        self.assertEqual(out['lower'],min(vals))
        self.assertEqual(out['upper'],max(vals))

    def test_constant_readings_do_not_identify_h(self):
        out = analyze([(1,'2/3'),(2,'2/3'),(3,'2/3')], [0,7], 5)
        self.assertEqual(out['A_prime'],0)
        self.assertEqual(out['lower'],s.Rational(2,3))
        self.assertEqual(out['upper'],s.Rational(2,3))

    def test_exact_generalized_identity_degrees_one_to_five(self):
        for d in range(1,6):
            pts=[(i, str(s.Rational(i*i+1, i+2))) for i in range(1,d+2)]
            out=analyze(pts,[0,2],d+2)
            P=out['numerator']; R=P/(1+h*x)**d
            K=s.prod((x-i)/(-s.Integer(i)) for i,_ in pts)
            self.assertEqual(s.cancel(s.diff(R,h)-out['A_prime']*K/(1+h*x)**(d+1)),0)
            for a,b in pts:
                self.assertEqual(s.cancel(R.subs(x,a)-s.Rational(b)),0)
            for H in (s.Rational(i,10) for i in range(21)):
                val=s.cancel(R.subs({h:H,x:d+2}))
                self.assertTrue(bool(out['lower'] <= val <= out['upper']))

    def test_at_known_setting_envelope_is_single_value(self):
        out=analyze([(1,2),(2,3),(3,4),(4,7)],[0,2],3)
        self.assertEqual(out['lower'],4)
        self.assertEqual(out['upper'],4)

    def test_zero_width_interval(self):
        out=analyze([(1,2),(3,4)],[1,1],0)
        self.assertEqual(out['candidate_parameters'],[1])
        self.assertEqual(out['lower'],out['upper'])

    def test_algebraic_stationary_root_included(self):
        # Independently choose A'(h)=h^2-2, via a rational Vandermonde system.
        d=3; nodes=[1,2,3,4]
        weights=[s.prod(s.Rational(-j,i-j) for j in nodes if j!=i) for i in nodes]
        M=s.Matrix([[weights[k]*s.binomial(d,l)*nodes[k]**l for k in range(4)] for l in range(4)])
        readings=list(M.inv()*s.Matrix([10,-2,0,s.Rational(1,3)]))
        out=analyze([(i,str(r)) for i,r in zip(nodes,readings)],[0,2],5)
        self.assertIn(s.sqrt(2),out['candidate_parameters'])
        self.assertEqual(s.expand(out['A_prime']),h*h-2)

    def test_same_readings_do_not_justify_wrong_degree(self):
        # Two zero observations, but extra numerator degree makes identity fail.
        P=h*h*(x-1)*(x-2); R=P/(1+h*x)
        self.assertEqual(R.subs(x,1),0); self.assertEqual(R.subs(x,2),0)
        predicted=s.diff(P.subs(x,0),h)*(x-1)*(x-2)/(2*(1+h*x)**2)
        self.assertNotEqual(s.cancel((s.diff(R,h)-predicted).subs({x:3,h:1})),0)

    def test_extra_crossing_requires_design_candidates(self):
        out=analyze([(1,1),(2,2),(3,'14/5')],[0,1],5)
        R=out['numerator']/(1+h*x)**2
        D=s.factor(R.subs(h,0)-R.subs(h,1))
        self.assertEqual(s.cancel(D.subs(x,5)),0)
        self.assertNotEqual(s.cancel(D.subs(x,4)),0)
        self.assertNotEqual(s.cancel(D.subs(x,6)),0)
        self.assertLess(s.cancel(D.subs(x,4))*s.cancel(D.subs(x,6)),0)

    def test_bad_inputs_fail_closed(self):
        bad=[([(1,1)],[0,1],2), ([(1,1),(1,2)],[0,1],2),
             ([(0,1),(2,1)],[0,1],2), ([(1,1),(2,1)],[-1,1],2),
             ([(1,1),(2,1)],[2,1],2), ([(1,1),(2,1)],[0,1],-1),
             ([(1,1.2),(2,1)],[0,1],2), ([(1,'sqrt(2)'),(2,1)],[0,1],2),
             ([(1,'1/0'),(2,1)],[0,1],2)]
        for args in bad:
            with self.subTest(args=args), self.assertRaises(ValueError):
                analyze(*args)

if __name__=='__main__': unittest.main()
