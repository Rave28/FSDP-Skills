import copy,json,sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from review_delta import analyze,closure_binding
EX=json.loads((Path(__file__).resolve().parents[1]/'examples/changed-dependency.json').read_text())
def reviewed(model):
 m=copy.deepcopy(model);m['prior_reviews']={n:{'binding':closure_binding(m['old'],n),'status':'NO_ISSUE_IN_INSPECTED_SCOPE','evidence_ref':'review:'+n} for n in m['old']['nodes']};return m
class Delta(unittest.TestCase):
 def test_same_entrypoint_changed_dependency(self):
  r=analyze(reviewed(EX));self.assertEqual(r['review_required'],['lib','main']);self.assertEqual(r['reusable_inspection_evidence'],['docs']);self.assertEqual(r['nodes']['main']['changed_dependency_path'],['main','lib']);self.assertFalse(r['installation_authorized'])
 def test_changed_context_invalidates_even_equal_bytes(self):
  m=reviewed(EX);m['new']=copy.deepcopy(m['old']);m['new']['context_sha256']='f'*64;self.assertEqual(analyze(m)['review_required'],['docs','lib','main'])
 def test_missing_dependency_blocks_closed_review(self):
  m=reviewed(EX);del m['new']['nodes']['lib'];r=analyze(m);self.assertIn('lib',r['missing_reachable_nodes']);self.assertEqual(r['recommendation'],'HOLD');self.assertIn('main',r['review_required'])
 def test_old_high_risk_not_erased(self):
  m=reviewed(EX);m['prior_reviews']['lib']['status']='OBSERVED_HIGH_RISK';r=analyze(m);self.assertIn('lib',r['prior_findings_requiring_disposition']);self.assertEqual(r['recommendation'],'HOLD')
 def test_wrong_binding_not_reused(self):
  m=reviewed(EX);m['prior_reviews']['docs']['binding']='f'*64;self.assertIn('docs',analyze(m)['review_required'])
 def test_cycle_terminates_and_transitive_change_detected(self):
  m=copy.deepcopy(EX)
  for side in ('old','new'):m[side]['nodes']['lib']['dependencies']=['main']
  r=analyze(reviewed(m));self.assertEqual(r['review_required'],['lib','main'])
 def test_new_entrypoint_does_not_inherit_out_of_scope_review(self):
  m=reviewed(EX);m['old']['entrypoints']=['main'];m['new']['entrypoints']=['main','docs'];self.assertIn('docs',analyze(m)['review_required'])
 def test_missing_review_never_claims_clearance(self):
  r=analyze(EX);self.assertEqual(r['recommendation'],'CONDITIONAL_REVIEW');self.assertFalse(r['installation_authorized']);self.assertFalse(r['execution_performed'])
