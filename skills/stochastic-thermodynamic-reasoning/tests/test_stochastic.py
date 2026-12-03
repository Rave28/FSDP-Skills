import json,math,random,sys,unittest
from pathlib import Path
from fractions import Fraction as F
from itertools import product
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from stochastic import solve
E=Path(__file__).resolve().parents[1]/'examples'
def example(n):return json.loads((E/n).read_text())
class TestStochastic(unittest.TestCase):
 def test_stationary(self):
  o=solve(example('stationary-cycle.json'));self.assertEqual(o['entropy_production']['terms'],[{'weight':F(1,4),'ratio':F(2)}]);self.assertEqual(o['cycle_decomposition'][0]['affinity_ratio'],8);self.assertEqual(o['cycle_decomposition'][0]['current'],F(1,12))
 def test_coarse(self):self.assertEqual(solve(example('stationary-cycle.json'))['coarse_graining']['pair_law_asymmetry']['status'],'ZERO')
 def test_continuous(self):self.assertEqual(solve(example('continuous.json'))['entropy_production']['terms'],[{'weight':F(1),'ratio':F(2)}])
 def test_detailed_balance(self):
  d={'mode':'stationary','kind':'discrete','stationary':['1/3','2/3'],'operator':[['1/3','2/3'],['1/3','2/3']]};o=solve(d);self.assertTrue(o['detailed_balance']);self.assertEqual(o['cycle_decomposition'],[])
 def test_unidirectional(self):
  d={'mode':'stationary','kind':'discrete','stationary':['1/3']*3,'operator':[[0,1,0],[0,0,1],[1,0,0]]};o=solve(d);self.assertEqual(o['entropy_production']['status'],'INFINITE');self.assertIsNone(o['cycle_decomposition'][0]['affinity_ratio'])
 def test_bad_stationary(self):
  d=example('stationary-cycle.json');d['stationary']=['1/2','1/4','1/4']
  with self.assertRaises(ValueError):solve(d)
 def test_bad_generator(self):
  d=example('continuous.json');d['operator'][0][1]=-2
  with self.assertRaises(ValueError):solve(d)
 def test_protocol_reversal(self):
  o=solve(example('reversed-protocol.json'));self.assertEqual(o['path_relative_entropy']['status'],'ZERO');self.assertEqual(o['endpoint_relative_entropy']['status'],'ZERO');self.assertEqual(o['same_forward_protocol_swapped_endpoint']['status'],'INFINITE')
 def test_reducible_stationary(self):
  d={'mode':'stationary','kind':'discrete','stationary':['1/2','1/2'],'operator':[[1,0],[0,1]]};self.assertTrue(solve(d)['detailed_balance'])
 def test_irreversible_reverse_support(self):
  d={'mode':'protocol','initial':[1,0],'forward_stages':[[[0,1],[0,1]]],'reverse_kernels_by_forward_stage':[[[1,0],[0,1]]]};self.assertEqual(solve(d)['path_relative_entropy']['status'],'INFINITE')
 def test_path_enumeration(self):
  rng=random.Random(5003)
  for _ in range(50):
   def ker():
    rows=[]
    for _ in range(2):
     a,b=rng.randint(1,5),rng.randint(1,5);rows.append([F(a,a+b),F(b,a+b)])
    return rows
   P=[ker() for _ in range(3)];Q=[ker() for _ in range(3)];p=[F(1,3),F(2,3)];o=solve({'mode':'protocol','initial':p,'forward_stages':P,'reverse_kernels_by_forward_stage':Q});last=o['forward_marginals'][-1];explicit=0.;pairs={}
   for seq in product(range(2),repeat=4):
    f=p[seq[0]];r=last[seq[-1]]
    for i in range(3):f*=P[i][seq[i]][seq[i+1]];r*=Q[i][seq[i+1]][seq[i]]
    explicit+=float(f)*math.log(float(f/r));a,b=pairs.get((seq[0],seq[-1]),(0,0));pairs[(seq[0],seq[-1])]=(a+f,b+r)
   end=sum(float(f)*math.log(float(f/r)) for f,r in pairs.values());self.assertAlmostEqual(o['path_relative_entropy']['value_nats_approx'],explicit,places=12);self.assertAlmostEqual(o['endpoint_relative_entropy']['value_nats_approx'],end,places=12);self.assertLessEqual(end,explicit+1e-12)
 def test_generated_circulation(self):
  rng=random.Random(5004)
  for _ in range(40):
   n=4;X=[[0]*n for _ in range(n)]
   for _ in range(8):
    a=rng.sample(range(n),rng.randint(2,n));w=rng.randint(1,5)
    for i,j in zip(a,a[1:]+a[:1]):X[i][j]+=w
   for i in range(n):X[i][i]+=1
   mass=sum(map(sum,X));p=[F(sum(row),mass) for row in X];M=[[F(v,sum(row)) for v in row] for row in X];o=solve({'mode':'stationary','kind':'discrete','stationary':p,'operator':M});C=[[F(0)]*n for _ in range(n)]
   for c in o['cycle_decomposition']:
    a=c['cycle']
    for i,j in zip(a,a[1:]+a[:1]):C[i][j]+=c['current']
   self.assertEqual(C,[[max(F(0),F(X[i][j]-X[j][i],mass)) for j in range(n)]for i in range(n)])
 def test_zero_prior(self):
  d={'mode':'protocol','initial':[1,0],'forward_stages':[[[1,0],[0,1]]],'reverse_kernels_by_forward_stage':[[[1,0],[0,1]]]};self.assertEqual(solve(d)['path_relative_entropy']['status'],'ZERO')
 def test_near_equal_path(self):
  z=F(1,10**100);P=[[[F(1,2)+z,F(1,2)-z],[F(1,2)-z,F(1,2)+z]]];Q=[[[F(1,2),F(1,2)],[F(1,2),F(1,2)]]];o=solve({'mode':'protocol','initial':['1/2','1/2'],'forward_stages':P,'reverse_kernels_by_forward_stage':Q})['path_relative_entropy'];self.assertEqual(o['status'],'POSITIVE_FINITE');self.assertTrue(o['value_nats_approx'] is None or o['value_nats_approx']>0)
 def test_bad_reverse_count(self):
  d=example('reversed-protocol.json');d['reverse_kernels_by_forward_stage'].pop()
  with self.assertRaises(ValueError):solve(d)
if __name__=='__main__':unittest.main()
