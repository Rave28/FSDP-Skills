import copy,itertools,sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from composition_frontier import evaluate,digest,basis

S='skill@1#'+ '1'*64
T='skill@2#'+ '2'*64
U='other@1#'+ '3'*64
R='resource@1#'+ '4'*64

def need(id,reads=(),apply=(),fresh=False,shared=()):
    return dict(id=id,contract_sha256=digest({'property':id}),required_reads=list(reads),required_applications=list(apply),fresh_application=fresh,shared_keys=list(shared))

def offer(id,provides,requires=(),shared=None,reads=(),apps=None,resources=(),mode='DIRECT',op=None):
    return dict(id=id,mode=mode,operation_key=op or id,provides={n:digest({'property':n}) for n in provides},requires=list(requires),shared=shared or {},reads=list(reads),applications=apps or {n:[] for n in provides},resources=list(resources),payload_sha256=digest({'result':id}) if mode=='REUSE' else None,fresh_for_scope=None)

def plan(needs,offers,targets=None,shared=None):
    return dict(schema_version=1,scope={'project':'p','branch':'b','goal_revision':'g','input_sha256':'a'*64},needs=needs,targets=list(targets if targets is not None else [n['id'] for n in needs]),pinned_shared=shared or {},offers=offers)

def obs(p,cap=None,states=None):
    states=states or {}
    return dict(capabilities={k:{'status':v,'ref':'controlled capability observation'} for k,v in (cap or {}).items()},offers={o['id']:{'basis_sha256':basis(p,o),'status':states.get(o['id'],'REUSE_CHECKED' if o['mode']=='REUSE' else 'LOCAL_CANDIDATE'),'ref':'controlled owner result'} for o in p['offers']})

def go(p,cap=None,states=None):return evaluate(p,obs(p,cap,states),digest(p))
def sets(r):return {tuple(x['offers']) for x in r['frontier']}

class TestComposition(unittest.TestCase):
    def test_reuse_dominates_duplicate_production(self):
        p=plan([need('a')],[offer('reuse',['a'],mode='REUSE'),offer('run',['a'])]);r=go(p)
        self.assertEqual(sets(r),{('reuse',)})
        self.assertEqual(r['frontier'][0]['run_candidates'],[])
    def test_two_distinct_operations_remain_alternatives(self):
        p=plan([need('a')],[offer('direct',['a']),offer('skill',['a'],reads=[S],apps={'a':[S]},mode='SKILL')]);r=go(p,{S:'READ'})
        self.assertEqual(sets(r),{('direct',),('skill',)})
    def test_multi_output_selected_once(self):
        p=plan([need('a'),need('b')],[offer('both',['a','b']),offer('one',['a']),offer('two',['b'])]);r=go(p)
        self.assertIn(('both',),sets(r));self.assertIn(('one','two'),sets(r));self.assertNotIn(('both','one'),sets(r))
    def test_shared_revision_conflict(self):
        p=plan([need('a',shared=['build']),need('b',shared=['build'])],[offer('one',['a'],shared={'build':'r1'}),offer('two',['b'],shared={'build':'r2'})]);r=go(p)
        self.assertEqual(r['status'],'PARTIAL_MENU');self.assertTrue(r['individually_coverable_but_not_joint'])
    def test_compatible_alternative_restores_full_coverage(self):
        p=plan([need('a',shared=['build']),need('b',shared=['build'])],[offer('one',['a'],shared={'build':'r1'}),offer('two',['b'],shared={'build':'r2'}),offer('three',['b'],shared={'build':'r1'})]);r=go(p)
        self.assertEqual(sets(r),{('one','three')})
    def test_missing_shared_binding_not_wildcard(self):
        p=plan([need('a',shared=['build'])],[offer('one',['a'])]);self.assertIn('MISSING_SHARED_BINDING',go(p)['offer_reviews']['one']['reasons'])
    def test_current_pinned_binding(self):
        p=plan([need('a',shared=['build'])],[offer('one',['a'],shared={'build':'r1'})],shared={'build':'r2'});self.assertEqual(go(p)['status'],'PARTIAL_MENU')
    def test_required_read_on_reuse(self):
        p=plan([need('a',reads=[S])],[offer('reuse',['a'],mode='REUSE')]);r=go(p,{S:'AVAILABLE'})
        self.assertEqual(r['frontier'][0]['reads_next'],[S]);self.assertEqual(r['frontier'][0]['ready_reuse'],[])
        self.assertEqual(go(p,{S:'READ'})['frontier'][0]['ready_reuse'],['reuse'])
    def test_read_does_not_prove_application(self):
        p=plan([need('a',apply=[S])],[offer('direct',['a'],reads=[S])]);r=go(p,{S:'READ'})
        self.assertIn('REQUIRED_APPLICATION_MISSING',r['offer_reviews']['direct']['reasons'])
    def test_explicit_fresh_use_not_satisfied_by_old_receipt(self):
        p=plan([need('a',apply=[S],fresh=True)],[offer('reuse',['a'],mode='REUSE',apps={'a':[S]}),offer('run',['a'],mode='SKILL',reads=[S],apps={'a':[S]})]);r=go(p,{S:'AVAILABLE'})
        self.assertEqual(sets(r),{('run',)});self.assertEqual(r['frontier'][0]['reads_next'],[S]);self.assertEqual(r['frontier'][0]['run_candidates'],[])
    def test_observed_read_unlocks_not_completes(self):
        p=plan([need('a',apply=[S])],[offer('run',['a'],mode='SKILL',reads=[S],apps={'a':[S]})]);r=go(p,{S:'READ'})
        self.assertEqual(r['frontier'][0]['run_candidates'],['run']);self.assertEqual(r['frontier'][0]['ready_reuse'],[])
    def test_exact_revision_required(self):
        p=plan([need('a',reads=[T])],[offer('one',['a'])]);self.assertEqual(go(p,{S:'READ'})['status'],'PARTIAL_MENU')
    def test_blocked_route_does_not_block_independent(self):
        p=plan([need('a'),need('b')],[offer('one',['a'],resources=[R]),offer('two',['b'])]);r=go(p,{R:'UNAVAILABLE'})
        self.assertEqual(sets(r),{('two',)});self.assertEqual(r['common_next']['run_candidates'],['two'])
    def test_read_shared_once(self):
        p=plan([need('a',reads=[S]),need('b',reads=[S])],[offer('one',['a']),offer('two',['b'])]);r=go(p,{S:'AVAILABLE'})
        self.assertEqual(r['frontier'][0]['reads_next'],[S])
    def test_dependency_read_just_in_time(self):
        p=plan([need('a'),need('b')],[offer('one',['a']),offer('two',['b'],requires=['a'],reads=[S])],targets=['b']);r=go(p,{S:'AVAILABLE'})
        self.assertEqual(r['frontier'][0]['run_candidates'],['one']);self.assertEqual(r['frontier'][0]['reads_next'],[])
    def test_reuse_dependency_enables_consumer(self):
        p=plan([need('a'),need('b')],[offer('one',['a'],mode='REUSE'),offer('two',['b'],requires=['a'])],targets=['b']);r=go(p)
        self.assertEqual(r['frontier'][0]['run_candidates'],['two'])
    def test_circular_prospective_dependencies_not_satisfaction(self):
        p=plan([need('a'),need('b')],[offer('one',['a'],requires=['b']),offer('two',['b'],requires=['a'])]);self.assertEqual(go(p)['status'],'PARTIAL_MENU')
    def test_same_operation_cannot_be_double_counted(self):
        p=plan([need('a'),need('b')],[offer('one',['a'],op='same'),offer('two',['b'],op='same')]);self.assertTrue(go(p)['individually_coverable_but_not_joint'])
    def test_no_automatic_rerun_of_report(self):
        p=plan([need('a')],[offer('one',['a'])]);r=go(p,states={'one':'REVIEW'})
        self.assertEqual(r['status'],'PARTIAL_MENU')
    def test_offer_observation_bound_to_current_basis(self):
        p=plan([need('a')],[offer('one',['a'])]);o=obs(p);p['scope']['goal_revision']='new'
        self.assertIn('STALE_OFFER_OBSERVATION',evaluate(p,o,digest(p))['offer_reviews']['one']['reasons'])
    def test_added_independent_need_preserves_unchanged_basis(self):
        p=plan([need('a')],[offer('one',['a'])]);o=obs(p);p['needs'].append(need('b'));p['targets'].append('b');r=evaluate(p,o,digest(p))
        self.assertEqual(sets(r),{('one',)})
    def test_wrong_plan_pin(self):
        p=plan([need('a')],[offer('one',['a'])]);self.assertRaises(ValueError,evaluate,p,obs(p),'f'*64)
    def test_reuse_requires_admitted_receipt_status(self):
        p=plan([need('a')],[offer('one',['a'],mode='REUSE')]);self.assertEqual(go(p,states={'one':'LOCAL_CANDIDATE'})['status'],'PARTIAL_MENU')
    def test_contract_changed(self):
        p=plan([need('a')],[offer('one',['a'])]);p['needs'][0]['contract_sha256']='b'*64
        self.assertIn('OUTPUT_CONTRACT_MISMATCH',go(p)['offer_reviews']['one']['reasons'])
    def test_distinct_binding_alternatives_not_ranked(self):
        p=plan([need('a',shared=['x'])],[offer('reuse',['a'],mode='REUSE',shared={'x':'1'}),offer('run',['a'],shared={'x':'2'})]);self.assertEqual(sets(go(p)),{('reuse',),('run',)})
    def test_independent_common_prefix(self):
        p=plan([need('a'),need('b')],[offer('one',['a']),offer('two',['b']),offer('three',['b'])]);r=go(p)
        self.assertEqual(r['common_next']['run_candidates'],['one'])
    def test_missing_resource_cannot_be_replaced_by_read(self):
        p=plan([need('a')],[offer('one',['a'],resources=[R])]);self.assertEqual(go(p,{R:'READ'})['status'],'PARTIAL_MENU')
    def test_no_unknown_null_shared_identity(self):
        p=plan([need('a')],[offer('one',['a'],shared={'x':None})]);self.assertRaises(ValueError,go,p)
    def test_nonreuse_cannot_carry_old_payload(self):
        p=plan([need('a')],[offer('one',['a'])]);p['offers'][0]['payload_sha256']='e'*64;self.assertRaises(ValueError,go,p)
    def test_no_unnecessary_dependency_chain(self):
        p=plan([need('a'),need('b')],[offer('one',['a']),offer('two',['b'],requires=['a'])],targets=['a']);self.assertEqual(sets(go(p)),{('one',)})
    def test_denied_offer_not_in_frontier(self):
        p=plan([need('a')],[offer('one',['a']),offer('two',['a'])]);self.assertEqual(sets(go(p,states={'two':'DENIED'})),{('one',)})
    def test_new_current_scope_application_is_reusable(self):
        p=plan([need('a',apply=[S],fresh=True)],[offer('new-receipt',['a'],mode='REUSE',apps={'a':[S]})])
        p['offers'][0]['fresh_for_scope']=digest(p['scope'])
        self.assertEqual(sets(go(p)),{('new-receipt',)})
    def test_fresh_application_from_different_scope_rejected(self):
        p=plan([need('a',apply=[S],fresh=True)],[offer('old-receipt',['a'],mode='REUSE',apps={'a':[S]})])
        p['offers'][0]['fresh_for_scope']='f'*64
        self.assertEqual(go(p)['status'],'PARTIAL_MENU')
    def test_proposed_application_cannot_claim_fresh_evidence(self):
        p=plan([need('a')],[offer('run',['a'])]);p['offers'][0]['fresh_for_scope']=digest(p['scope'])
        self.assertRaises(ValueError,go,p)
    def test_fresh_application_requires_named_application(self):
        p=plan([need('a',fresh=True)],[offer('run',['a'])]);self.assertRaises(ValueError,go,p)
    def test_finite_joint_binding_oracle(self):
        # Independent direct Cartesian comparison of the two target-provider menus.
        for vals in itertools.product(('r1','r2'),repeat=4):
            p=plan([need('a',shared=['x']),need('b',shared=['x'])],[offer(i,[target],shared={'x':v}) for i,target,v in zip(('a1','a2','b1','b2'),('a','a','b','b'),vals)])
            for flags in itertools.product((False,True),repeat=4):
                enabled={o['id'] for o,f in zip(p['offers'],flags) if f};st={o['id']:('LOCAL_CANDIDATE' if o['id'] in enabled else 'BLOCKED') for o in p['offers']}
                pairs={(a,b) for a,av in zip(('a1','a2'),vals[:2]) for b,bv in zip(('b1','b2'),vals[2:]) if a in enabled and b in enabled and av==bv}
                expected=pairs or {(k,) for k in enabled} or {()}
                self.assertEqual(sets(go(p,states=st)),expected,(vals,flags))

if __name__=='__main__':unittest.main()
