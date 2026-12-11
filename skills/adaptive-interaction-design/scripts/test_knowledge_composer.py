"""Development fixtures, not protected or independent model evaluations."""
import copy
import unittest
from knowledge_composer import compose as _compose, compare, receive

def compose(c,s):
    return _compose(c,s,admitted_scopes=('personal',))

P='a'*64

def fixture():
    prompt={'id':'repair','category':'individual','variants':{'ar':{'title':'repair','prompt':'exact {{literal}}'}}}
    ref={'locator':'ORIGINALS/a.zip!proof.md','sha256':P,'bytes':19}
    record=lambda k:{'id':k,'title':'historical '+k,'branch':'source','evidence_status':'HISTORICAL','primary':copy.deepcopy(ref),'related':[], 'source_record':{'id':k,'limits':'not current execution'}}
    operation={'id':'ESCD-X','admission':'CANDIDATE_REFERENCE_ONLY','contract':{'id':'ESCD-X','input':['x'],'output':'y','fallback':'direct'}}
    records={k:record(k) for k in ('E1','E2','ESCD-X')}; records['ESCD-X']['source_record']=operation
    c={'packet_sha256':'b'*64,'packet_id':'test','registry':{'schema':1,'registry_id':'test-registry','scope':'personal','revision':1,'entries':[prompt]},'records':records,'operations':{'ESCD-X':operation},'interfaces':{'candidate':{'id':'candidate','adoption':'CANDIDATE_ONLY','input_contract':'original library required'}},'routes':{'KT-1':{'id':'KT-1','record_ids':['E1','E2','ESCD-X'],'direct_bypass':'direct'}},'crosswalk':{'ESCD-X':{'sender_id':'ESCD-X','recipient_id':'E1','relation':'DIFFERENT_SCOPE','common_contract':'conditional'}}}
    s={'project':'AID','branch':'dev','locale':'ar','stages':[
        {'id':'one','goal':'review first target','constraints':'no execution','route':'KT-1','prompt':'repair','contracts':['ESCD-X'],'evidence':['E1','E2'],'providers':['candidate'],'after':[]},
        {'id':'two','goal':'use prior review','constraints':'no execution','route':None,'prompt':None,'contracts':[],'evidence':['E1'],'providers':[],'after':['one']},
        {'id':'independent','goal':'independent target','constraints':'no execution','route':None,'prompt':None,'contracts':[],'evidence':['E2'],'providers':[],'after':[]}]}
    return c,s

class KnowledgeComposerTests(unittest.TestCase):
    def test_typed_source_roles_and_existing_composer(self):
        c,s=fixture();v=compose(c,s)
        self.assertEqual(v['status'],'DRAFT_ONLY'); self.assertEqual(len(v['composition']['stages']),3)
        self.assertEqual(v['stages']['one']['references']['prompt']['prompt'],'exact {{literal}}')
        self.assertEqual(v['stages']['one']['references']['providers'][0]['availability'],'NOT_ESTABLISHED')
        self.assertFalse(v['execution_performed']); self.assertFalse(v['authority_granted'])
        self.assertEqual(v['stages']['one']['references']['contracts'][0]['crosswalk']['relation'],'DIFFERENT_SCOPE')
    def test_shared_read_not_independent_evidence(self):
        c,s=fixture();v=compose(c,s);p=v['read_plan'];self.assertEqual(len(p),1)
        self.assertEqual({a['id'] for a in p[0]['uses']},{'ESCD-X','E1','E2'});self.assertEqual(len(p[0]['uses']),5)
    def test_unrelated_revision_preserves_selected_drafts(self):
        c,s=fixture();old=compose(c,s);new=copy.deepcopy(c);new['packet_sha256']='c'*64;new['registry']['revision']=2;new['registry']['entries'].append({'id':'new','category':'individual','variants':{'ar':{'title':'new','prompt':'new'}}})
        result=compare(old,compose(new,s));self.assertEqual(result['retained'],['one','two','independent']);self.assertTrue(result['source_changed'])
    def test_selected_prompt_changed_only_dependent_drafts(self):
        c,s=fixture();old=compose(c,s);c['registry']['entries'][0]['variants']['ar']['prompt']='changed';v=compose(c,s);r=compare(old,v);self.assertEqual(r['retained'],['independent']);self.assertEqual(r['refresh'],['one','two'])
    def test_missing_prompt_not_silent_substitution(self):
        c,s=fixture();old=compose(c,s);c['registry']['entries']=[];v=compose(c,s);self.assertEqual(v['stages']['one']['status'],'HOLD_REFERENCE');self.assertEqual(v['stages']['two']['status'],'HOLD_DEPENDENCY');self.assertEqual(compare(old,v)['retained'],['independent']);self.assertEqual(len(v['composition']['stages']),1)
    def test_changed_consumer(self):
        c,s=fixture();old=compose(c,s);s['stages'][0]['goal']='different target';self.assertEqual(compare(old,compose(c,s))['refresh'],['one','two'])
    def test_role_change_and_crosswalk_change(self):
        c,s=fixture();old=compose(c,s);c['crosswalk']['ESCD-X']['relation']='COMPLEMENTARY';self.assertEqual(compare(old,compose(c,s))['refresh'],['one','two'])
    def test_locale_fallback_explicit(self):
        c,s=fixture();s['locale']='fr';v=compose(c,s);self.assertEqual(v['stages']['one']['references']['prompt']['locale'],'ar');self.assertEqual(v['stages']['one']['references']['prompt']['requested_locale'],'fr')
    def test_unknown_provider_is_hold_not_available(self):
        c,s=fixture();c['interfaces']={};v=compose(c,s);self.assertEqual(v['stages']['one']['status'],'HOLD_REFERENCE');self.assertEqual(v['stages']['independent']['status'],'REFERENCE_DRAFT')
    def test_conflicting_locator_pins_rejected(self):
        c,s=fixture();c['records']['E2']['primary']['sha256']='c'*64
        with self.assertRaises(ValueError):compose(c,s)
    def test_duplicate_and_forward_dependency_rejected(self):
        c,s=fixture();s['stages'][0]['after']=['two']
        with self.assertRaises(ValueError):compose(c,s)
    def test_missing_evidence_not_false(self):
        c,s=fixture();del c['records']['E1'];v=compose(c,s);self.assertEqual(v['stages']['one']['status'],'HOLD_REFERENCE');self.assertNotIn('one',v['ready_to_review'])
    def test_explicit_scope(self):
        c,s=fixture()
        with self.assertRaises(ValueError):_compose(c,s,admitted_scopes=('public',))
    def test_receive_current_intent_and_exact_preview(self):
        c,s=fixture();v=compose(c,s);n=copy.deepcopy(c);n['packet_sha256']='c'*64
        self.assertEqual(receive(v,v,n,s,'one',admitted_scopes=('personal',))['status'],'FRESH_DRAFT_FOR_REVIEW')
        x=copy.deepcopy(v);x['stages']['one']['request']['body']='tampered'
        self.assertEqual(receive(v,x,n,s,'one',admitted_scopes=('personal',))['status'],'HOLD_SUBMISSION_CHANGED')
        s['stages'][0]['goal']='new goal'
        self.assertEqual(receive(v,v,n,s,'one',admitted_scopes=('personal',))['status'],'REFRESH_REQUIRED')
        self.assertEqual(receive(v,v,n,s,'independent',admitted_scopes=('personal',))['status'],'FRESH_DRAFT_FOR_REVIEW')
    def test_no_source_writes(self):
        c,s=fixture();before=copy.deepcopy((c,s));compose(c,s);self.assertEqual((c,s),before)
    def test_changed_branch_not_reused(self):
        c,s=fixture();v=compose(c,s);s['branch']='other';self.assertEqual(compare(v,compose(c,s))['retained'],[])
    def test_selected_evidence_record_changed(self):
        c,s=fixture();v=compose(c,s);c['records']['E1']['source_record']['limits']='new restriction';self.assertEqual(compare(v,compose(c,s))['refresh'],['one','two'])
    def test_same_digest_different_locator_not_unified(self):
        c,s=fixture();c['records']['E2']['primary']['locator']='ORIGINALS/other.zip!proof.md';v=compose(c,s);self.assertEqual(len(v['read_plan']),2)

if __name__=='__main__':unittest.main()
