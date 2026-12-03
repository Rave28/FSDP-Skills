import unittest,sys,pathlib,json,random,itertools
from fractions import Fraction as F
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'scripts'))
from coalition import run

def example(n):return json.loads((pathlib.Path(__file__).resolve().parents[1]/'examples'/n).read_text())
def verify(c):
 A=[[F(v) for v in row] for row in c['A']];b=list(map(F,c['b']));x=list(map(F,c['primal']));y=list(map(F,c['dual']));z=list(map(F,c['c']))
 assert all(sum(a*t for a,t in zip(row,x))<=t for row,t in zip(A,b));assert all(v>=0 for v in y);assert [sum(A[i][j]*y[i] for i in range(len(y))) for j in range(len(z))]==z;assert sum(a*t for a,t in zip(z,x))==sum(a*t for a,t in zip(b,y))==F(c['maximum_negative_epsilon'])
class CoalitionTests(unittest.TestCase):
 def test_empty_core(self):
  r=run(example('empty-core.json'));self.assertEqual(r['epsilon'],'1/3');self.assertFalse(r['shapley']['in_core']);verify(r['certificate'])
 def test_stable(self):
  r=run(example('stable-core.json'));self.assertEqual(r['status'],'CORE_NONEMPTY');self.assertTrue(r['least_core']['in_core']);verify(r['certificate'])
 def test_individual_options(self):self.assertEqual(run(example('outside-options.json'))['status'],'NO_INDIVIDUALLY_RATIONAL_EFFICIENT_ALLOCATION')
 def test_submitted_block(self):self.assertEqual(run(example('empty-core.json'))['submitted']['blocking_coalitions'],['A,C','B,C'])
 def test_two_player(self):
  r=run({'players':['A','B'],'values':{'':0,'A':-1,'B':0,'A,B':0}});self.assertEqual(r['epsilon'],'0');verify(r['certificate'])
 def test_missing_coalition(self):
  d=example('empty-core.json');del d['values']['A,B'];
  with self.assertRaises(ValueError):run(d)
 def test_empty_value(self):
  d=example('empty-core.json');d['values']['']=1
  with self.assertRaises(ValueError):run(d)
 def test_additive_four(self):
  p=list('ABCD');v={','.join(p[i] for i in range(4) if m>>i&1):sum(i+1 for i in range(4) if m>>i&1) for m in range(16)};r=run({'players':p,'values':v});self.assertEqual(r['shapley']['allocation'],['1','2','3','4']);self.assertEqual(r['epsilon'],'0');verify(r['certificate'])
 def test_generated_three_player_formula(self):
  rng=random.Random(118)
  for _ in range(35):
   s=[rng.randint(-2,3) for i in range(3)];T=rng.randrange(6);ds=[rng.randint(-3,9) for i in range(3)];v={'':0,'A':s[0],'B':s[1],'C':s[2],'A,B':s[0]+s[1]+ds[0],'A,C':s[0]+s[2]+ds[1],'B,C':s[1]+s[2]+ds[2],'A,B,C':sum(s)+T};r=run({'players':list('ABC'),'values':v});e=max(F(0),max(F(d-T) for d in ds),F(sum(ds)-2*T,3));self.assertEqual(F(r['epsilon']),e);verify(r['certificate'])
 def test_grand_value_repair(self):
  d=example('empty-core.json');d['compute_uplift']=True;r=run(d)['grand_value_repair'];self.assertEqual(r['minimum_additional_grand_value'],'1/2');self.assertEqual(r['allocation'],['1/2']*3);c=r['certificate'];verify({**c,'maximum_negative_epsilon':c['objective']})
 def test_grand_value_repair_with_ir_obstruction(self):
  d=example('outside-options.json');d['compute_uplift']=True;r=run(d);self.assertEqual(r['grand_value_repair']['minimum_additional_grand_value'],'1')
if __name__=='__main__':unittest.main()
