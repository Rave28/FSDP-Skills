import copy,sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from transfer_evidence import review

def item(id,family):
    return {'id':id,'revision':'v1','family':family,'target':'T','rubric_revision':'r1','criteria':['G','J','U'],'allowed_supports':['screenreader','blank-paper']}
def attempt(at,id,phase='immediate',**kw):
    return dict({'kind':'attempt','time':at,'item':id,'revision':'v1','rubric_revision':'r1','phase':phase,'response_ref':'response-'+id,'supports':[],'results':{'G':'PASS','J':'PASS','U':'PASS'}},**kw)
def case():
    return {'scope':'synthetic','history_complete':True,'min_delay':60,'items':[item('A','F1'),item('A-fr','F1'),item('B','F2'),item('C','F3')], 'events':[{'kind':'instruction','time':0,'target':'T','families':['W'],'evidence_ref':'lesson-1'},attempt(10,'A'),attempt(75,'B','delayed')]}
class Tests(unittest.TestCase):
    def statuses(self,d):return [x['status'] for x in review(d)['attempts']]
    def test_valid(self):self.assertEqual(self.statuses(case()),['INDEPENDENT_IN_LEDGER','DELAYED_IN_LEDGER'])
    def test_family_not_item_id(self):
        d=case();d['events'][2]=attempt(75,'A-fr','delayed');self.assertEqual(self.statuses(d)[-1],'EXPOSED_FAMILY')
    def test_answers_exposed(self):
        d=case();d['events'].insert(1,{'kind':'exposure','time':2,'families':['F1'],'evidence_ref':'key-opened'});self.assertEqual(self.statuses(d)[0],'EXPOSED_FAMILY')
    def test_instruction_exposed(self):
        d=case();d['events'][0]['families'].append('F1');self.assertEqual(self.statuses(d)[0],'EXPOSED_FAMILY')
    def test_support_allowed(self):
        d=case();d['events'][1]['supports']=['screenreader'];self.assertEqual(self.statuses(d)[0],'INDEPENDENT_IN_LEDGER')
    def test_hint(self):
        d=case();d['events'][1]['supports']=['formula-hint'];self.assertEqual(self.statuses(d),['UNAPPROVED_SUPPORT','DELAY_NOT_ESTABLISHED'])
    def test_revision(self):
        d=case();d['events'][1]['revision']='v0';self.assertEqual(self.statuses(d)[0],'STALE_ITEM_OR_RUBRIC')
    def test_rubric(self):
        d=case();d['events'][1]['rubric_revision']='r0';self.assertEqual(self.statuses(d)[0],'STALE_ITEM_OR_RUBRIC')
    def test_incomplete(self):
        d=case();d['events'][1]['results']['U']='UNOBSERVED';self.assertEqual(self.statuses(d)[0],'UNRESOLVED_CRITERIA')
    def test_fail(self):
        d=case();d['events'][1]['results']['U']='FAIL';self.assertEqual(self.statuses(d)[0],'FRESH_CRITERION_FAILURE')
    def test_history_unknown(self):
        d=case();d['history_complete']=False;self.assertEqual(self.statuses(d),['UNRESOLVED_HISTORY']*2)
    def test_too_early(self):
        d=case();d['events'][2]['time']=69;self.assertEqual(self.statuses(d)[-1],'DELAY_NOT_ESTABLISHED')
    def test_later_instruction_resets_delay(self):
        d=case();d['events'].insert(2,{'kind':'instruction','time':40,'target':'T','families':['W2'],'evidence_ref':'reteach'});self.assertEqual(self.statuses(d)[-1],'DELAY_NOT_ESTABLISHED')
    def test_initial_baseline(self):
        d=case();d['events'].insert(0,attempt(0,'C','baseline'));self.assertEqual(self.statuses(d)[0],'BASELINE_IN_LEDGER')
    def test_no_instruction(self):
        d=case();d['events'].pop(0);self.assertEqual(self.statuses(d)[0],'INSTRUCTION_NOT_ESTABLISHED')
    def test_blank_response(self):
        d=case();d['events'][1]['response_ref']='';self.assertEqual(self.statuses(d)[0],'UNRESOLVED_RESPONSE')
    def test_unknown_item(self):
        d=case();d['events'][1]['item']='missing';self.assertRaises(ValueError,review,d)
    def test_time_reverse(self):
        d=case();d['events'][2]['time']=1;self.assertRaises(ValueError,review,d)
    def test_extra_rubric_criterion(self):
        d=case();d['events'][1]['results']['X']='PASS';self.assertRaises(ValueError,review,d)
    def test_scope_explicit(self):self.assertEqual(review(case())['scope'],'synthetic')
    def test_attempt_consumes_family_even_when_failed(self):
        d=case();d['events'][1]['results']['U']='FAIL';d['events'][2]=attempt(75,'A-fr','delayed');self.assertEqual(self.statuses(d)[-1],'EXPOSED_FAMILY')
    def test_later_exposure_not_retroactive(self):
        d=case();d['events'].append({'kind':'exposure','time':80,'families':['F1','F2'],'evidence_ref':'after'});self.assertEqual(self.statuses(d),['INDEPENDENT_IN_LEDGER','DELAYED_IN_LEDGER'])
    def test_target_rubric_mismatch(self):
        d=case();d['items'][2]['criteria']=['G','J'];d['events'][2]['results'].pop('U');self.assertRaises(ValueError,review,d)
    def test_target_rubric_version_mismatch(self):
        d=case();d['items'][2]['rubric_revision']='r2';d['events'][2]['rubric_revision']='r2';self.assertRaises(ValueError,review,d)
    def test_baseline_after_instruction(self):
        d=case();d['events'][1]['phase']='baseline';self.assertEqual(self.statuses(d)[0],'BASELINE_ALREADY_TAUGHT')
