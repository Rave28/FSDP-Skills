import copy, json, sys, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from timed_routes import compile_routes
from dossier_contract import validate_packet, digest, seal


def record(i, role, valid=(0,180), state='SUPPORTED', known=0, after=None):
    return dict(id=i,role=role,revision='r1',source=f'fictional-register/{i}@r1',state=state,known_at=known,valid=list(valid) if valid else None,after=after)

def model():
    return dict(case_id='training-1',revision='r2',time_basis='fictional-day:minutes-from-08:00',cutoff=30,horizon=180,stage='PREPARING',stage_source='fictional-case-status@r2',stage_known_at=30,rules=[dict(revision='policy-r1',source='fictional-policy/r1#payment',known_at=0,window=[0,90],groups=[dict(id='identity',alternatives=[['identity']]),dict(id='payment',alternatives=[['invoice','receipt'],['attestation']])]),dict(revision='policy-r2',source='fictional-policy/r2#payment',known_at=30,window=[90,180],groups=[dict(id='identity',alternatives=[['identity']]),dict(id='payment',alternatives=[['attestation']])])],records=[record('identity','identity'),record('invoice','invoice'),record('receipt','receipt'),record('attest','attestation',(40,160),'PLANNED',30,'collect')])

class TimedRoutes(unittest.TestCase):
    def test_rule_change_retains_distinct_routes(self):
        p=compile_routes(model()); self.assertEqual(len(p['options']),3)
        self.assertEqual([(o['rule_revision'],o['window']) for o in p['options'] if o['required_preparation']==[]],[('policy-r1',[30,90])])
    def test_planned_evidence_not_observed(self):
        p=compile_routes(model());o=next(o for o in p['options'] if o['rule_revision']=='policy-r2');self.assertEqual(o['required_preparation'],['collect']);self.assertEqual(o['evidence_status'],'CONDITIONAL_ACQUISITION');self.assertEqual(o['window'],[90,160])
    def test_expired_evidence_not_usable(self):
        m=model();m['records'][2]['valid']=[0,30];self.assertFalse(any(x['id']=='receipt' for o in compile_routes(m)['options'] for x in o['selected']))
    def test_intersection_not_individual_validity(self):
        m=model();m['rules']=m['rules'][:1];m['records'][0]['valid']=[0,40];m['records'][2]['valid']=[40,70];m['records']=m['records'][:3];self.assertEqual(compile_routes(m)['options'],[])
    def test_future_observation_not_used(self):
        m=model();m['records'][2]['known_at']=31;self.assertFalse(any(x['id']=='receipt' for o in compile_routes(m)['options'] for x in o['selected']))
    def test_unadmitted_future_rule_is_gap(self):
        m=model();m['rules'][1]['known_at']=31;p=compile_routes(m);self.assertEqual(p['uncovered_windows'],[[90,180]]);self.assertFalse(any(o['rule_revision']=='policy-r2' for o in p['options']))
    def test_missing_receipt_not_denial(self):
        m=model();m['records'][2]['state']='MISSING';m['records'][2]['valid']=None;m['records']=m['records'][:3];p=compile_routes(m);self.assertEqual(p['status'],'NO_ADMITTED_ROUTE');self.assertEqual(p['submission'],'NOT_PERFORMED')
    def test_pending_ack_blocks_duplicate(self):
        m=model();m['stage']='ACK_UNKNOWN';p=compile_routes(m);self.assertEqual(p['status'],'VERIFY_SUBMISSION_STATUS');self.assertEqual(p['options'],[])
    def test_filed_and_decided_not_preparing(self):
        for stage in ['FILED','DECIDED']:
            m=model();m['stage']=stage;self.assertEqual(compile_routes(m)['options'],[])
    def test_duplicate_record_identity_rejected(self):
        m=model();m['records'].append(copy.deepcopy(m['records'][0]));self.assertRaises(ValueError,compile_routes,m)
    def test_overlapping_known_rules_rejected(self):
        m=model();m['rules'][1]['window'][0]=89;self.assertRaises(ValueError,compile_routes,m)
    def test_invalid_bool_time_rejected(self):
        m=model();m['cutoff']=True;self.assertRaises(ValueError,compile_routes,m)
    def test_planned_record_needs_named_task(self):
        m=model();m['records'][3]['after']=None;self.assertRaises(ValueError,compile_routes,m)
    def test_observed_record_cannot_depend_on_future_collection(self):
        m=model();m['records'][3]['state']='SUPPORTED';self.assertRaises(ValueError,compile_routes,m)
    def test_multiple_records_for_one_role_remain_alternatives(self):
        m=model();m['records'].append(record('receipt2','receipt',(50,80)));p=compile_routes(m);self.assertEqual(len(p['options']),4)
    def test_packet_binding_pinned_to_case_input(self):
        m=model();p=compile_routes(m);self.assertEqual(p['binding']['input_sha256'],digest(m));validate_packet(p)
    def test_rehashed_false_preparation_rejected(self):
        p=compile_routes(model());o=next(o for o in p['options'] if o['required_preparation']);o['required_preparation']=[];o['option_id']=digest({k:v for k,v in o.items() if k!='option_id'});p=seal(p)
        with self.assertRaisesRegex(ValueError,'inconsistent preparation'):validate_packet(p)
    def test_rehashed_wrong_stage_rejected(self):
        p=compile_routes(model());p['stage']='ACK_UNKNOWN';p=seal(p);self.assertRaises(ValueError,validate_packet,p)
    def test_rehashed_uncovered_rule_window_rejected(self):
        p=compile_routes(model());p['uncovered_windows']=[[90,180]];p=seal(p);self.assertRaises(ValueError,validate_packet,p)
    def test_unknown_record_field_rejected(self):
        m=model();m['records'][0]['other_claim']='approved';self.assertRaises(ValueError,compile_routes,m)
    def test_rehashed_group_refs_must_cover_selected(self):
        p=compile_routes(model());o=p['options'][0];o['groups'][0]['records']=['unselected'];o['option_id']=digest({k:v for k,v in o.items() if k!='option_id'});p=seal(p)
        with self.assertRaisesRegex(ValueError,'group record'):validate_packet(p)
    def test_packet_unknown_field_rejected(self):
        p=compile_routes(model());p['authority']='GRANTED';p=seal(p);self.assertRaises(ValueError,validate_packet,p)
    def test_stage_observation_after_cutoff_not_usable(self):
        m=model();m['stage_known_at']=31
        with self.assertRaisesRegex(ValueError,'stage.*cutoff'):compile_routes(m)
    def test_selected_review_contradiction_rejected(self):
        p=compile_routes(model());r=next(r for r in p['record_review'] if r['id']=='identity');r['disposition']='CONFLICTING'
        with self.assertRaisesRegex(ValueError,'review'):validate_packet(seal(p))
    def test_selected_record_missing_from_review_rejected(self):
        p=compile_routes(model());p['record_review']=[]
        with self.assertRaisesRegex(ValueError,'review'):validate_packet(seal(p))
