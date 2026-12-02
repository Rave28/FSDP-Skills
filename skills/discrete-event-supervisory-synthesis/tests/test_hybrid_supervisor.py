import unittest,sys,pathlib,json,random
from fractions import Fraction as F
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'scripts'))
from hybrid_supervisor import run

def example(n):return json.loads((pathlib.Path(__file__).resolve().parents[1]/'examples'/n).read_text())
class HybridTests(unittest.TestCase):
 def test_flow_jump(self):
  r=run(example('hybrid-flow-jump.json'));self.assertEqual(r['status'],'CERTIFIED_REACH_AVOID');self.assertEqual(r['initial_worst_steps'],3)
 def test_adversary(self):self.assertEqual(run(example('hybrid-adversary.json'))['status'],'NOT_CERTIFIED_ON_PARTITION')
 def test_deadline(self):
  d=example('hybrid-flow-jump.json');d['horizon']=2;self.assertEqual(run(d)['status'],'NOT_CERTIFIED_ON_PARTITION')
 def test_partial_guard(self):
  d=example('hybrid-flow-jump.json');d['actions'][0]['guard']=['1/2',3];self.assertEqual(run(d)['status'],'NOT_CERTIFIED_ON_PARTITION')
 def test_negative_reset(self):
  d={'modes':{'a':{'breakpoints':[0,1,2],'safe':[0,2]},'b':{'breakpoints':[0,1,2],'safe':[0,2],'goal':[0,2]}},'actions':[{'name':'invert','mode':'a','guard':[0,2],'outcomes':[{'kind':'jump','to':'b','a':-1,'b':2,'disturbance':[0,0]}]}],'initial':{'mode':'a','interval':[0,2]},'horizon':1};r=run(d);self.assertEqual(r['policy']['a:0']['outcomes'][0]['image'],(1,2));self.assertEqual(r['initial_worst_steps'],1)
 def test_unsafe(self):
  d=example('hybrid-flow-jump.json');d['actions'][0]['outcomes'][0]['b']=10;self.assertEqual(run(d)['rejected_actions']['warm:0']['advance'],'unsafe image')
 def test_invalid_flow(self):
  d=example('hybrid-flow-jump.json');d['actions'][0]['outcomes'][0]['a']=2
  with self.assertRaises(ValueError):run(d)
 def test_boundary_conservatism(self):
  d={'modes':{'a':{'breakpoints':[0,1,2],'safe':[0,2],'goal':[1,2]}},'actions':[],'initial':{'mode':'a','interval':[1,1]},'horizon':0};r=run(d);self.assertEqual(r['status'],'NOT_CERTIFIED_ON_PARTITION');self.assertIn('a:0',r['initial_cells'])
 def test_generated_concrete_replays(self):
  rng=random.Random(121)
  for _ in range(50):
   d=example('hybrid-flow-jump.json');d['actions'][0]['outcomes'][0]['b']=str(F(rng.randint(6,8),4));r=run(d)
   self.assertEqual(r['status'],'CERTIFIED_REACH_AVOID');by={a['name']:a for a in d['actions']}
   for _ in range(20):
    m='warm';x=F(rng.randint(1,9),10)
    for t in range(r['initial_worst_steps']+1):
     # At any shared boundary choose worst ranked intersecting cell.
     possible=[s for s,c in r['cells'].items() if c['mode']==m and c['interval'][0]<=x<=c['interval'][1]];s=max(possible,key=lambda s:r['ranks'][s]);rank=r['ranks'][s]
     if rank==0:break
     a=by[r['policy'][s]['action']];self.assertTrue(F(a['guard'][0])<=x<=F(a['guard'][1]));o=rng.choice(a['outcomes']);w0,w1=map(F,o['disturbance']);w=w0+(w1-w0)*F(rng.randint(0,10),10);xx=F(o['a'])*x+F(o['b'])+w
     if o['kind']=='flow':self.assertTrue(all(F(d['modes'][m]['safe'][0])<=z<=F(d['modes'][m]['safe'][1]) for z in [x,xx]))
     m=o['to'];x=xx;self.assertTrue(F(d['modes'][m]['safe'][0])<=x<=F(d['modes'][m]['safe'][1]));self.assertTrue(all(r['ranks'][q]<rank for q,c in r['cells'].items() if c['mode']==m and c['interval'][0]<=x<=c['interval'][1]))
    self.assertEqual(m,'done')
if __name__=='__main__':unittest.main()
