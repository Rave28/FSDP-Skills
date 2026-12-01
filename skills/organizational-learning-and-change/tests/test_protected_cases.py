import copy,itertools,json,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from protected_review import run

class ProtectedCases(unittest.TestCase):
 def setUp(self):
  self.d=json.loads((ROOT/'examples/protected-review.json').read_text())
  self.d['observations'][1]['completed']=False
  self.d['protected_cases']=['C0']
 def test_group_gain_can_mask_individual_regression(self):
  r=run(self.d);self.assertEqual(r['groups']['assisted']['gain'],[0,0]);self.assertEqual(r['status'],'PROTECTED_REGRESSION');self.assertEqual(r['definite_protected_case_regressions'],['C0'])
 def test_missing_protected_case_is_not_failure_or_pass(self):
  self.d['observations'][8]['completed']=None;r=run(self.d)
  self.assertEqual(r['status'],'UNRESOLVED');self.assertEqual(r['possible_protected_case_regressions'],['C0'])
 def test_repaired_case_passes(self):
  self.d['observations'][8]['completed']=True;self.assertEqual(run(self.d)['status'],'MEETS_DECLARED_REVIEW')
 def test_protection_is_explicit(self):
  self.d.pop('protected_cases');self.assertEqual(run(self.d)['status'],'MEETS_DECLARED_REVIEW')
 def test_unknown_and_duplicate_cases_rejected(self):
  for v in (['absent'],['C0','C0'],'C0'):
   with self.subTest(v=v):
    d=copy.deepcopy(self.d);d['protected_cases']=v;self.assertRaises(ValueError,run,d)
 def test_sharp_case_bounds_for_all_nine_patterns(self):
  for a,b in itertools.product([False,True,None],repeat=2):
   with self.subTest(a=a,b=b):
    d=copy.deepcopy(self.d);d['observations'][0]['completed']=a;d['observations'][8]['completed']=b
    values=[int(y)-int(x) for x,y in itertools.product([0,1] if a is None else [a],[0,1] if b is None else [b])]
    self.assertEqual(run(d)['protected_case_gains']['C0'],[min(values),max(values)])
