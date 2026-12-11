"""Functional contracts for the additive evidence-role workfront."""
import copy, hashlib, unittest
import role_workfront as rw
from cognitive_workspace import digest


def pin(s): return hashlib.sha256(s.encode()).hexdigest()
def ref(k): return {'id': k, 'pin': pin(k)}
def item(k,state='verified',cost=0):
    return {'pin':pin(k),'state':state,'cost':cost,'source':'fixture:'+k}
def route(k,items,records=(),cost=0,effects=(),complete=True):
    return {'id':k,'contract':'reviewed:'+k,'items':[ref(i) for i in items],
            'records':[ref(i) for i in records], 'lineage_complete':complete,
            'cost':cost,'effects':list(effects)}
def fixture():
    # Shared proof does not constitute a consumed primitive record.
    return {'schema':1,'scope':{'project':'AID','workspace':'example','goal':'review'},
            'branch':'main','basis':'actual','unit':'effort','complete_menu':True,
            'items':{k:item(k,s,c) for k,s,c in [('proof','recoverable',2),('a','verified',0),('b','verified',0),('new','prospective',1)]},
            'records':{'a':{'pin':pin('a'),'groups':['G']},'b':{'pin':pin('b'),'groups':['G']},'new':{'pin':pin('new'),'groups':['H']}},
            'goals':{'A':{'contract':'A','routes':[route('A1',['a','proof'],['a'])]},
                     'B':{'contract':'B','routes':[route('B1',['b','proof'],['b']),route('B2',['new'],['new'])]}},
            'joint_panels':[['A1','B1','B2']],
            'separations':[{'goals':['A','B'],'mode':'record'}],
            'effects':{'unrelated':{'identity':'historic','status':'pending'}}}

class RoleWorkfrontTests(unittest.TestCase):
    def test_shared_recovery_cost_and_phases(self):
        m=fixture(); r=rw.analyze(m,['A','B'],2)
        self.assertIsNone(r['phases']['ready']['minimum_full_cost'])
        self.assertEqual(r['phases']['recover']['minimum_full_cost'],2)
        self.assertEqual(r['phases']['recover']['optimal_full_plans'][0]['recover'],['proof'])
        self.assertEqual(r['phases']['prospective']['minimum_full_cost'],2)
        self.assertEqual(r['unresolved_effects'],['unrelated'])
        self.assertEqual(r['external_effects'],'NONE')
    def test_group_conflict_is_not_record_conflict(self):
        m=fixture();m['separations'][0]['mode']='group';r=rw.analyze(m,['A','B'],3)
        self.assertIsNone(r['phases']['recover']['minimum_full_cost'])
        self.assertEqual(r['phases']['recover']['minimal_uncovered_goal_sets'],[['A','B']])
        self.assertEqual(r['phases']['prospective']['minimum_full_cost'],3)
        self.assertEqual(r['phases']['prospective']['optimal_full_plans'][0]['acquire'],['new'])
    def test_pairwise_feasible_triple_not_joint(self):
        m=fixture();m['items']={};m['records']={};m['separations']=[]
        m['goals']={g:{'contract':g,'routes':[route(g,[])]} for g in 'ABC'}
        m['joint_panels']=[['A','B'],['A','C'],['B','C']]
        r=rw.analyze(m,['A','B','C'],0)['phases']['ready']
        self.assertIsNone(r['minimum_full_cost'])
        self.assertEqual(r['minimal_uncovered_goal_sets'],[['A','B','C']])
        self.assertEqual({tuple(x['goals']) for x in r['maximal_within_budget']},{('A','B'),('A','C'),('B','C')})
    def test_pin_and_effect_hold_only_dependents(self):
        m=fixture();m['items']['a']['pin']=pin('different');m['goals']['B']['routes'][0]['effects']=['unrelated']
        r=rw.analyze(m,['A','B'],3)
        self.assertEqual(r['phases']['prospective']['maximal_within_budget'][0]['goals'],['B'])
        self.assertIn('ITEM_REVISION_CHANGED',{x['reason'] for x in r['route_issues']['A1']})
        self.assertIn('EFFECT_UNRESOLVED',{x['reason'] for x in r['route_issues']['B1']})
    def test_exact_bytes_distinguish_receipt_and_recovery_offer(self):
        h=pin('proof')
        self.assertEqual(rw.inspect_artifact(h,b'proof',None)['state'],'verified')
        self.assertEqual(rw.inspect_artifact(h,b'wrong',b'proof')['state'],'recoverable')
        self.assertEqual(rw.inspect_artifact(h,None,None)['state'],'unknown')
        self.assertEqual(rw.inspect_artifact(h,b'wrong',b'wrong')['state'],'unavailable')
    def test_receive_current_intent_budget_and_unit(self):
        m=fixture();p=rw.prepare(m,['A','B'],3,'recover',['A1','B1']);before=digest(m)
        self.assertTrue(rw.receive(p,p,m,['B','A'],2,'effort')['valid'])
        for g,b,u in [(['A'],3,'effort'),(['A','B'],1,'effort'),(['A','B'],None,'effort'),(['A','B'],3,'money')]:
            self.assertFalse(rw.receive(p,p,m,g,b,u)['valid'])
        self.assertEqual(before,digest(m))
    def test_receive_selective_not_global_revision(self):
        m=fixture();p=rw.prepare(m,['A','B'],2,'recover',['A1','B1'])
        m['items']['new']['pin']=pin('new revision')
        self.assertTrue(rw.receive(p,p,m,['A','B'],2,'effort')['valid'])
        m['items']['proof']['state']='verified';m['items']['proof']['cost']=0
        self.assertFalse(rw.receive(p,p,m,['A','B'],2,'effort')['valid']) # don't replay restoration
    def test_no_false_negative_from_new_better_route(self):
        m=fixture();m['items']['b']['state']='unknown'
        p=rw.prepare(m,['A','B'],3,'prospective',['A1','B2'])
        m['items']['b']['state']='verified'
        self.assertTrue(rw.receive(p,p,m,['A','B'],3,'effort')['valid'])
    def test_fail_closed_incomplete_lineage_or_menu(self):
        m=fixture();m['goals']['A']['routes'][0]['lineage_complete']=False
        self.assertIsNone(rw.analyze(m,['A','B'],3)['phases']['prospective']['minimum_full_cost'])
        m['complete_menu']=False
        with self.assertRaises(ValueError):rw.analyze(m,['A','B'],3)
    def test_wrong_request_scope_or_joint_offer(self):
        m=fixture();p=rw.prepare(m,['A','B'],2,'recover',['A1','B1']);q=copy.deepcopy(p);q['budget']=9
        self.assertFalse(rw.receive(p,q,m,['A','B'],9,'effort')['valid'])
        m['joint_panels']=[['A1'],['B1','B2']]
        self.assertFalse(rw.receive(p,p,m,['A','B'],2,'effort')['valid'])
    def test_support_sharing_does_not_hide_record_collision(self):
        m=fixture();m['goals']['B']['routes'][0]['records']=[ref('a')]
        r=rw.analyze(m,['A','B'],3)
        self.assertIsNone(r['phases']['recover']['minimum_full_cost'])
        self.assertEqual(r['phases']['prospective']['minimum_full_cost'],3)

if __name__=='__main__':unittest.main()
