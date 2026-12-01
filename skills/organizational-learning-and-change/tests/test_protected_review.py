import copy,json,sys,unittest
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R/'scripts'))
from protected_review import run
D=json.loads((R/'examples/protected-review.json').read_text())
class Review(unittest.TestCase):
 def test_aggregate_gain_masked(self):
  r=run(D);self.assertEqual(r['total_gain'],[3,3]);self.assertEqual(r['groups']['assisted']['gain'],[-1,-1]);self.assertEqual(r['status'],'PROTECTED_REGRESSION')
 def test_repaired_candidate(self):
  d=copy.deepcopy(D);d['observations'][8]['completed']=True;self.assertEqual(run(d)['status'],'MEETS_DECLARED_REVIEW')
 def test_missing_outcome(self):
  d=copy.deepcopy(D);del d['observations'][8];r=run(d);self.assertEqual(r['groups']['assisted']['gain'],[-1,0]);self.assertEqual(r['status'],'UNRESOLVED')
 def test_unknown_outcome(self):
  d=copy.deepcopy(D);d['observations'][8]['completed']=None;self.assertEqual(run(d)['status'],'UNRESOLVED')
 def test_guard_failure(self):
  d=copy.deepcopy(D);d['observations'][8]['completed']=True;d['observations'][15]['guard']='fail';self.assertEqual(run(d)['status'],'PROTECTED_REGRESSION')
 def test_guard_unknown(self):
  d=copy.deepcopy(D);d['observations'][8]['completed']=True;d['observations'][15]['guard']='unknown';self.assertEqual(run(d)['status'],'UNRESOLVED')
 def test_no_gain(self):
  d=copy.deepcopy(D)
  for a,b in zip(d['observations'][:8],d['observations'][8:]):b['completed']=a['completed']
  self.assertEqual(run(d)['status'],'TARGET_NOT_MET')
 def test_wrong_revision(self):
  d=copy.deepcopy(D);d['observations'][8]['revision']='other';self.assertRaises(ValueError,run,d)
 def test_wrong_reviewer(self):
  d=copy.deepcopy(D);d['observations'][8]['observer']='implementation-role';self.assertRaises(ValueError,run,d)
 def test_duplicate_observation(self):
  d=copy.deepcopy(D);d['observations'].append(dict(d['observations'][8],evidence='new'));self.assertRaises(ValueError,run,d)
 def test_duplicate_evidence(self):
  d=copy.deepcopy(D);d['observations'][8]['evidence']=d['observations'][0]['evidence'];self.assertRaises(ValueError,run,d)
 def test_unknown_protected_group(self):
  d=copy.deepcopy(D);d['protected_groups'].append('other');self.assertRaises(ValueError,run,d)
 def test_denominator_fixed(self):
  d=copy.deepcopy(D);d['observations'].pop();r=run(d);self.assertEqual(r['denominator'],8);self.assertEqual(r['candidate_completed'],[6,7]);self.assertEqual(r['total_gain'],[3,4])
 def test_exact_missing_bounds_by_enumeration(self):
  import itertools
  d=copy.deepcopy(D)
  for i in [0,2,8,12]:d['observations'][i]['completed']=None
  r=run(d);realizations=[];assisted=[]
  for bits in itertools.product([False,True],repeat=4):
   a=copy.deepcopy(d)
   for i,b in zip([0,2,8,12],bits):a['observations'][i]['completed']=b
   old=a['observations'][:8];new=a['observations'][8:]
   realizations.append(sum(x['completed'] for x in new)-sum(x['completed'] for x in old))
   assisted.append(sum(x['completed'] for x in new[:2])-sum(x['completed'] for x in old[:2]))
  self.assertEqual(r['total_gain'],[min(realizations),max(realizations)]);self.assertEqual(r['groups']['assisted']['gain'],[min(assisted),max(assisted)])
