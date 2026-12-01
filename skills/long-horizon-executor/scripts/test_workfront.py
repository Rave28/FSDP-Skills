import copy,json,sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from workfront import compile_frontier,digest,basis

def fixture():
    scope={'project':'lab','branch':'capability','goal_revision':'new'}
    def task(name,state='ACTIVE',needs=(),skills=(),revs=('new',)):
        return {'id':name,'state':state,'contract':{'subject':name,'input_revision':'r1','property':'checked result'},'needs':list(needs),'required_skills':list(skills),'reuse_goal_revisions':list(revs),'allowed_evidence':['LOCAL_CHECKED']}
    sk={'id':'domain','revision':'v2','kind':'SKILL'}
    tool={'id':'runtime','revision':'v1','kind':'TOOL'}
    def route(id,t,op,req=(),caps=(),admission='LOCAL_ALLOWED',effect=None):
        return {'id':id,'task':t,'operation':op,'goal_revision':'new','needs':list(req),'capabilities':list(caps),'admission':admission,'effect_key':effect,'payload_inputs':{}}
    p={'schema_version':1,'scope':scope,'tasks':[task('base',revs=('old','new')),task('build',needs=('base',),skills=(sk,)),task('other'),task('commercial','DEFERRED'),task('frozen','PROTECTED')], 'routes':[route('recover','base','recover'),route('build','build','build',caps=(sk,tool)),route('direct','other','derive'),route('old','commercial','sell'),route('protected','frozen','rerun')]}
    r={'id':'base-r','task':'base','scope':dict(scope,goal_revision='old'),'contract_sha256':digest(p['tasks'][0]['contract']),'kind':'LOCAL_CHECKED','verdict':'SUPPORTED','applicability':'ADMITTED','ref':'old-result.json','applied_skills':[],'dependency_bindings':{},'payload_sha256':'b'*64}
    o={'receipts':[r],'capabilities':[dict(sk,status='AVAILABLE',ref='catalog'),dict(tool,status='READY',ref='local runtime check')],'attempts':[]}
    return p,o

def run(p,o):return compile_frontier(p,o,digest(p))
def states(result):return {r['id']:r['status'] for r in result['routes']}
class Workfront(unittest.TestCase):
    def test_selective_reuse_and_read(self):
        p,o=fixture(); r=run(p,o); self.assertEqual(r['tasks']['base']['status'],'REUSE_SUPPORTED'); self.assertEqual(states(r),{'recover':'ALREADY_SUPPORTED','build':'LOAD_REQUIRED_SKILLS','direct':'LOCAL_ACTION_CANDIDATE','old':'DEFERRED','protected':'PROTECTED'})
    def test_loaded_not_executed(self):
        p,o=fixture();o['capabilities'][0]['status']='READ';r=run(p,o);self.assertEqual(states(r)['build'],'LOCAL_ACTION_CANDIDATE');self.assertFalse(r['execution_authorized']);self.assertNotEqual(r['tasks']['build']['status'],'REUSE_SUPPORTED')
    def test_wrong_revision(self):
        p,o=fixture();o['capabilities'][0]['revision']='v1';self.assertEqual(states(run(p,o))['build'],'RECOVER_CAPABILITY')
    def test_missing_tool_does_not_block_sibling(self):
        p,o=fixture();o['capabilities'][1]['status']='UNAVAILABLE';r=states(run(p,o));self.assertEqual(r['build'],'RECOVER_CAPABILITY');self.assertEqual(r['direct'],'LOCAL_ACTION_CANDIDATE')
    def test_old_proposal_stale(self):
        p,o=fixture();p['routes'][2]['goal_revision']='old';self.assertEqual(states(run(p,o))['direct'],'STALE_PROPOSAL')
    def test_receipt_wrong_input(self):
        p,o=fixture();p['tasks'][0]['contract']['input_revision']='r2';r=run(p,o);self.assertEqual(r['tasks']['base']['status'],'OPEN');self.assertEqual(states(r)['build'],'WAIT_DEPENDENCY')
    def test_cross_branch_not_reused(self):
        p,o=fixture();o['receipts'][0]['scope']['branch']='sibling';self.assertEqual(run(p,o)['tasks']['base']['status'],'OPEN')
    def test_reported_not_checked(self):
        p,o=fixture();o['receipts'][0]['kind']='SOURCE_REPORTED';self.assertEqual(run(p,o)['tasks']['base']['status'],'OPEN')
    def test_conflicting_receipts(self):
        p,o=fixture();o['receipts'].append(dict(o['receipts'][0],id='counter',verdict='REFUTED'));r=run(p,o);self.assertEqual(r['tasks']['base']['status'],'REVIEW_CONFLICT');self.assertEqual(states(r)['recover'],'REVIEW_EVIDENCE')
    def test_not_admitted_old_goal(self):
        p,o=fixture();p['tasks'][0]['reuse_goal_revisions']=['new'];self.assertEqual(run(p,o)['tasks']['base']['status'],'OPEN')
    def test_historical_evidence_not_current(self):
        p,o=fixture();o['receipts'][0]['applicability']='HISTORICAL';self.assertEqual(run(p,o)['tasks']['base']['status'],'OPEN')
    def test_plan_pin(self):
        p,o=fixture();h=digest(p);p['scope']['goal_revision']='different';self.assertRaises(ValueError,compile_frontier,p,o,h)
    def test_named_skill_cannot_be_omitted(self):
        p,o=fixture();p['routes'][1]['capabilities']=[];self.assertRaises(ValueError,run,p,o)
    def test_protected_dependency_stays_unmet(self):
        p,o=fixture();p['tasks'][2]['needs']=['frozen'];self.assertEqual(states(run(p,o))['direct'],'WAIT_DEPENDENCY')
    def test_deferred_supported_retained(self):
        p,o=fixture();p['tasks'][0]['state']='DEFERRED';self.assertEqual(run(p,o)['tasks']['base']['status'],'REUSE_SUPPORTED');self.assertEqual(states(run(p,o))['recover'],'DEFERRED')
    def test_uncertain_effect_across_changed_route(self):
        p,o=fixture();p['routes'][2]['effect_key']='send-one';o['attempts']=[{'id':'try','scope':dict(p['scope'],goal_revision='old'),'basis_sha256':'a'*64,'effect_key':'send-one','state':'UNKNOWN_EFFECT','ref':'lost response'}];self.assertEqual(states(run(p,o))['direct'],'RECONCILE_EFFECT')
    def test_unchanged_failure_is_not_a_fresh_attempt(self):
        p,o=fixture();b=basis(p,p['routes'][2]);o['attempts']=[{'id':'try','scope':dict(p['scope'],goal_revision='old'),'basis_sha256':b,'effect_key':None,'state':'CHECKED_FAILURE','ref':'failed local check'}];self.assertEqual(states(run(p,o))['direct'],'RECONSIDER_METHOD');p['tasks'][2]['contract']['input_revision']='r2';self.assertEqual(states(run(p,o))['direct'],'LOCAL_ACTION_CANDIDATE')
    def test_external_remains_preflight(self):
        p,o=fixture();p['routes'][2]['admission']='EXTERNAL_PREFLIGHT';self.assertEqual(states(run(p,o))['direct'],'EXTERNAL_PREFLIGHT')
    def test_alternative_not_rerun_if_sufficient(self):
        p,o=fixture();p['routes'].append(dict(p['routes'][0],id='different',operation='different method'));self.assertEqual(states(run(p,o))['different'],'ALREADY_SUPPORTED')
    def test_cycle_rejected(self):
        p,o=fixture();p['tasks'][0]['needs']=['build'];self.assertRaises(ValueError,run,p,o)
    def test_receipt_needs_required_skill_evidence(self):
        p,o=fixture();o['receipts'].append(dict(o['receipts'][0],id='bad',task='build',scope=p['scope'],contract_sha256=digest(p['tasks'][1]['contract'])));self.assertEqual(run(p,o)['tasks']['build']['status'],'OPEN')
    def test_satisfied_but_dependency_unresolved(self):
        p,o=fixture();o['receipts'].append(dict(o['receipts'][0],id='new',task='build',scope=p['scope'],contract_sha256=digest(p['tasks'][1]['contract']),applied_skills=p['tasks'][1]['required_skills'],dependency_bindings={'base':{'contract_sha256':digest(p['tasks'][0]['contract']),'payload_sha256':'b'*64}}));o['receipts'][0]['applicability']='REVIEW';self.assertEqual(run(p,o)['tasks']['build']['status'],'REVIEW_DEPENDENCIES')
    def test_strict_schema(self):
        p,o=fixture();p['schema_version']=True;self.assertRaises(ValueError,run,p,o)
    def test_duplicate_resource_observation(self):
        p,o=fixture();o['capabilities'].append(copy.deepcopy(o['capabilities'][0]));self.assertRaises(ValueError,run,p,o)
    def test_changed_prerequisite_not_silently_reused(self):
        p,o=fixture();o['receipts'].append(dict(o['receipts'][0],id='dependent',task='build',scope=p['scope'],contract_sha256=digest(p['tasks'][1]['contract']),applied_skills=p['tasks'][1]['required_skills'],dependency_bindings={'base':{'contract_sha256':digest(p['tasks'][0]['contract']),'payload_sha256':'b'*64}}));p['tasks'][0]['contract']['input_revision']='r2';o['receipts'].append(dict(o['receipts'][0],id='rechecked-base',scope=p['scope'],contract_sha256=digest(p['tasks'][0]['contract'])));r=run(p,o);self.assertEqual(r['receipt_reviews']['dependent'],'DEPENDENCY_CONTRACT_CHANGED');self.assertEqual(r['tasks']['build']['status'],'OPEN')
    def test_effect_survives_branch_change_within_project(self):
        p,o=fixture();p['routes'][2]['effect_key']='same-order';o['attempts']=[{'id':'try','scope':dict(p['scope'],branch='another-branch',goal_revision='old'),'basis_sha256':'a'*64,'effect_key':'same-order','state':'UNKNOWN_EFFECT','ref':'lost response'}];self.assertEqual(states(run(p,o))['direct'],'RECONCILE_EFFECT')
    def test_refutation_requires_review_not_repeat(self):
        p,o=fixture();o['receipts'][0]['verdict']='REFUTED';self.assertEqual(states(run(p,o))['recover'],'REVIEW_EVIDENCE')
    def test_unadmitted_dependency_not_used(self):
        p,o=fixture();o['receipts'][0]['dependency_bindings']={'frozen':{'contract_sha256':digest(p['tasks'][4]['contract']),'payload_sha256':None}};self.assertEqual(run(p,o)['receipt_reviews']['base-r'],'UNADMITTED_DEPENDENCY_BINDING')
    def test_missing_required_binding(self):
        p,o=fixture();o['receipts'].append(dict(o['receipts'][0],id='dependent',task='build',scope=p['scope'],contract_sha256=digest(p['tasks'][1]['contract']),applied_skills=p['tasks'][1]['required_skills']));self.assertEqual(run(p,o)['receipt_reviews']['dependent'],'MISSING_REQUIRED_DEPENDENCY_BINDING')
    def test_same_contract_new_payload_invalidates_dependent_receipt(self):
        p,o=fixture();o['receipts'].append(dict(o['receipts'][0],id='dependent',task='build',scope=p['scope'],contract_sha256=digest(p['tasks'][1]['contract']),payload_sha256='c'*64,applied_skills=p['tasks'][1]['required_skills'],dependency_bindings={'base':{'contract_sha256':digest(p['tasks'][0]['contract']),'payload_sha256':'b'*64}}));o['receipts'][0]['applicability']='HISTORICAL';o['receipts'].append(dict(o['receipts'][0],id='revised',scope=p['scope'],payload_sha256='d'*64,applicability='ADMITTED'));r=run(p,o);self.assertEqual(r['tasks']['base']['status'],'REUSE_SUPPORTED');self.assertEqual(r['tasks']['build']['status'],'REVIEW_DEPENDENCIES')
    def test_exact_payload_route_binding(self):
        p,o=fixture();o['capabilities'][0]['status']='READ';p['routes'][1]['payload_inputs']={'base':'a'*64};self.assertEqual(states(run(p,o))['build'],'BIND_DEPENDENCY_INPUT');p['routes'][1]['payload_inputs']={'base':'b'*64};self.assertEqual(states(run(p,o))['build'],'LOCAL_ACTION_CANDIDATE')
    def test_unknown_payload_route_binding(self):
        p,o=fixture();p['routes'][1]['payload_inputs']={'base':None};self.assertEqual(states(run(p,o))['build'],'BIND_DEPENDENCY_INPUT')
    def test_payload_change_changes_attempt_basis(self):
        p,o=fixture();p['routes'][1]['payload_inputs']={'base':'b'*64};old=basis(p,p['routes'][1]);p['routes'][1]['payload_inputs']={'base':'d'*64};self.assertNotEqual(old,basis(p,p['routes'][1]))
    def test_reported_result_gets_verification_not_reexecution(self):
        p,o=fixture();o['attempts']=[{'id':'reported','scope':p['scope'],'basis_sha256':basis(p,p['routes'][2]),'effect_key':None,'state':'RESULT_REPORTED','ref':'unverified report'}];self.assertEqual(states(run(p,o))['direct'],'VERIFY_REPORTED_RESULT')
    def test_required_producing_skill_does_not_suppress_adverse_evidence(self):
        p,o=fixture();a=dict(o['receipts'][0],id='build-ok',task='build',scope=p['scope'],contract_sha256=digest(p['tasks'][1]['contract']),applied_skills=p['tasks'][1]['required_skills'],dependency_bindings={'base':{'contract_sha256':digest(p['tasks'][0]['contract']),'payload_sha256':'b'*64}});o['receipts'].extend([a,dict(a,id='build-counter',verdict='REFUTED',applied_skills=[])]);self.assertEqual(run(p,o)['tasks']['build']['status'],'REVIEW_CONFLICT')
if __name__=='__main__':unittest.main()
