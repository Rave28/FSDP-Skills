import copy,sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from dossier_itinerary import plan_dossier
from dossier_contract import digest,seal

BINDING=dict(case_id='training-1',revision='r2',time_basis='fictional-day:minutes-from-08:00',cutoff=30,horizon=180,input_sha256='a'*64)

def option(ident,window,after=None):
    row=dict(id=ident,role='payment',revision='r1',source='fictional-record',state='PLANNED' if after else 'SUPPORTED',valid=window,known_at=30,after=after)
    body=dict(rule_revision='policy-r2',rule_source='fictional-policy',rule_window=[30,180],rule_known_at=30,window=window,groups=[dict(id='payment',records=[ident])],selected=[row],required_preparation=[after] if after else [],evidence_status='CONDITIONAL_ACQUISITION' if after else 'OBSERVED_EVIDENCE')
    return dict(option_id=digest(body),**body)
def packet(options,stage='PREPARING'):
    return seal(dict(schema='timed-dossier/v1',binding=copy.deepcopy(BINDING),stage=stage,stage_source='fictional-case-status',stage_known_at=30,status='ROUTES_AVAILABLE' if options else ('VERIFY_SUBMISSION_STATUS' if stage=='ACK_UNKNOWN' else 'NO_ADMITTED_ROUTE' if stage=='PREPARING' else 'REVIEW_EXISTING_CASE'),uncovered_windows=[],record_review=[{'id':r['id'],'disposition':'CONDITIONAL_ACQUISITION' if r['state']=='PLANNED' else 'OBSERVED_SUPPORTED'} for o in options for r in o['selected']],options=options,submission='NOT_PERFORMED'))
def model():
    return dict(now=30,location='library',completed=['print'],released=[],end=dict(location='home',deadline=180),tasks=[dict(id='collect',kind='optional',location='center',duration=10,window=[30,55],fixed=None,after=[]),dict(id='visit',kind='confirmed',location='desk',duration=20,window=[60,80],fixed=60,after=['print']),dict(id='file',kind='required',location='office',duration=10,window=[90,140],fixed=None,after=['visit'])],travel=[dict(**{'from':a,'to':b,'range':[5,10]}) for a in ['library','center','desk','office','home'] for b in ['library','center','desk','office','home'] if a!=b],prior=[dict(id='print',start=20),dict(id='visit',start=60),dict(id='file',start=100)])
def request(m,p):
    return dict(logistics=m,logistics_time_basis=BINDING['time_basis'],expected=copy.deepcopy(BINDING),packet=p,filing_task='file',preparation_tasks=['collect'])
class DossierPlans(unittest.TestCase):
    def test_legal_interval_and_preparation_on_same_plan(self):
        p=plan_dossier(request(model(),packet([option('old',[30,90]),option('new',[90,160],'collect')])));self.assertEqual(p['status'],'CONDITIONAL_PLAN_AVAILABLE');o=next(o for o in p['routes'] if o['status']=='CONDITIONAL_ACQUISITION');self.assertEqual([s['id'] for s in o['plan']['frontier'][0]['stops']],['collect','visit','file']);self.assertEqual(o['plan']['frontier'][0]['optional_count'],0)
    def test_observed_route_retains_valid_prior(self):
        p=plan_dossier(request(model(),packet([option('old',[30,160])])));self.assertEqual(p['status'],'PLAN_AVAILABLE');self.assertEqual(p['routes'][0]['plan']['prior']['status'],'SUPPORTED_IN_MODEL')
    def test_file_must_finish_before_expiry(self):
        p=plan_dossier(request(model(),packet([option('old',[30,95])])));self.assertEqual(p['routes'][0]['status'],'NO_FILING_WINDOW');self.assertEqual(p['status'],'NO_SUPPORTED_FILING_PLAN')
    def test_finish_at_expiry_boundary(self):
        p=plan_dossier(request(model(),packet([option('old',[30,100])])));self.assertEqual(p['routes'][0]['plan']['frontier'][0]['stops'][-1]['finish'],100)
    def test_pending_ack_keeps_protected_visit(self):
        p=plan_dossier(request(model(),packet([],'ACK_UNKNOWN')));self.assertEqual(p['status'],'VERIFY_SUBMISSION_STATUS');self.assertEqual([s['id'] for s in p['recovery']['plan']['frontier'][0]['stops']],['visit']);self.assertEqual(p['recovery']['filing'],'NOT_SCHEDULED')
    def test_missing_route_keeps_completed_history(self):
        p=plan_dossier(request(model(),packet([])));self.assertEqual(p['recovery']['plan']['completed'],['print']);self.assertEqual(p['recovery']['plan']['released'],[])
    def test_wrong_input_hash_even_resealed(self):
        p=packet([option('old',[30,160])]);p['binding']['input_sha256']='b'*64;p=seal(p);self.assertRaises(ValueError,plan_dossier,request(model(),p))
    def test_stale_now(self):
        m=model();m['now']=31;self.assertRaises(ValueError,plan_dossier,request(m,packet([])))
    def test_tampered_packet_without_reseal(self):
        p=packet([option('old',[30,160])]);p['stage']='FILED';self.assertRaises(ValueError,plan_dossier,request(model(),p))
    def test_unknown_travel_upper_is_unresolved(self):
        m=model();m['travel']=[r for r in m['travel'] if r['to']!='office'];p=plan_dossier(request(m,packet([option('old',[30,160])])));self.assertEqual(p['routes'][0]['status'],'TRAVEL_OR_TIMING_UNRESOLVED');self.assertEqual(p['status'],'FILING_PLAN_UNRESOLVED')
    def test_future_evidence_needs_active_task(self):
        p=plan_dossier(request(model(),packet([option('new',[90,160],'unknown')])));self.assertEqual(p['routes'][0]['status'],'ACQUISITION_NOT_PLANNABLE')
    def test_completed_pickup_not_proof_of_document(self):
        m=model();m['tasks']=m['tasks'][1:];m['completed'].append('collect');r=request(m,packet([option('new',[90,160],'collect')]));r['preparation_tasks']=[];p=plan_dossier(r);self.assertEqual(p['routes'][0]['status'],'ACQUISITION_NOT_PLANNABLE')
    def test_failed_joint_route_does_not_cancel_visit(self):
        m=model();m['tasks'][0]['window']=[50,60];p=plan_dossier(request(m,packet([option('new',[90,160],'collect')])));self.assertEqual(p['status'],'NO_SUPPORTED_FILING_PLAN');self.assertEqual(p['recovery']['plan']['frontier'][0]['stops'][0]['start'],60)
    def test_no_silent_drop_of_filing_dependent_commitment(self):
        m=model();m['tasks'][1]['after']=['file'];self.assertRaises(ValueError,plan_dossier,request(m,packet([])))
    def test_no_preparation_marked_released(self):
        p=plan_dossier(request(model(),packet([option('old',[30,160])])));o=p['routes'][0];self.assertEqual(o['omitted_preparation'],['collect']);self.assertEqual(o['plan']['released'],[])
    def test_no_spurious_early_file_window(self):
        p=plan_dossier(request(model(),packet([option('new',[110,120],'collect')])));self.assertEqual(p['routes'][0]['plan']['frontier'][0]['stops'][-1]['start'],110)
    def test_prior_changed_preparation_reported(self):
        m=model();m['prior'].insert(1,dict(id='collect',start=40));p=plan_dossier(request(m,packet([option('old',[30,160])])));self.assertEqual(p['routes'][0]['omitted_prior_proposals'],[{'id':'collect','start':40}])
    def test_protected_filing_not_silently_removed(self):
        m=model();m['tasks'][-1]['kind']='confirmed';m['tasks'][-1]['fixed']=100;self.assertRaises(ValueError,plan_dossier,request(m,packet([])))
    def test_recovery_respects_uncertain_reservation(self):
        m=model();m['tasks'][1]['kind']='uncertain';p=plan_dossier(request(m,packet([])));self.assertEqual(p['recovery']['plan']['unconfirmed_reservations'],['visit'])
    def test_uncovered_rules_cannot_prove_no_plan(self):
        p=packet([]);p['uncovered_windows']=[[30,180]];p=seal(p);r=plan_dossier(request(model(),p));self.assertEqual(r['status'],'FILING_PLAN_UNRESOLVED')
    def test_equal_clock_number_wrong_time_basis(self):
        r=request(model(),packet([option('old',[30,160])]))
        r['logistics_time_basis']='other-day:minutes-from-08:00'
        with self.assertRaisesRegex(ValueError,'time basis'):plan_dossier(r)
    def test_insert_preparation_while_retaining_old_filing_start(self):
        p=plan_dossier(request(model(),packet([option('new',[90,160],'collect')])));o=p['routes'][0]
        self.assertEqual(o['plan']['prior']['status'],'EXCLUDED')
        witness=o['retained_filing_start'];self.assertEqual(witness['status'],'SUPPORTED_IN_MODEL');self.assertEqual(witness['start'],100)
        self.assertEqual([s['start'] for s in witness['plan']['frontier'][0]['stops']],[40,60,100])
    def test_old_filing_start_outside_new_window_not_retained(self):
        p=plan_dossier(request(model(),packet([option('new',[110,140],'collect')])));self.assertEqual(p['routes'][0]['retained_filing_start']['status'],'EXCLUDED')
