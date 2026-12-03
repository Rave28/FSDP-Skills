import json,random,sys,unittest
from pathlib import Path
from fractions import Fraction as F
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from revealed_choice import solve
E=Path(__file__).resolve().parents[1]/'examples'
def example(n):return json.loads((E/n).read_text())
class TestChoice(unittest.TestCase):
 def test_consistent(self):self.assertEqual(solve(example('consistent.json'))['certificate']['status'],'AFRIAT_CERTIFICATE_VALID')
 def test_violation(self):
  o=solve(example('violation.json'));self.assertEqual(o['status'],'GARP_VIOLATION');self.assertEqual(o['cost_differences'],[-2,-2]);self.assertEqual(o['revealed_cycle'][0],o['revealed_cycle'][-1])
 def test_ties(self):
  o=solve(example('ties.json'));self.assertEqual(o['utility'][0],o['utility'][1]);self.assertEqual(o['sccs'],[[0,1]])
 def test_indirect_cycle(self):
  d={'mode':'rationalize','prices':[[2,1,3],[3,2,1],[1,3,2]],'bundles':[[1,0,0],[0,1,0],[0,0,1]]};self.assertEqual(len(solve(d)['revealed_cycle']),4)
 def test_nonexhausted_budget(self):
  d=example('ties.json');d['budgets']=[4,6]
  with self.assertRaises(ValueError):solve(d)
 def test_bad_price(self):
  d=example('consistent.json');d['prices'][0][0]=0
  with self.assertRaises(ValueError):solve(d)
 def test_negative_quantity(self):
  d=example('consistent.json');d['bundles'][0][0]=-1
  with self.assertRaises(ValueError):solve(d)
 def test_certificate_verify(self):
  d=example('consistent.json');o=solve(d);d.pop('query_bundles');d.update(mode='verify',utility=o['utility'],slopes=o['slopes']);self.assertEqual(solve(d)['status'],'AFRIAT_CERTIFICATE_VALID');d['slopes'][0]=0;self.assertEqual(solve(d)['status'],'INVALID_AFRIAT_CERTIFICATE')
 def test_strict_utility(self):
  o=solve({'mode':'rationalize','prices':[[1],[2]],'bundles':[[2],[1]]});self.assertTrue(o['revealed_strict'][0][1]);self.assertGreater(o['utility'][0],o['utility'][1])
 def test_duplicate_observations(self):
  o=solve({'mode':'rationalize','prices':[[1,2],[1,2]],'bundles':[[1,2],[1,2]]});self.assertEqual(o['utility'][0],o['utility'][1])
 def test_zero_bundle(self):self.assertEqual(solve({'mode':'rationalize','prices':[[1,2]],'bundles':[[0,0]]})['status'],'GARP_RATIONALIZED')
 def test_generated_garp(self):
  rng=random.Random(5005)
  for _ in range(150):
   n=rng.randint(2,6);p=[[rng.randint(1,5) for _ in range(3)]for _ in range(n)];x=[[rng.randint(0,6)for _ in range(3)]for _ in range(n)];D=[[sum(a*(b-c)for a,b,c in zip(p[i],x[j],x[i]))for j in range(n)]for i in range(n)];reach=[[v<=0 for v in r]for r in D]
   for k in range(n):
    for i in range(n):
     for j in range(n):reach[i][j]|=reach[i][k] and reach[k][j]
   violation=any(reach[i][j] and D[j][i]<0 for i in range(n)for j in range(n));o=solve({'mode':'rationalize','prices':p,'bundles':x});self.assertEqual(o['status']=='GARP_VIOLATION',violation)
   if not violation:
    for i in range(n):
     for j in range(n):self.assertLessEqual(o['utility'][j],o['utility'][i]+o['slopes'][i]*D[i][j])
 def test_generated_linear_utility_choices(self):
  rng=random.Random(5006)
  for _ in range(60):
   n=8;m=4;u=[rng.randint(1,6) for i in range(m)];p=[[rng.randint(1,8)for i in range(m)]for j in range(n)];budgets=[rng.randint(1,12)for i in range(n)];x=[]
   for row,b in zip(p,budgets):
    j=max(range(m),key=lambda j:F(u[j],row[j]));v=[F(0)]*m;v[j]=F(b,row[j]);x.append(v)
   self.assertEqual(solve({'mode':'rationalize','prices':p,'bundles':x,'budgets':budgets})['status'],'GARP_RATIONALIZED')
 def test_long_certificate(self):
  d={'mode':'verify','prices':[[1]],'bundles':[[1]],'utility':['1/'+str(10**180)],'slopes':[str(10**180)]};self.assertEqual(solve(d)['status'],'AFRIAT_CERTIFICATE_VALID')
 def test_unknown_field(self):
  d=example('consistent.json');d['ignore_budget']=True
  with self.assertRaises(ValueError):solve(d)
if __name__=='__main__':unittest.main()
