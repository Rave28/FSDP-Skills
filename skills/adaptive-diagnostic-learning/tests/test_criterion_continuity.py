import copy,sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from criterion_continuity import project


def fixture():
    old={'target':'old','rubric_revision':'r1','rubric_source':'old-guide#rubric','rules':{'a':'stable','b':'old rule','other':'unused'},'criteria':{
        'G':{'statement':'identify grain','scope':'stable rows','needs':[],'reads':['a'],'allowed_supports':['calculator']},
        'J':{'statement':'aggregate rows','scope':'stable rows','needs':['G'],'reads':['a'],'allowed_supports':['calculator']},
        'U':{'statement':'report missing','scope':'stable rows','needs':['J'],'reads':['b'],'allowed_supports':['calculator']},
        'R':{'statement':'combine results','scope':'stable rows','needs':['U'],'reads':[],'allowed_supports':['calculator']}}}
    new=copy.deepcopy(old);new.update(target='new',rubric_revision='r2',rubric_source='new-guide#rubric');new['rules']['b']='new rule';new['criteria']['V']={'statement':'select revision','scope':'revisioned rows','needs':['G'],'reads':['b'],'allowed_supports':['calculator']}
    item={'id':'F1','revision':'r1','family':'F','target':'old','rubric_revision':'r1','criteria':['G','J','U','R'],'allowed_supports':['calculator']}
    event={'kind':'attempt','time':10,'item':'F1','revision':'r1','rubric_revision':'r1','phase':'immediate','response_ref':'fixture/F1','supports':['calculator'],'results':{k:'PASS' for k in item['criteria']}}
    ledger={'scope':'synthetic','history_complete':True,'min_delay':10,'items':[item],'events':[{'kind':'instruction','time':0,'target':'old','families':['W'],'evidence_ref':'fixture/lesson'},event]}
    return {'old':old,'new':new,'prior_ledger':ledger}


class Continuity(unittest.TestCase):
    def test_unchanged_narrow_entry(self):
        r=project(fixture());self.assertEqual(set(r['entry_candidates']),{'G','J'});self.assertEqual(r['criteria']['G']['status'],'RETAIN_SCOPE')
    def test_changed_rule_same_wording(self):
        self.assertEqual(project(fixture())['criteria']['U']['status'],'REASSESS_CHANGED')
    def test_dependency(self):
        r=project(fixture());self.assertEqual(r['criteria']['R']['status'],'REASSESS_DEPENDENCY');self.assertIn('U',r['criteria']['R']['affected_dependencies'])
    def test_new(self): self.assertEqual(project(fixture())['criteria']['V']['status'],'NEW_CRITERION')
    def test_old_support_not_erased(self):
        r=project(fixture());self.assertEqual(r['criteria']['U']['historical_support']['response_ref'],'fixture/F1');self.assertNotIn('U',r['entry_candidates'])
    def test_exposure_survives_revision(self): self.assertEqual(project(fixture())['exposed_families'],['F','W'])
    def test_unused_rule(self):
        d=fixture();d['new']['rules']['other']='different';self.assertIn('G',project(d)['entry_candidates'])
    def test_changed_scope(self):
        d=fixture();d['new']['criteria']['G']['scope']='expanded';r=project(d);self.assertEqual(r['criteria']['G']['status'],'REASSESS_CHANGED');self.assertNotIn('J',r['entry_candidates'])
    def test_changed_support_contract(self):
        d=fixture();d['new']['criteria']['J']['allowed_supports']=[];self.assertNotIn('J',project(d)['entry_candidates'])
    def test_aided_old_attempt(self):
        d=fixture();d['prior_ledger']['events'][1]['supports']=['answer'];self.assertEqual(project(d)['entry_candidates'],{})
    def test_incomplete_history(self):
        d=fixture();d['prior_ledger']['history_complete']=False;self.assertEqual(project(d)['entry_candidates'],{})
    def test_stale_rubric(self):
        d=fixture();d['prior_ledger']['events'][1]['rubric_revision']='r0';self.assertEqual(project(d)['entry_candidates'],{})
    def test_mismatched_old_rubric(self):
        d=fixture();d['old']['rubric_revision']='wrong';self.assertRaises(ValueError,project,d)
    def test_mismatched_criteria(self):
        d=fixture();d['old']['criteria']['X']=copy.deepcopy(d['old']['criteria']['G']);self.assertRaises(ValueError,project,d)
    def test_old_exposed(self):
        d=fixture();d['prior_ledger']['events'][0]['families'].append('F');self.assertEqual(project(d)['entry_candidates'],{})
    def test_prior_failure(self):
        d=fixture();d['prior_ledger']['events'][1]['results']['G']='FAIL';self.assertEqual(project(d)['entry_candidates'],{})
    def test_later_independent_failure_not_hidden(self):
        d=fixture();l=d['prior_ledger'];i=copy.deepcopy(l['items'][0]);i.update(id='F2',family='F2');l['items'].append(i);e=copy.deepcopy(l['events'][1]);e.update(item='F2',time=20,response_ref='fixture/F2');e['results']['G']='FAIL';l['events'].append(e);r=project(d);self.assertEqual(r['criteria']['G']['status'],'REVIEW_LATER_EVIDENCE');self.assertNotIn('J',r['entry_candidates']);self.assertIsNotNone(r['criteria']['G']['historical_support'])
    def test_later_aided_pass_not_upgrade(self):
        d=fixture();l=d['prior_ledger'];i=copy.deepcopy(l['items'][0]);i.update(id='F2',family='F2');l['items'].append(i);e=copy.deepcopy(l['events'][1]);e.update(item='F2',time=20,response_ref='fixture/F2',supports=['answer']);l['events'].append(e);r=project(d);self.assertEqual(r['criteria']['G']['historical_support']['response_ref'],'fixture/F1')
    def test_removed_retained_as_history(self):
        d=fixture();del d['new']['criteria']['R'];self.assertIn('R',project(d)['retired_criteria'])
    def test_missing_rule(self):
        d=fixture();del d['new']['rules']['a'];self.assertRaises(ValueError,project,d)
    def test_cycle(self):
        d=fixture();d['new']['criteria']['G']['needs']=['J'];self.assertRaises(ValueError,project,d)
    def test_order_of_labels_not_change(self):
        d=fixture();d['old']['criteria']['J']['reads']=['a','other'];d['new']['rules']['other']=d['old']['rules']['other'];d['new']['criteria']['J']['reads']=['other','a'];self.assertIn('J',project(d)['entry_candidates'])
    def test_invalid_unknown_field(self):
        d=fixture();d['new']['criteria']['G']['unreviewed']=True;self.assertRaises(ValueError,project,d)
    def test_scope_and_input_hash(self):
        d=fixture();r=project(d);self.assertEqual(r['scope'],'synthetic');self.assertEqual(r['authority'],'NOT_GRANTED');self.assertEqual(len(r['input_sha256']),64);d['new']['rules']['other']='x';self.assertNotEqual(r['input_sha256'],project(d)['input_sha256'])
    def test_input_not_mutated(self):
        d=fixture();before=copy.deepcopy(d);project(d);self.assertEqual(d,before)
    def test_no_current_attempt_invented(self):
        r=project(fixture());self.assertEqual(r['current_revision_attempts'],[]);self.assertEqual(r['status'],'ENTRY_REVIEW_ONLY')
    def test_support_subset(self):
        d=fixture();d['old']['criteria']['G']['allowed_supports']=[];d['new']['criteria']['G']['allowed_supports']=[];self.assertNotIn('G',project(d)['entry_candidates'])
    def test_no_applicable_items(self):
        d=fixture();d['old']['target']='absent';self.assertRaises(ValueError,project,d)

if __name__=='__main__':unittest.main()
