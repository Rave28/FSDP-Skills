"""Fresh integration checks; no protected evaluation or source science replay."""
import copy
import unittest
from test_knowledge_composer import fixture
from knowledge_composer import compose, compare
from reference_authoring import prepare, receive_stage, recheck_plan

SCOPES=('personal',)

class ReferenceAuthoringTests(unittest.TestCase):
    def setup(self):
        c,s=fixture()
        c['routes']['KT-1']['record_ids']=['E1','ESCD-X']
        c['routes']['KT-2']={'id':'KT-2','record_ids':['E2'],'direct_bypass':'direct'}
        return c,s

    def view(self,c,s,routes=('KT-1','KT-2'),selected=('E1','E2','ESCD-X'),extra=(),read_navigation=True):
        return prepare(c,s,routes=list(routes),selected=list(selected),explicit_outside=list(extra),
                       admitted_scopes=SCOPES,read_navigation=read_navigation)

    def test_composition_equals_direct_on_complete_selection(self):
        c,s=self.setup();v=self.view(c,s)
        self.assertEqual(v['draft'],compose(c,s,admitted_scopes=SCOPES))
        self.assertEqual(len(v['read_plan']),1)
        self.assertEqual(len(v['read_plan'][0]['stage_uses']),5)
        self.assertEqual(set(v['read_plan'][0]['navigation_records']),{'E1','E2','ESCD-X'})
        self.assertFalse(v['execution_performed']);self.assertFalse(v['authority_granted'])

    def test_outside_scope_not_silently_imported(self):
        c,s=self.setup();v=self.view(c,s,routes=('KT-1',))
        self.assertEqual(v['navigation']['outside_records'],['E2'])
        self.assertEqual(v['draft']['stages']['one']['status'],'HOLD_REFERENCE')
        self.assertEqual(v['draft']['stages']['two']['status'],'HOLD_DEPENDENCY')
        self.assertEqual(v['draft']['stages']['independent']['status'],'HOLD_REFERENCE')
        self.assertNotIn('E2',v['eligible_records'])

    def test_explicit_cross_route_reference(self):
        c,s=self.setup();v=self.view(c,s,routes=('KT-1',),extra=('E2',))
        self.assertEqual(v['draft'],compose(c,s,admitted_scopes=SCOPES))
        self.assertEqual(v['explicit_outside'],['E2'])
        self.assertEqual(v['navigation']['outside_records'],['E2'])
        self.assertNotIn('E2',v['read_plan'][0]['navigation_records'])
        self.assertIn('E2',[x['id'] for x in v['read_plan'][0]['stage_uses']])

    def test_cross_route_requires_selected_record(self):
        c,s=self.setup()
        with self.assertRaises(ValueError):self.view(c,s,routes=('KT-1',),selected=('E1','ESCD-X'),extra=('E2',))
        with self.assertRaises(ValueError):self.view(c,s,routes=('KT-1',),extra=('E1',))

    def test_changed_scope_preserves_independent_draft(self):
        c,s=self.setup();v=self.view(c,s)
        q=self.view(c,s,routes=('KT-2',))
        self.assertEqual(compare(v['draft'],q['draft'])['retained'],['independent'])
        self.assertEqual(compare(v['draft'],q['draft'])['held'],['one','two'])
        args=dict(routes=['KT-2'],selected=['E1','E2','ESCD-X'],explicit_outside=[],admitted_scopes=SCOPES,read_navigation=True)
        self.assertEqual(receive_stage(v,v,c,s,'one',**args)['status'],'REFRESH_REQUIRED')
        self.assertEqual(receive_stage(v,v,c,s,'independent',**args)['status'],'FRESH_DRAFT_FOR_REVIEW')
        self.assertEqual(recheck_plan(v,v,c,s,**args)['status'],'HOLD_STALE_VIEW')

    def test_plan_recheck_and_tamper(self):
        c,s=self.setup();v=self.view(c,s)
        args=dict(routes=['KT-1','KT-2'],selected=['E1','E2','ESCD-X'],explicit_outside=[],admitted_scopes=SCOPES,read_navigation=True)
        r=recheck_plan(v,v,c,s,**args);self.assertEqual(r['status'],'CURRENT_PLAN_FOR_REVIEW');self.assertEqual(r['read_plan'],v['read_plan'])
        x=copy.deepcopy(v);x['read_plan'][0]['sha256']='0'*64
        self.assertEqual(recheck_plan(v,x,c,s,**args)['status'],'HOLD_SUBMISSION_CHANGED')
        self.assertEqual(receive_stage(v,x,c,s,'one',**args)['status'],'HOLD_SUBMISSION_CHANGED')

    def test_no_unrequested_navigation_reads(self):
        c,s=self.setup();s['stages']=s['stages'][:1];s['stages'][0]['evidence']=['E1'];c['records']['E2']['primary']['locator']='different!member'
        a=self.view(c,s,read_navigation=False);b=self.view(c,s,read_navigation=True)
        self.assertEqual(len(a['read_plan']),1);self.assertEqual(len(b['read_plan']),2)
        self.assertEqual(a['read_plan'][0]['navigation_records'],[])

    def test_equal_digest_at_distinct_locators_preserved(self):
        c,s=self.setup();c['records']['E2']['primary']['locator']='different!member'
        self.assertEqual(len(self.view(c,s)['read_plan']),2)

    def test_conflicting_pins_in_related_reads(self):
        c,s=self.setup();ref=copy.deepcopy(c['records']['E2']['primary']);ref['sha256']='c'*64;c['records']['E1']['related']=[ref]
        with self.assertRaises(ValueError):prepare(c,s,routes=['KT-1','KT-2'],selected=['E1','E2','ESCD-X'],explicit_outside=[],admitted_scopes=SCOPES,include_related=True,read_navigation=True)

    def test_no_mutation_or_scope_adoption(self):
        c,s=self.setup();before=copy.deepcopy((c,s));self.view(c,s);self.assertEqual((c,s),before)
        with self.assertRaises(ValueError):prepare(c,s,routes=['KT-1'],selected=['E1'],explicit_outside=[],admitted_scopes=['public'])

if __name__=='__main__':unittest.main()
