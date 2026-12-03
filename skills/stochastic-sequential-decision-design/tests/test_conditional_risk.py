import sys,json,unittest,copy,random,itertools
from pathlib import Path
from fractions import Fraction as F
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from conditional_risk import solve
from belief_policy import solve as inherited
E=Path(__file__).resolve().parents[1]/'examples'
def case():
 # A known initial state. Probe can yield an observable absorbing failure.
 row=lambda n,o,p,r:{'next':n,'observation':o,'p':p,'reward':r}
 return {'states':['start','good','failed'],'belief':[1,0,0],'horizon':2,'failure':['failed'],'actions':{
 'safe':[[row('good','ok',1,2)],[row('good','ok',1,0)],[row('failed','bad',1,0)]],
 'risky':[[row('good','ok','3/4',8),row('failed','bad','1/4',0)],None,None]},'risk_limit':'1/4','conditional_caps':[None,'1/2',None]}
def pairs(out):return [(x['risk'],x['value']) for x in out['frontier']]
class TestConditional(unittest.TestCase):
 def test_ex_ante_not_checkpoint(self):
  d=case();base={k:v for k,v in d.items() if k!='conditional_caps'}
  self.assertEqual(inherited(base)['deterministic']['value'],6)
  o=solve(d);self.assertEqual(o['deterministic']['value'],2);self.assertEqual(o['deterministic']['risk'],0)
 def test_no_checkpoint_preserves_frontier(self):
  for p in sorted(E.glob('belief-*.json')):
   d=json.loads(p.read_text());d['allow_initial_mixture']=False
   o=solve({**d,'conditional_caps':[None]*(d['horizon']+1)})
   self.assertEqual(pairs(o),pairs(inherited(d)),p.name)
 def test_hidden_failure_not_dropped(self):
  d=case();d['actions']['risky'][0][1]['observation']='ok'
  self.assertEqual(solve(d)['deterministic']['value'],6)
  d['conditional_caps'][1]='1/8';self.assertEqual(solve(d)['deterministic']['value'],2)
 def test_terminal_cap(self):
  d=case();d['conditional_caps']=[None,None,'1/2'];self.assertEqual(solve(d)['deterministic']['value'],2)
 def test_infeasible(self):
  d=case();d['actions']['safe'][0]=None
  self.assertEqual(solve(d)['status'],'NO_POLICY_UNDER_DECLARED_CHECKPOINT_CAPS')
 def test_initial_failure_and_zero_horizon(self):
  d=case();d['horizon']=0;d['belief']=['1/2',0,'1/2'];d['conditional_caps']=['1/3'];d['risk_limit']=1
  self.assertEqual(solve(d)['status'],'NO_POLICY_UNDER_DECLARED_CHECKPOINT_CAPS')
  d['conditional_caps']=['1/2'];self.assertEqual(solve(d)['deterministic']['risk'],F(1,2))
 def test_limit_and_invalid(self):
  d=case();d['search_limit']=1;self.assertEqual(solve(d)['status'],'SEARCH_LIMIT')
  for key,val in [('conditional_caps',[None]),('conditional_caps',[None,2,None]),('allow_initial_mixture',True)]:
   d=case();d[key]=val
   with self.assertRaises(ValueError):solve(d)
 def test_node_caps_and_replay(self):
  o=solve(case());nodes=o['policy_nodes'];root=o['deterministic']['policy_root'];n=nodes[str(root)];self.assertEqual(n['risk'],0);self.assertEqual(n['value'],2);self.assertEqual(n['time'],0)
  for n in nodes.values():
   if n['time']==1:self.assertLessEqual(n['risk'],F(1,2))
   if not n.get('stop'):
    self.assertTrue(all(nodes[str(b['node'])]['time']==n['time']+1 for b in n['branches'].values()))
    self.assertEqual(sum(b['p']*nodes[str(b['node'])]['risk'] for b in n['branches'].values()),n['risk'])
    self.assertEqual(n['immediate_reward']+sum(b['p']*nodes[str(b['node'])]['value'] for b in n['branches'].values()),n['value'])
 def test_independent_two_slot_policy_enumeration(self):
  rng=random.Random(60621)
  # Independent oracle: enumerate complete deterministic actions for each observation at t=1,
  # aggregate unnormalized path masses rather than use belief frontier pruning.
  for _ in range(48):
   d=case();d['risk_limit']=str(F(rng.randrange(5),4));d['conditional_caps']=[None,str(F(rng.randrange(5),4)),None]
   p=F(rng.randrange(1,4),4);r=rng.randrange(1,11)
   d['actions']['risky'][0][0]['p']=str(1-p);d['actions']['risky'][0][1]['p']=str(p);d['actions']['risky'][0][0]['reward']=r
   # Sometimes conceal the failure with the same observation.
   if rng.randrange(2):d['actions']['risky'][0][1]['observation']='ok'
   A=d['actions'];ix={s:i for i,s in enumerate(d['states'])};vals=[]
   for a,b,c in itertools.product(A,repeat=3):
    if A[a][0] is None:continue
    mass={};loss={};risk=reward=F(0);ok=True
    for x in A[a][0]:
     px=F(x['p']);obs=x['observation'];mass[obs]=mass.get(obs,0)+px;row=A[b if obs=='ok' else c][ix[x['next']]]
     if row is None:ok=False;break
     for y in row:
      q=px*F(y['p']);reward+=q*(F(x['reward'])+F(y['reward']));failure=q if y['next']=='failed' else 0;risk+=failure;loss[obs]=loss.get(obs,0)+failure
    if ok and all(loss[o]<=F(d['conditional_caps'][1])*m for o,m in mass.items()):vals.append((risk,reward))
   expect=[(r,v) for r,v in sorted(set(vals)) if not any(r2<=r and v2>=v and (r2<r or v2>v) for r2,v2 in vals)]
   self.assertEqual(pairs(solve(d)),expect)
if __name__=='__main__':unittest.main()
