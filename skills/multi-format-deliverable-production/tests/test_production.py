import copy
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from production import digest, plan, audit, validate


def fixture():
    a={'completed':{'value':12,'unit':'cases','scope':'20 reviewed','state':'confirmed'},
       'caveat':{'value':'unresolved is not failed','state':'qualification'},
       'contact':{'value':'desk opens at 09:00','state':'instruction'}}
    nodes=[{'id':'book','format':'xlsx','reads':['completed','caveat'],'shows':['completed','caveat'],'parents':[],'required':True},
      {'id':'doc','format':'docx','reads':['completed','caveat'],'shows':['completed','caveat'],'parents':['book'],'required':True},
      {'id':'pdf','format':'pdf','reads':['completed','caveat'],'shows':['completed','caveat'],'parents':['doc'],'required':True},
      {'id':'poster','format':'svg','reads':['contact'],'shows':['contact'],'parents':[],'required':True}]
    return {'anchors':a,'nodes':nodes}


def receipts(c):
    rs={}
    for n in c['nodes']:
        rs[n['id']]={'sha256':digest(n['id']), 'inputs':{k:digest(c['anchors'][k]) for k in n['reads']},
            'parents':{k:rs[k]['sha256'] for k in n['parents']},'observations':{k:{'value':copy.deepcopy(c['anchors'][k]),'locator':'actual output slot'} for k in n['shows']}}
    return rs


class TestProduction(unittest.TestCase):
    def test_valid_bundle(self):
        c=fixture(); self.assertEqual(audit(c,receipts(c))['status'],'DECLARED_HANDOFFS_MATCH')
    def test_change_propagates_not_unrelated(self):
        c=fixture(); a=copy.deepcopy(c['anchors']); a['completed']['value']=10
        self.assertEqual(plan(c,a)['affected'],['book','doc','pdf'])
        self.assertEqual(plan(c,a)['retained'],['poster'])
    def test_caveat_change_even_when_numeric_value_unchanged(self):
        c=fixture(); a=copy.deepcopy(c['anchors']); a['caveat']['value']='not assessed'
        self.assertEqual(plan(c,a)['affected'],['book','doc','pdf'])
    def test_identical_source_no_affected(self):
        c=fixture(); self.assertEqual(plan(c,c['anchors'])['affected'],[])
    def test_parent_change_blocks_stale_export(self):
        c=fixture(); r=receipts(c); r['doc']['sha256']=digest('revised doc')
        self.assertEqual(audit(c,r)['nodes']['pdf']['status'],'STALE_INPUT')
    def test_source_change_blocks_existing_chain(self):
        c=fixture(); r=receipts(c); c['anchors']['completed']['value']=10
        s=audit(c,r); self.assertEqual(s['nodes']['book']['status'],'STALE_INPUT'); self.assertEqual(s['nodes']['pdf']['status'],'BLOCKED_BY_PARENT'); self.assertEqual(s['nodes']['poster']['status'],'MATCH')
    def test_missing_qualification_not_success(self):
        c=fixture(); r=receipts(c); del r['doc']['observations']['caveat']
        self.assertEqual(audit(c,r)['nodes']['doc']['status'],'UNRESOLVED')
    def test_wrong_denominator_in_observation(self):
        c=fixture(); r=receipts(c); r['doc']['observations']['completed']['value']['scope']='40 requested'
        self.assertEqual(audit(c,r)['nodes']['doc']['status'],'SEMANTIC_CONFLICT')
    def test_unknown_is_not_zero(self):
        c=fixture(); c['anchors']['completed']['value']=None; r=receipts(c); r['book']['observations']['completed']['value']['value']=0
        self.assertEqual(audit(c,r)['nodes']['book']['status'],'SEMANTIC_CONFLICT')
    def test_wrong_locator_missing(self):
        c=fixture(); r=receipts(c); r['book']['observations']['completed']['locator']=''
        self.assertEqual(audit(c,r)['nodes']['book']['status'],'UNRESOLVED')
    def test_missing_receipt(self):
        c=fixture(); r=receipts(c); del r['doc']; self.assertEqual(audit(c,r)['nodes']['doc']['status'],'NOT_OBSERVED')
    def test_optional_missing_not_silently_required(self):
        c=fixture(); c['nodes'][-1]['required']=False; r=receipts(c); del r['poster']; self.assertEqual(audit(c,r)['status'],'DECLARED_HANDOFFS_MATCH')
    def test_required_child_may_not_hide_missing_optional_parent(self):
        c=fixture(); c['nodes'][0]['required']=False; r=receipts(c); del r['book']; self.assertEqual(audit(c,r)['status'],'UNRESOLVED')
    def test_cycle_rejected(self):
        c=fixture(); c['nodes'][0]['parents']=['pdf']; self.assertRaises(ValueError,validate,c)
    def test_unknown_parent_rejected(self):
        c=fixture(); c['nodes'][0]['parents']=['absent']; self.assertRaises(ValueError,validate,c)
    def test_duplicate_ids_rejected(self):
        c=fixture(); c['nodes'].append(c['nodes'][0]); self.assertRaises(ValueError,validate,c)
    def test_show_must_have_dependency(self):
        c=fixture(); c['nodes'][0]['shows'].append('contact'); self.assertRaises(ValueError,validate,c)
    def test_extra_receipt_rejected(self):
        c=fixture(); r=receipts(c); r['unknown']={}; self.assertRaises(ValueError,audit,c,r)
    def test_type_change_cannot_hide(self):
        c=fixture(); r=receipts(c); r['book']['observations']['completed']['value']['value']='12'; self.assertEqual(audit(c,r)['nodes']['book']['status'],'SEMANTIC_CONFLICT')
    def test_replan_removed_anchor_refused(self):
        c=fixture(); a=copy.deepcopy(c['anchors']); del a['contact']; self.assertRaises(ValueError,plan,c,a)
    def test_incomplete_digest_not_match(self):
        c=fixture(); r=receipts(c); r['doc']['sha256']='not a digest'; self.assertEqual(audit(c,r)['nodes']['doc']['status'],'UNRESOLVED')
    def test_node_order_independent(self):
        c=fixture(); r=receipts(c); c['nodes'].reverse(); self.assertEqual(audit(c,r)['status'],'DECLARED_HANDOFFS_MATCH')
if __name__=='__main__': unittest.main()
