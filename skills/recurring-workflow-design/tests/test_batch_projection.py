import json,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from batch_projection import project

def sample(): return json.loads((ROOT/'examples/batch-revision.json').read_text())
def item(r,k): return next(x for x in r['effects'] if x['key']==k)
class BatchTests(unittest.TestCase):
 def test_applied_retained(self): self.assertEqual(item(project(sample()),'appointment')['status'],'SATISFIED')
 def test_uncertain_requires_reconcile(self): self.assertEqual(item(project(sample()),'purchase')['status'],'RECONCILE')
 def test_dependent_not_ready(self): self.assertEqual(item(project(sample()),'pickup')['status'],'WAIT_DEPENDENCY')
 def test_independent_ready(self): self.assertEqual(item(project(sample()),'draft')['status'],'READY_FOR_PREFLIGHT')
 def test_applied_changed_is_amendment(self):
  x=sample();x['desired'][0]['revision']='r2';self.assertEqual(item(project(x),'appointment')['status'],'AMEND_REQUIRED')
 def test_dropped_uncertain_retained(self):
  x=sample();x['desired']=[e for e in x['desired'] if e['key'] not in ('purchase','pickup')];self.assertEqual(item(project(x),'purchase')['status'],'RECONCILE_DROPPED')
 def test_dropped_applied_retained(self):
  x=sample();x['desired']=[e for e in x['desired'] if e['key']!='appointment'];self.assertEqual(item(project(x),'appointment')['status'],'RETAIN_APPLIED')
 def test_quiescent_absence_allows_reprepare(self):
  x=sample();x['events'].append({'key':'purchase','revision':'r1','event':'observed_absent','quiescent':True});self.assertEqual(item(project(x),'purchase')['status'],'REPREPARE')
 def test_ordinary_absence_not_safe(self):
  x=sample();x['events'].append({'key':'purchase','revision':'r1','event':'observed_absent','quiescent':False});self.assertEqual(item(project(x),'purchase')['status'],'TRACE_REVIEW')
 def test_applied_dependency_changed(self):
  x=sample();x['desired'][0]['revision']='r2';x['desired'][3]['after']=['appointment'];self.assertEqual(item(project(x),'draft')['status'],'WAIT_DEPENDENCY')
 def test_cycle_rejected(self):
  x=sample();x['desired'][1]['after']=['pickup'];self.assertRaises(ValueError,project,x)
 def test_dropped_prepared(self):
  x=sample();x['desired']=x['desired'][:3];x['events'].append({'key':'draft','revision':'r1','event':'prepare','payload':'report'});self.assertEqual(item(project(x),'draft')['status'],'RETAIN_DRAFT')
 def test_same_revision_changed_payload(self):
  x=sample();x['desired'][0]['payload']='new slot';self.assertEqual(item(project(x),'appointment')['status'],'REVISION_CONFLICT')
 def test_no_external_execution(self): self.assertEqual(project(sample())['execution'],'PLAN_ONLY')
 def test_applied_child_dependency_changes(self):
  x=sample();x['events'] += [{'key':'draft','revision':'r2','event':'prepare','payload':'revised report'},{'key':'draft','revision':'r2','event':'attempt'},{'key':'draft','revision':'r2','event':'observed_applied'}]
  x['desired'][3]['after']=['appointment'];x['desired'][0]['revision']='r2';r=item(project(x),'draft')
  self.assertEqual(r['status'],'APPLIED_REVIEW_DEPENDENCY');self.assertEqual(r['prior_state'],'APPLIED')
 def test_aba_revision_conflict(self):
  x=sample();x['events'] += [{'key':'draft','revision':'r1','event':'prepare','payload':'old'},{'key':'draft','revision':'r2','event':'revise','payload':'new'}];x['desired'][3].update(revision='r1',payload='old');self.assertEqual(item(project(x),'draft')['status'],'REVISION_CONFLICT')
 def applied_child(self):
  x=sample();x['desired'][3]['after']=['appointment'];x['events'] += [{'key':'draft','revision':'r2','event':'prepare','payload':'revised report'},{'key':'draft','revision':'r2','event':'attempt'},{'key':'draft','revision':'r2','event':'observed_applied'}];return x
 def test_applied_child_missing_basis(self): self.assertEqual(item(project(self.applied_child()),'draft')['status'],'APPLIED_REVIEW_DEPENDENCY')
 def test_applied_child_matching_basis(self):
  x=self.applied_child();x['applied_basis']={'draft':{'revision':'r2','payload':'revised report','dependencies':{'appointment':{'revision':'r1','payload':'slot-100'}}}}
  self.assertEqual(item(project(x),'draft')['status'],'SATISFIED')
 def test_applied_child_stale_basis(self):
  x=self.applied_child();x['applied_basis']={'draft':{'revision':'r2','payload':'revised report','dependencies':{'appointment':{'revision':'r0','payload':'old slot'}}}}
  self.assertEqual(item(project(x),'draft')['status'],'APPLIED_REVIEW_DEPENDENCY')
if __name__=='__main__': unittest.main()
