import copy,itertools,json,sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from report_support import analyze
from trace_contrast import dispatch
EX=json.loads((Path(__file__).resolve().parents[1]/'examples/uncertain-reports.json').read_text())
class ReportSupport(unittest.TestCase):
 def test_nonmention_overlap_is_not_absence(self):
  r=analyze(EX);self.assertEqual(r['minimum_size'],1);self.assertEqual(r['selected'],['trace'])
 def test_overlap_collision_is_real_in_both_worlds(self):
  m=copy.deepcopy(EX);m['future_probes']=['interview','followup'];r=analyze(m);self.assertEqual(r['status'],'NO_SEPARATOR_IN_MENU');w=r['collision'];self.assertEqual(set(w['transcript']),set(m['future_probes']));self.assertTrue(all(w['transcript'][p] in x['supports'][p] for x in m['worlds'] for p in w['transcript']))
 def test_repeated_constraints_intersect_not_independent(self):
  m=copy.deepcopy(EX);m['observations']=[{'probe':'interview','status':'verified','allowed':['yes']},{'probe':'interview','status':'verified','allowed':['nonmention']}];self.assertEqual(analyze(m)['status'],'INCONSISTENT_OBSERVATIONS')
 def test_no_contract_no_prospective_certificate(self):
  m=copy.deepcopy(EX);m['joint_product_contract']=False;self.assertEqual(analyze(m)['status'],'HOLD_JOINT_CONTRACT')
 def test_verified_trace_filters_and_unobserved_does_not(self):
  m=copy.deepcopy(EX);m['observations']=[{'probe':'trace','status':'unobserved'}];self.assertEqual(len(analyze(m)['compatible_worlds']),2);m['future_probes']=['interview','followup'];m['observations']=[{'probe':'trace','status':'verified','allowed':['used']}];self.assertEqual(analyze(m)['status'],'TARGET_IDENTIFIED')
 def test_compressed_support_matches_explicit_product_oracle(self):
  opts=[['0'],['1'],['0','1']]
  for v in itertools.product(range(3),repeat=4):
   m={'probes':['p','q'],'future_probes':['p','q'],'joint_product_contract':True,'worlds':[{'id':'a','target':'A','supports':{'p':opts[v[0]],'q':opts[v[1]]}},{'id':'b','target':'B','supports':{'p':opts[v[2]],'q':opts[v[3]]}}]};r=analyze(m);best=None
   for k in range(3):
    for subset in itertools.combinations(m['probes'],k):
     s=[set(itertools.product(*(w['supports'][p] for p in subset))) for w in m['worlds']]
     if not s[0]&s[1]:best=k;break
    if best is not None:break
   self.assertEqual(r.get('minimum_size'),best)
 def test_preserved_pattern(self):
  r=dispatch({'mode':'pattern','sequence':['x','y','x']});self.assertEqual(r['signature'],(('unanchored',0),('unanchored',1),('unanchored',0)))
 def test_unobserved_cannot_have_negative_token(self):
  m=copy.deepcopy(EX);m['observations']=[{'probe':'trace','status':'unobserved','allowed':['not-used']}];self.assertRaises(ValueError,analyze,m)

 def test_marginal_singleton_does_not_establish_joint_feasibility(self):
  m=copy.deepcopy(EX);m['joint_product_contract']=False;m['future_probes']=['interview'];m['observations']=[{'probe':'trace','status':'verified','allowed':['used']}];self.assertEqual(analyze(m)['status'],'HOLD_JOINT_CONTRACT')
 def test_do_not_reacquire_same_observation(self):
  m=copy.deepcopy(EX);m['observations']=[{'probe':'interview','status':'verified','allowed':['yes']}];self.assertRaises(ValueError,analyze,m)
