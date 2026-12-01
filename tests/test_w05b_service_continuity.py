"""Public synthetic producer-consumer discriminators; no live actions."""
import hashlib,importlib.util,json,sys,unittest
from pathlib import Path
from contextlib import contextmanager
ROOT=Path(__file__).resolve().parents[1]/'skills'
@contextmanager
def owner_module(owner,name):
    path=ROOT/owner/'scripts'; before=set(sys.modules); old_path=sys.path[:]
    # Keep exact owner-local dependencies, including the shared dossier contract.
    saved={k:sys.modules.pop(k) for k in ('dossier_contract','logistics','exact_io') if k in sys.modules}
    sys.path.insert(0,str(path))
    try:
        spec=importlib.util.spec_from_file_location('_w05b_'+name,path/(name+'.py'))
        mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod);yield mod
    finally:
        sys.path[:]=old_path
        for k in ('dossier_contract','logistics','exact_io'):sys.modules.pop(k,None)
        sys.modules.update(saved)
def load(owner,path):return json.loads((ROOT/owner/'examples'/path).read_text())
H='human-centered-service-architecture'; O='organizational-learning-and-change'; C='community-mediation-and-dialogue'; N='normative-institutional-reasoning'; P='procedural-case-navigation'; L='commitment-aware-logistics'

def binding(case):
    payload=json.dumps(case,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()
    return {**{k:case[k] for k in ('case_id','revision','time_basis','cutoff','horizon')},'input_sha256':hashlib.sha256(payload).hexdigest()}

class Composition(unittest.TestCase):
    def test_capacity_failure_retains_owner_and_review_after_receipt(self):
        d=load(H,'role-handoffs.json');d['events']=d['events'][:4]
        with owner_module(H,'handoffs') as m:r=m.run(d)
        self.assertEqual(r['trace'][-1]['status'],'WAIT_CAPACITY');c=r['cases']['B'];self.assertEqual(c['owner'],'desk')
        i={'case_id':'B','revision':'r1','effect_key':'request:B','payload':'payload-r1','required_fields':['need']}
        x={'intent':i,'case':c,'observation':{'case_id':'B','revision':'r1','ready':['need']},'effects':{'request:B':{'state':'APPLIED','revision':'r1','payload':'payload-r1','idempotency_verified':False,'seen_revisions':['r1']}},'history_complete':True,'access':{'available':['desk'],'roles':{'desk':{'channels':['phone','desk'],'operations':['lookup','submit','recover']},'specialist':{'channels':['phone'],'operations':['lookup']},'appeal':{'channels':['desk'],'operations':['lookup','recover']}},'handoff_candidates':[{'role':'appeal','channel':'desk'}],'pending':r['transfers']['T2']|{'transfer':'T2'}}}
        # Pending projection admits only fields defined by the receiving contract.
        x['access']['pending']={k:x['access']['pending'][k] for k in ('case','sender','receiver','revision','epoch','channel','status','transfer')}
        with owner_module(H,'continuation') as m:p=m.plan(x)
        self.assertEqual({a['action'] for a in p['actions']},{'SHOW_RECEIPT','REVIEW_HANDOFF'});self.assertEqual(p['owner'],'desk');self.assertEqual(p['service_status'],'OPEN')
        x['access']['pending']=None
        with owner_module(H,'continuation') as m:p=m.plan(x)
        self.assertIn('REQUEST_HANDOFF',{a['action'] for a in p['actions']});self.assertEqual(p['authority'],'NOT_GRANTED')
    def test_revisioned_assent_unknown_not_permission_under_explicit_rules(self):
        d=load(C,'revisioned-dialogue.json')
        with owner_module(C,'revisioned_assent') as m:r=m.run(d)
        self.assertEqual(r['status'],'UNRESOLVED');self.assertEqual(r['responses']['access-role'],'unknown')
        facts=['assent','sponsor'];worlds=[{'id':'yes' if a else 'no','facts':{'assent':a,'sponsor':r['authority']=='approve'}} for a in (False,True)]
        rules=[{'id':'hold','when':{},'kind':'permission','actions':['hold']},{'id':'pilot','when':{'assent':True,'sponsor':True},'kind':'permission','actions':['pilot']}]
        with owner_module(N,'institutional') as m:p=m.solve({'actions':['hold','pilot'],'facts':facts,'authorization':'explicit','rules':rules,'worlds':worlds})
        self.assertEqual(p['common_actions'],['hold']);self.assertTrue(p['not_actual_authority'])
    def test_protected_case_cannot_be_compensated_by_group(self):
        d=load(O,'protected-review.json');d['observations'][1]['completed']=False;d['protected_cases']=['C0']
        with owner_module(O,'protected_review') as m:r=m.run(d)
        self.assertEqual(r['groups']['assisted']['gain'],[0,0]);self.assertGreater(r['total_gain'][0],0);self.assertEqual(r['status'],'PROTECTED_REGRESSION')
    def test_actual_producer_route_and_independent_binding(self):
        c=load(P,'timed-training-reimbursement.json');req=load(L,'dossier-day.json');req['expected']=binding(c)
        with owner_module(P,'timed_routes') as m:req['packet']=m.compile_routes(c)
        self.assertEqual((ROOT/P/'scripts/dossier_contract.py').read_bytes(),(ROOT/L/'scripts/dossier_contract.py').read_bytes())
        with owner_module(L,'dossier_itinerary') as m:r=m.plan_dossier(req)
        self.assertEqual(r['status'],'CONDITIONAL_PLAN_AVAILABLE');self.assertEqual(r['submission'],'NOT_PERFORMED');self.assertTrue(any(o['status']=='CONDITIONAL_ACQUISITION' for o in r['routes']))
    def test_ack_unknown_recovery_does_not_cancel_confirmed_appointment(self):
        c=load(P,'timed-training-reimbursement.json');c['stage']='ACK_UNKNOWN';c['records']=[r for r in c['records'] if r['role']!='receipt'];req=load(L,'dossier-day.json');req['expected']=binding(c)
        with owner_module(P,'timed_routes') as m:req['packet']=m.compile_routes(c)
        with owner_module(L,'dossier_itinerary') as m:r=m.plan_dossier(req)
        self.assertEqual(r['status'],'VERIFY_SUBMISSION_STATUS');self.assertEqual(r['recovery']['filing'],'NOT_SCHEDULED');self.assertEqual(r['recovery']['plan']['frontier'][0]['stops'][0]['id'],'protected-visit');self.assertEqual(r['submission'],'NOT_PERFORMED')
if __name__=='__main__':unittest.main()
