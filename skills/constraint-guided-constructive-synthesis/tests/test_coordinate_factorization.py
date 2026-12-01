import unittest,sys,pathlib,json,random
import sympy as sp
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'scripts'))
from coordinate_factorization import run

def example(n):return json.loads((pathlib.Path(__file__).resolve().parents[1]/'examples'/n).read_text())
def terms(p,x):return [{'powers':list(k),'coefficient':str(c)} for k,c in sp.Poly(p,*x).terms() if c]
class CoordinateTests(unittest.TestCase):
 def test_hidden(self):
  r=run(example('hidden-coordinates.json'));self.assertEqual(r['coordinate_dimension'],2);self.assertEqual(r['invariant_directions'],[['-1','1','1']]);self.assertEqual(r['coordinate_matrix'],[['1','0','1'],['0','1','-1']])
 def test_constant(self):self.assertEqual(run(example('constant-coordinates.json'))['coordinate_dimension'],0)
 def test_cancellation(self):
  d={'variables':['x'],'polynomials':[[{'powers':[1],'coefficient':1},{'powers':[1],'coefficient':-1}]]};self.assertEqual(run(d)['coordinate_dimension'],0)
 def test_full_rank(self):
  x,y=sp.symbols('x y');r=run({'variables':['x','y'],'polynomials':[terms(x*y,(x,y))]});self.assertEqual(r['coordinate_dimension'],2)
 def test_joint_outputs(self):
  x,y=sp.symbols('x y');r=run({'variables':['x','y'],'polynomials':[terms(x+y,(x,y)),terms(x-y,(x,y))]});self.assertEqual(r['coordinate_dimension'],2)
 def test_single_nonlinear_coordinate(self):
  x,y=sp.symbols('x y');r=run({'variables':['x','y'],'polynomials':[terms((2*x+3*y)**4,(x,y))]});self.assertEqual(r['coordinate_dimension'],1)
 def test_degree(self):
  with self.assertRaises(ValueError):run({'variables':['x','y'],'polynomials':[[{'powers':[3,2],'coefficient':1}]]})
 def test_duplicate_names(self):
  with self.assertRaises(ValueError):run({'variables':['x','x'],'polynomials':[[]]})
 def test_generated_coordinate_ranks(self):
  rng=random.Random(122);x=sp.symbols('x0:4');X=sp.Matrix(x)
  for _ in range(40):
   B=sp.Matrix([[rng.randint(-2,2) for j in range(4)] for i in range(rng.randint(1,3))]);z=B*X;P=[sum(v**2 for v in z)]+[v**3 for v in z[:1]];r=run({'variables':list(map(str,x)),'polynomials':[terms(p,x) for p in P]});self.assertEqual(r['coordinate_dimension'],B.rank());C=sp.Matrix([[sp.Rational(t) for t in row] for row in r['coordinate_matrix']]) if r['coordinate_dimension'] else sp.zeros(0,4);self.assertEqual(B.col_join(C).rank(),B.rank())
if __name__=='__main__':unittest.main()
