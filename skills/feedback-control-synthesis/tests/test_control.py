import sys,json,unittest,random,itertools
from pathlib import Path
import sympy as s
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from control import run,pole_gain

def example(n):return json.loads((ROOT/'examples'/n).read_text())
class Control(unittest.TestCase):
    def test_servo(self):
        o=run(example('servo.json'));self.assertEqual(o['state_feedback'],[s.Rational(1,4),1]);self.assertEqual(o['observer_gain'],[s.Rational(3,2),s.Rational(9,16)])
        self.assertEqual(o['equilibrium_state'],[2,0]);self.assertEqual(o['equilibrium_input'],0)
    def test_tube(self):
        o=run(example('tube.json'))['tube'];self.assertEqual(o['absolute_input_bound'],s.Rational(1,10));self.assertEqual(o['status'],'CERTIFIED_INPUT_LIMIT')
    def test_saturation_unresolved(self):self.assertEqual(run(example('saturation-unresolved.json'))['tube']['status'],'BOUND_EXCEEDS_LIMIT_NOT_INFEASIBILITY')
    def test_uncontrollable(self):
        d=example('servo.json');d['B']=[1,0]
        with self.assertRaises(ValueError):run(d)
    def test_unobservable(self):
        d=example('servo.json');d['C']=[0,1]
        with self.assertRaises(ValueError):run(d)
    def test_unstable_target(self):
        d=example('servo.json');d['poles']=[1,0]
        with self.assertRaises(ValueError):run(d)
    def test_reference_no_unique(self):
        d={'A':[[0,1],[0,0]],'B':[0,1],'C':[1,-1],'poles':[0,0],'observer_poles':[0,0],'reference':1}
        with self.assertRaises(ValueError):run(d)
    def test_block_limit(self):
        d=example('tube.json');d['tube']['max_block']=1
        self.assertEqual(run(d)['tube']['status'],'NO_CERTIFICATE_WITHIN_BLOCK_LIMIT')
    def test_generated_poles(self):
        r=random.Random(57);z=s.Symbol('z');accepted=0
        for i in range(36):
            A=s.Matrix([[r.randint(-3,3) for _ in range(2)] for _ in range(2)]);B=s.Matrix([r.randint(-2,2),r.randint(-2,2)])
            if s.Matrix.hstack(B,A*B).det()==0:continue
            p=[s.Rational(r.randint(-3,3),4) for _ in range(2)];K=pole_gain(A,B,p);M=A-B*K
            self.assertEqual(s.trace(M),sum(p));self.assertEqual(M.det(),s.prod(p));accepted+=1
        self.assertGreaterEqual(accepted,20)
    def test_tube_exhaustive_one_block(self):
        d=example('tube.json');o=run(d);t=o['tube'];M=s.Matrix(o['augmented']);G=s.Matrix([[1,0],[1,-s.Rational(3,4)]]);U=s.Matrix([[-s.Rational(1,2),s.Rational(1,2)]])
        a=t['block_radius'];eps=s.Rational(1,100)
        for signs in itertools.product([-1,1],repeat=6):
            x=s.Matrix([a*signs[0],a*signs[1]])
            for k in range(2):
                self.assertLessEqual(abs((U*x)[0]),t['input_deviation_bound'])
                x=M*x+G*s.Matrix([eps*signs[2+2*k],eps*signs[3+2*k]])
            self.assertLessEqual(max(abs(v) for v in x),a)
    def test_input_equilibrium(self):
        d=example('tube.json');d['A']=[[0]];d['reference']=2;d['tube']['input_limit']=1
        o=run(d);self.assertEqual(o['equilibrium_input'],2);self.assertEqual(o['tube']['status'],'BOUND_EXCEEDS_LIMIT_NOT_INFEASIBILITY')
    def test_bad_shape(self):
        d=example('servo.json');d['C']=[1]
        with self.assertRaises(ValueError):run(d)
