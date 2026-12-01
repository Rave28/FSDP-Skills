"""Synthetic contract tests; no native context or model experiment."""
import copy
import unittest
from project_recovered_context import project, digest, load, Invalid
import tempfile
from pathlib import Path


def fixture():
    scope=dict(project_id='P',branch_id='B',target_segment='S',target_through=8,goal_revision='G2')
    def row(slot,rid,value,requires=None,evidence='SOURCE_REPORTED'):
        return dict(slot=slot,admission='EXACT_SOURCE_SPAN',mode='SET',value=value,
                    event_sha256=digest([rid,value]),source_sha256=digest('source-'+rid),
                    source_ref='synthetic-'+rid,span=[1,1],excerpt_sha256=digest('line-'+rid),
                    declared_evidence=evidence,requires=requires or {})
    records={'a':row('a','a',3),'b':row('b','b',9,{'a':'a'}),'u':row('unrelated','u','old')}
    slots={r['slot']:dict(status='RECOVERED',record_id=k,last_verified_record=k,
                         **{x:r[x] for x in ['value','event_sha256','source_sha256','declared_evidence']})
           for k,r in records.items()}
    slots['unrelated']={'status':'GAP','record_id':None,'last_verified_record':'u'}
    report=dict(schema_version=1,status='DECLARED_PROJECTION_RECOVERED_OR_SCOPED_GAPS',
                scope=scope,slots=slots,records=records,semantic_admission_verified=False,
                authority_verified=False,action_authorized=False)
    contract=dict(schema_version=1,scope=copy.deepcopy(scope),consumer='compute-b',required_slots=['b'],
                  admitted_slots={s:dict(event_sha256=None,allowed_evidence=['SOURCE_REPORTED']) for s in ['a','b']})
    return contract,report


def run(c,r):return project(c,r,digest(c),digest(r))


class ProjectionTests(unittest.TestCase):
    def test_transitive_dependency_and_unrelated_gap(self):
        c,r=fixture();p=run(c,r)
        self.assertEqual(p['status'],'DECLARED_PROJECTION_READY')
        self.assertEqual(set(p['packet']['slots']),{'a','b'})
        self.assertEqual(p['packet']['slots']['b']['requires'],{'a':'a'})
        self.assertFalse(p['semantic_sufficiency_verified']);self.assertFalse(p['action_authorized'])
        self.assertEqual(p['payload_sha256'],digest(p['packet']))
    def test_same_projection_survives_unrelated_report_change(self):
        c,r=fixture();first=run(c,r);r['slots']['unrelated']['detail']='different gap'
        second=run(c,r);self.assertNotEqual(first['report_sha256'],second['report_sha256'])
        self.assertEqual(first['payload_sha256'],second['payload_sha256'])
    def test_same_value_new_event_changes_payload(self):
        c,r=fixture();old=run(c,r)['payload_sha256'];r['records']['a']['event_sha256']='f'*64
        r['slots']['a']['event_sha256']='f'*64
        self.assertNotEqual(run(c,r)['payload_sha256'],old)
    def test_pinned_event_does_not_accept_equal_value_new_event(self):
        c,r=fixture();c['admitted_slots']['a']['event_sha256']=r['slots']['a']['event_sha256']
        r['records']['a']['event_sha256']=r['slots']['a']['event_sha256']='f'*64
        self.assertEqual(run(c,r)['status'],'REVIEW_REQUIRED')
    def test_scope_change_requires_review(self):
        c,r=fixture();r['scope']['goal_revision']='G1';out=run(c,r)
        self.assertEqual(out['status'],'REVIEW_REQUIRED');self.assertIsNone(out['packet'])
    def test_stale_report_pin(self):
        c,r=fixture();pin=digest(r);r['slots']['a']['value']=4
        with self.assertRaises(Invalid):project(c,r,digest(c),pin)
    def test_missing_dependency_admission(self):
        c,r=fixture();del c['admitted_slots']['a'];out=run(c,r)
        self.assertEqual(out['status'],'REVIEW_REQUIRED');self.assertIsNone(out['payload_sha256'])
    def test_unrecovered_required_slot_not_replaced_by_history(self):
        c,r=fixture();r['slots']['b']={'status':'GAP','last_verified_record':'b','record_id':None}
        self.assertEqual(run(c,r)['status'],'REVIEW_REQUIRED')
    def test_withdrawal_not_current_value(self):
        c,r=fixture();r['slots']['a']['status']='WITHDRAWN';self.assertEqual(run(c,r)['status'],'REVIEW_REQUIRED')
    def test_dependency_record_changed(self):
        c,r=fixture();r['records']['b']['requires']['a']='old-a';self.assertEqual(run(c,r)['status'],'REVIEW_REQUIRED')
    def test_report_slot_record_typed_mismatch(self):
        c,r=fixture();r['records']['a']['value']=True;r['slots']['a']['value']=1
        self.assertEqual(run(c,r)['status'],'REVIEW_REQUIRED')
    def test_source_report_not_checked_evidence(self):
        c,r=fixture();c['admitted_slots']['a']['allowed_evidence']=['LOCAL_CHECKED']
        self.assertEqual(run(c,r)['status'],'REVIEW_REQUIRED')
    def test_cycle_not_supported(self):
        c,r=fixture();r['records']['a']['requires']={'b':'b'};self.assertEqual(run(c,r)['status'],'REVIEW_REQUIRED')
    def test_no_raw_excerpt_or_unrequested_value(self):
        c,r=fixture();r['records']['b']['excerpt']='private example text';out=run(c,r)
        self.assertNotIn('excerpt',out['packet']['slots']['b']);self.assertNotIn('unrelated',out['packet']['slots'])
    def test_duplicate_keys_rejected(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/'x.json';p.write_text('{"a":1,"a":2}')
            with self.assertRaises(Invalid):load(p)
    def test_exact_contract_pin(self):
        c,r=fixture();pin=digest(c);c['consumer']='different'
        with self.assertRaises(Invalid):project(c,r,pin,digest(r))
    def test_malformed_required_slots(self):
        c,r=fixture();c['required_slots']=['b','b']
        with self.assertRaises(Invalid):run(c,r)
    def test_report_requires_exact_source_admission(self):
        c,r=fixture();r['records']['a']['admission']='SOURCE_REVIEW';self.assertEqual(run(c,r)['status'],'REVIEW_REQUIRED')

if __name__=='__main__':unittest.main()
