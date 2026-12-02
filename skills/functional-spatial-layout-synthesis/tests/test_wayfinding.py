import sys,unittest,json,copy,random,itertools
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parents[1]/'scripts'))
from wayfinding import *
EX=Path(__file__).parents[1]/'examples'
class WayfindingTests(unittest.TestCase):
 def case(self):return json.loads((EX/'recoverable-gallery-route.json').read_text())
 def test_minimum_sign(self):
  r=solve(self.case());self.assertEqual(r['count'],1);self.assertEqual(r['signs'],('tactile-triangle',));self.assertTrue(r['baseline']['profiles']['text-route']['feasible']);self.assertEqual(r['baseline']['profiles']['tactile-level-route']['initial_obstruction'][0]['belief'],['J1','J2'])
 def test_replay_every_start(self):
  a=self.case();r=solve(a);b,e,P,S=prepare(a)
  for name,p in P.items():
   pol=r['selected']['profiles'][name]['policy']
   for start in p['starts']:
    s=start;branch=next(v['next'] for v in pol if s in v['next']['belief']);steps=0
    while not branch.get('arrived'):
     edge=e[s,branch['action']];self.assertTrue(edge[1]<=p['capabilities']);s=edge[0];steps+=1;branch=next(v['next'] for v in branch['branches'] if s in v['next']['belief']);self.assertLessEqual(steps,p['horizon'])
    self.assertEqual(s,p['goal'])
 def test_visible_only_not_enough(self):
  a=self.case();a['signs']=[a['signs'][0]];self.assertEqual(solve(a)['status'],'NO_FEASIBLE_OFFERED_SIGN_SET')
 def test_horizon_bound(self):
  a=self.case();a['profiles'][0]['horizon']=1;self.assertEqual(solve(a)['status'],'NO_FEASIBLE_OFFERED_SIGN_SET')
 def test_search_limit(self):
  a=self.case();a['search_limit']=1;self.assertEqual(solve(a)['status'],'SEARCH_LIMIT')
 def test_duplicate_edge_invalid(self):
  a=self.case();a['edges'].append(a['edges'][0]);
  with self.assertRaises(ValueError):solve(a)
 def test_not_arrived_if_alias(self):
  a={'nodes':[{'id':'a','cues':{}},{'id':'g','cues':{}}],'edges':[],'profiles':[{'id':'p','starts':['a','g'],'goal':'g','modalities':[],'capabilities':[],'horizon':0}],'signs':[]};self.assertEqual(solve(a)['status'],'NO_FEASIBLE_OFFERED_SIGN_SET')
 def test_unpruned_history_oracle(self):
  rng=random.Random(77);names=['a','b','g']
  for _ in range(60):
   labels={n:rng.randrange(2) for n in names};edges={(n,a):rng.choice(names) for n in names for a in ['L','R'] if rng.random()<.7};H=rng.randrange(4)
   d={'nodes':[{'id':n,'cues':{'text':str(labels[n])}} for n in names],'edges':[{'from':n,'to':m,'action':a,'requires':[]} for (n,a),m in edges.items()],'profiles':[{'id':'p','starts':names,'goal':'g','modalities':['text'],'capabilities':[],'horizon':H}],'signs':[]}
   # Track original world indices and observations, enumerate full contingent action choices.
   def possible(worlds,left):
    if all(n=='g' for _,n in worlds):return True
    if left==0:return False
    for a in ['L','R']:
     if not all((n,a) in edges for _,n in worlds):continue
     moved=[(i,edges[n,a]) for i,n in worlds]
     if all(possible([v for v in moved if labels[v[1]]==o],left-1) for o in set(labels[n] for _,n in moved)):return True
    return False
   oracle=all(possible([(i,n) for i,n in enumerate(names) if labels[n]==o],H) for o in set(labels.values()));self.assertEqual(solve(d)['status']=='MINIMUM_OFFERED_SIGN_SET',oracle)
if __name__=='__main__':unittest.main()
