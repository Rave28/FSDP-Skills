import sys,unittest,random,itertools,math
from pathlib import Path
from fractions import Fraction as F
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from observed_path import solve
from stochastic import solve as old

def cycle():
 n=6;P=[[str(F(3,4) if j==(i+1)%n else F(1,4) if j==(i-1)%n else 0) for j in range(n)] for i in range(n)]
 return {'initial':['1/6']*n,'forward_stages':[P]*5,'reverse_kernels_by_forward_stage':[P]*5,'groups':list('001011')}
class TestObserved(unittest.TestCase):
 def test_pair_symmetry_longer_asymmetry(self):
  o=solve(cycle());self.assertEqual(o['prefixes'][1]['status'],'ZERO');self.assertEqual(o['observed_path_relative_entropy']['status'],'POSITIVE_FINITE');self.assertGreater(o['first_nonzero_prefix_length'],2)
 def test_identity_and_constant_partition(self):
  d=cycle();d['groups']=[str(i) for i in range(6)];o=solve(d);self.assertEqual(o['conditional_hidden_relative_entropy']['status'],'ZERO');self.assertEqual(o['observed_path_relative_entropy']['terms'],o['fine_path_relative_entropy']['terms'])
  d['groups']=['x']*6;o=solve(d);self.assertEqual(o['observed_path_relative_entropy']['status'],'ZERO');self.assertEqual(o['conditional_hidden_relative_entropy']['status'],'POSITIVE_FINITE')
 def test_hidden_infinity(self):
  d={'initial':[1,0],'forward_stages':[[[0,1],[0,1]]],'reverse_kernels_by_forward_stage':[[[1,0],[0,1]]],'groups':['x','x']}
  o=solve(d);self.assertEqual(o['fine_path_relative_entropy']['status'],'INFINITE');self.assertEqual(o['observed_path_relative_entropy']['status'],'ZERO');self.assertEqual(o['conditional_hidden_relative_entropy']['status'],'INFINITE')
 def test_both_infinite(self):
  d={'initial':[1,0],'forward_stages':[[[0,1],[0,1]]],'reverse_kernels_by_forward_stage':[[[1,0],[0,1]]],'groups':['x','y']}
  o=solve(d);self.assertEqual(o['observed_path_relative_entropy']['status'],'INFINITE');self.assertEqual(o['conditional_hidden_relative_entropy']['status'],'NOT_RESOLVED_BOTH_INFINITE')
 def test_nonstationary_reversal(self):
  d={'initial':[1,0],'forward_stages':[[[0,1],[0,1]]],'reverse_kernels_by_forward_stage':[[[1,0],[1,0]]],'groups':['x','y']};o=solve(d);self.assertEqual(o['fine_path_relative_entropy']['status'],'ZERO');self.assertIsNone(o['first_nonzero_prefix_length'])
 def test_limits_and_validation(self):
  d=cycle();d['path_limit']=2;self.assertEqual(solve(d)['status'],'SEARCH_LIMIT')
  for k,v in [('groups',['x']),('initial',[1,1]),('reverse_kernels_by_forward_stage',[])]:
   d=cycle();d[k]=v
   with self.assertRaises(ValueError):solve(d)
 def test_independent_enumeration(self):
  rng=random.Random(60623)
  for _ in range(40):
   n=3;H=2
   def ker():
    x=[]
    for i in range(n):
     a=[rng.randrange(1,5) for j in range(n)];x.append([F(v,sum(a)) for v in a])
    return x
   P=[ker() for t in range(H)];Q=[ker() for t in range(H)];p=[F(1,3)]*n;g=['a','b','b'];d={'initial':p,'forward_stages':P,'reverse_kernels_by_forward_stage':Q,'groups':g};o=solve(d);last=p
   for K in P:last=[sum(last[i]*K[i][j] for i in range(n)) for j in range(n)]
   a={};b={};fine=0.
   for x in itertools.product(range(n),repeat=H+1):
    f=p[x[0]];r=last[x[-1]]
    for t in range(H):f*=P[t][x[t]][x[t+1]];r*=Q[t][x[t+1]][x[t]]
    z=tuple(g[i] for i in x);a[z]=a.get(z,0)+f;b[z]=b.get(z,0)+r;fine+=float(f)*math.log(float(f/r))
   obs=sum(float(m)*math.log(float(m/b[z])) for z,m in a.items());self.assertAlmostEqual(o['fine_path_relative_entropy']['value_nats_approx'],fine,places=12);self.assertAlmostEqual(o['observed_path_relative_entropy']['value_nats_approx'],obs,places=12);self.assertAlmostEqual(o['conditional_hidden_relative_entropy']['value_nats_approx'],fine-obs,places=12)
if __name__=='__main__':unittest.main()
