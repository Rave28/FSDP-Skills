import sys,unittest,random,copy,itertools,json
from pathlib import Path
from fractions import Fraction as F
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from hitting_importance import solve

def case():return {'P':[['3/4','1/4'],[0,1]],'initial_state':0,'target':[1],'horizon':2}
class TestHitting(unittest.TestCase):
 def test_exact_conditioning(self):
  o=solve(case());self.assertEqual(o['event_probability'],F(7,16));self.assertEqual(o['conditional_proposal'][0][0],[F(3,7),F(4,7)]);self.assertEqual(o['optimal']['second_moment'],F(49,256));self.assertEqual(o['optimal']['variance'],0)
 def test_nominal_variance(self):
  o=solve(case());self.assertEqual(o['nominal']['second_moment'],F(7,16));self.assertEqual(o['nominal']['variance'],F(63,256))
 def test_missing_support(self):
  d=case();d['proposal']=[[[1,0],[0,1]],[[0,1],[0,1]]];o=solve(d);self.assertEqual(o['supplied']['status'],'EVENT_SUPPORT_MISSING');self.assertEqual(o['supplied']['witness']['path'],[0,1]);self.assertIsNone(o['supplied']['variance'])
 def test_off_event_paths_can_be_omitted(self):
  d=case();d['proposal']=[[["3/7","4/7"],[0,1]],[[0,1],[0,1]]];o=solve(d);self.assertEqual(o['supplied']['variance'],0)
 def test_zero_and_certain_event(self):
  d=case();d['horizon']=0;o=solve(d);self.assertEqual(o['event_probability'],0);self.assertIsNone(o['conditional_proposal'])
  d['initial_state']=1;o=solve(d);self.assertEqual(o['event_probability'],1);self.assertEqual(o['optimal']['variance'],0)
 def test_hit_stops_even_nonabsorbing_target(self):
  d=case();d['P'][1]=[1,0];self.assertEqual(solve(d)['event_probability'],F(7,16))
 def test_q_only_edges_and_unreachable_rows(self):
  d={'P':[[0,1,0],[0,1,0],[0,0,1]],'initial_state':0,'target':[1],'horizon':1,'proposal':[[['0','1/2','1/2'],[1,0,0],[1,0,0]]]}
  o=solve(d);self.assertEqual(o['supplied']['second_moment'],2);self.assertEqual(o['supplied']['variance'],1)
 def test_validation(self):
  for k,v in [('horizon',-1),('target',[]),('P',[[1,1],[0,1]]),('initial_state',True),('proposal',[]),('P',[['1e-99999999999',1],[0,1]])]:
   d=case();d[k]=v
   with self.assertRaises(ValueError):solve(d)
 def test_independent_stopped_path_enum(self):
  rng=random.Random(60622)
  for _ in range(50):
   n=3;H=3
   def ker():
    out=[]
    for i in range(n):
     a=[rng.randrange(1,6) for _ in range(n)];out.append([str(F(x,sum(a))) for x in a])
    return out
   P=ker();Q=[ker() for _ in range(H)];d={'P':P,'initial_state':0,'target':[2],'horizon':H,'proposal':Q};o=solve(d);mass=second=F(0)
   for t in range(1,H+1):
    for pre in itertools.product(range(2),repeat=t-1):
     path=(0,*pre,2);p=q=F(1)
     for i,(a,b) in enumerate(zip(path,path[1:])):p*=F(P[a][b]);q*=F(Q[i][a][b])
     mass+=p;second+=p*p/q
   self.assertEqual(o['event_probability'],mass);self.assertEqual(o['supplied']['second_moment'],second);self.assertEqual(o['supplied']['variance'],second-mass*mass);self.assertEqual(o['optimal']['variance'],0)
if __name__=='__main__':unittest.main()
