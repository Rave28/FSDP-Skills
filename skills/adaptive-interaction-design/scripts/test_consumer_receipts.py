import copy
import unittest
import consumer_projection as cp
from cognitive_workspace import digest
from consumer_receipts import reconcile, binding_review


def h(s):
    return digest(s)


def case():
    return {'schema':1,'source':{'family':'reviewed-case','revision':h('old')},
            'scalar':'M','unit':'seconds','maximum':10,
            'rows':{k:{'semantic_pin':h(k),'bounds':None,'support_pin':None} for k in 'abc'},
            'targets':{'old':{'scalar':'M','unit':'seconds','ranges':[[2,10]]},
                       'new':{'scalar':'M','unit':'seconds','ranges':[[5,10]]}}}


def capture(c,v,k,x):
    req=next(r for r in v['requests'] if r['id']==k)
    return {'row':k,'request_sha256':v['view_sha256'],'source':copy.deepcopy(c['source']),
            'semantic_pin':req['semantic_pin'],'row_binding':req['row_binding'],
            'value':x,'receipt_sha256':h(['receipt',k,x])}


class TestCapturedReceipts(unittest.TestCase):
    def setUp(self):
        self.old=case();self.v=cp.project(self.old,['old']);self.cur=copy.deepcopy(self.old)
        self.caps={'a':capture(self.old,self.v,'a',6),'b':capture(self.old,self.v,'b',3)}
        self.reviews={k:h(v) for k,v in self.caps.items()}
        self.effects={'other-run':{'identity':'external attempt','status':'unknown'}}

    def apply(self,**kw):
        args=dict(previous=self.old,issued=self.v,current=self.cur,active=['new'],captured=self.caps,
                  reviewed_receipts=self.reviews,reviewed_rebindings={},effects=self.effects)
        args.update(kw);return reconcile(**args)

    def test_partial_late_results_follow_current_goal(self):
        before=copy.deepcopy(self.cur);o=self.apply();self.assertEqual(o['status'],'CURRENT_RECEIPT_PROPOSAL')
        self.assertEqual(o['case']['rows']['a']['bounds'],[6,6]);self.assertEqual(o['case']['rows']['b']['bounds'],[3,3])
        self.assertEqual(o['view']['results']['new']['states'],{'a':'PROVED_TRUE','b':'PROVED_FALSE','c':'UNKNOWN'})
        self.assertEqual(o['unreturned'],['c']);self.assertEqual(o['prior_request'],'STALE_NOT_REISSUED');self.assertEqual(self.cur,before)
        self.assertEqual(o['effects'],self.effects)

    def test_complete_same_intent_uses_existing_refine(self):
        caps=dict(self.caps,c=capture(self.old,self.v,'c',8));o=self.apply(active=['old'],captured=caps,reviewed_receipts={k:h(v) for k,v in caps.items()})
        self.assertEqual(o['route'],'EXISTING_REFINE');self.assertEqual(o['view']['unresolved_rows'],0)

    def test_new_revision_requires_independent_rebinding(self):
        self.cur['source']['revision']=h('new');r=self.apply();self.assertEqual(r['rows']['a']['status'],'HOLD_REBINDING');self.assertIsNone(r['case']['rows']['a']['bounds'])
        proof=binding_review(self.caps['a'],self.cur,h('proof-current'))
        r=self.apply(reviewed_rebindings={'a':proof});self.assertEqual(r['rows']['a']['status'],'REBOUND_CURRENT');self.assertEqual(r['rows']['b']['status'],'HOLD_REBINDING')
        self.assertNotEqual(r['case']['rows']['a']['support_pin'],self.caps['a']['receipt_sha256']);self.assertEqual(r['rows']['a']['rebinding'],proof)

    def test_changed_semantic_row_cannot_be_rebound_by_label(self):
        self.cur['source']['revision']=h('new');self.cur['rows']['a']['semantic_pin']=h('changed');proof=binding_review(self.caps['a'],self.cur,h('proof-current'))
        r=self.apply(reviewed_rebindings={'a':proof});self.assertEqual(r['rows']['a']['status'],'HISTORICAL_ONLY_CHANGED_SEMANTICS');self.assertIsNone(r['case']['rows']['a']['bounds'])

    def test_wrong_revision_proof_is_rejected(self):
        self.cur['source']['revision']=h('new');proof=binding_review(self.caps['a'],self.cur,h('proof-current'));self.cur['source']['revision']=h('later')
        r=self.apply(reviewed_rebindings={'a':proof});self.assertEqual(r['rows']['a']['status'],'HOLD_REBINDING')

    def test_out_of_scope_preserved_not_inserted(self):
        del self.cur['rows']['b'];r=self.apply();self.assertEqual(r['rows']['b']['status'],'HISTORICAL_ONLY_OUT_OF_SCOPE');self.assertNotIn('b',r['case']['rows']);self.assertEqual(r['captures']['b'],self.caps['b'])

    def test_wrong_request_and_unreviewed_receipt_are_distinct(self):
        self.caps['a']['request_sha256']=h('other');self.reviews['a']=h(self.caps['a']);del self.reviews['b'];r=self.apply()
        self.assertEqual(r['rows']['a']['status'],'HOLD_CAPTURE_BINDING');self.assertEqual(r['rows']['b']['status'],'HOLD_RECEIPT_REVIEW');self.assertEqual(r['view']['unresolved_rows'],3)

    def test_cannot_import_unrequested_row(self):
        v=cp.project(self.old,['old'],max_rows=1);caps={'a':capture(self.old,v,'a',6),'b':self.caps['b']};r=self.apply(issued=v,captured=caps,reviewed_receipts={k:h(x) for k,x in caps.items()})
        self.assertEqual(r['rows']['b']['status'],'HOLD_CAPTURE_BINDING');self.assertEqual(r['rows']['a']['status'],'ADMITTED_CURRENT')

    def test_conflicting_admitted_support_holds_proposal(self):
        self.cur['rows']['a'].update(bounds=[1,2],support_pin=h('other-support'));before=copy.deepcopy(self.cur);r=self.apply()
        self.assertEqual(r['status'],'HOLD_SUPPORT_CONFLICT');self.assertNotIn('case',r);self.assertNotIn('view',r);self.assertEqual(self.cur,before);self.assertIn('a',r['conflicts']);self.assertEqual(r['effects'],self.effects);self.assertEqual(r['rows']['b']['status'],'COMPATIBLE_NOT_PUBLISHED')

    def test_already_current_does_not_replace_support(self):
        self.cur['rows']['a'].update(bounds=[6,6],support_pin=h('current-stronger'));r=self.apply();self.assertEqual(r['rows']['a']['status'],'ALREADY_CURRENT');self.assertEqual(r['case']['rows']['a']['support_pin'],h('current-stronger'))

    def test_tampered_issue_is_not_replayed(self):
        self.v['requests'][0]['row_binding']=h('changed');r=self.apply();self.assertEqual(r['status'],'HOLD_INVALID_REQUEST');self.assertEqual(r['effects'],self.effects)

    def test_consumer_quantity_change_does_not_transport(self):
        self.cur['scalar']='H';self.cur['targets']['new']['scalar']='H';r=self.apply();self.assertEqual(r['rows']['a']['status'],'HISTORICAL_ONLY_CONTRACT_CHANGED');self.assertIsNone(r['case']['rows']['a']['bounds'])

    def test_empty_return_is_not_false_or_failed(self):
        r=self.apply(captured={},reviewed_receipts={});self.assertEqual(r['unreturned'],['a','b','c']);self.assertEqual(r['view']['unresolved_rows'],3);self.assertEqual(r['effects'],self.effects)

    def test_partial_receipt_on_unchanged_request_uses_selective_path(self):
        r=self.apply(active=['old']);self.assertEqual(r['prior_request'],'PARTIAL_NOT_REISSUED');self.assertEqual(r['view']['unresolved_rows'],1)

    def test_user_supplied_new_goal_is_independent(self):
        r=self.apply(active=['missing']);self.assertEqual(r['status'],'HOLD_CURRENT_CONSUMER');self.assertEqual(r['effects'],self.effects)

if __name__=='__main__':unittest.main()
