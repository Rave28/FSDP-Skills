import copy, itertools, sys, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from revision_projection import snapshot, compare

def row(obs='o1',key='001',rev=1,known=10,event=9,value='DONE',op='UPSERT'):
    return dict(observation_id=obs,record_id=key,revision=rev,known_at=known,event_at=event if op=='UPSERT' else None,operation=op,values={'outcome':value} if op=='UPSERT' else {})
def model(*rows):
    return dict(stream_id='service-period',time_basis='integer UTC minutes from declared origin',fields=['outcome'],expected_ids=['001','002'],window=[0,10],observations=list(rows))

class RevisionTests(unittest.TestCase):
    def test_late_record_is_not_available_earlier(self):
        m=model(row(known=12));self.assertEqual(snapshot(m,11)['records']['001']['state'],'NOT_OBSERVED');self.assertEqual(snapshot(m,12)['records']['001']['state'],'ACTIVE')
    def test_corrected_history_not_rewritten(self):
        m=model(row(),row('o2',rev=2,known=14,value='OPEN'));self.assertEqual(snapshot(m,10)['records']['001']['values'],{'outcome':'DONE'});self.assertEqual(snapshot(m,14)['records']['001']['values'],{'outcome':'OPEN'})
    def test_future_content_does_not_change_past(self):
        a=model(row());b=model(row(),row('o2',rev=2,known=14,value='OPEN'));self.assertEqual(snapshot(a,10),snapshot(b,10))
    def test_future_unlisted_key_does_not_leak(self):
        a=model(row());b=model(row(),row('o2',key='003',known=14));self.assertEqual(snapshot(a,10),snapshot(b,10))
    def test_duplicate_observation_not_double_counted(self):
        m=model(row(),row('o2',known=11));s=snapshot(m,11);self.assertEqual(len(s['active_rows']),1);self.assertEqual(s['records']['001']['observation_ids'],['o1','o2'])
    def test_duplicate_is_evidence_only(self):
        d=compare(model(row(),row('o2',known=11)),10,11);self.assertEqual(d['semantic_changes'],[]);self.assertEqual(d['evidence_only_changes'],['001'])
    def test_equal_replacement_is_evidence_only(self):
        d=compare(model(row(),row('o2',rev=2,known=11)),10,11);self.assertEqual(d['evidence_only_changes'],['001'])
    def test_same_revision_conflict_is_held(self):
        m=model(row(),row('o2',known=11,value='OPEN'));self.assertEqual(snapshot(m,11)['records']['001']['state'],'UNRESOLVED');self.assertFalse(snapshot(m,11)['active_rows'])
    def test_conflict_not_resolved_by_later_revision_automatically(self):
        m=model(row(),row('o2',known=11,value='OPEN'),row('o3',rev=2,known=12));self.assertEqual(snapshot(m,12)['records']['001']['state'],'UNRESOLVED')
    def test_out_of_order_missing_revision_held_then_recovered(self):
        m=model(row('o2',rev=2,known=10,value='OPEN'),row(known=11));self.assertEqual(snapshot(m,10)['records']['001']['state'],'UNRESOLVED');self.assertEqual(snapshot(m,11)['records']['001']['values'],{'outcome':'OPEN'})
    def test_retraction_does_not_resurrect_original(self):
        m=model(row(),row('o2',rev=2,known=14,op='RETRACT'));self.assertEqual(snapshot(m,14)['records']['001']['state'],'RETRACTED');self.assertFalse(snapshot(m,14)['active_rows'])
    def test_explicit_reinstatement(self):
        m=model(row(),row('o2',rev=2,known=14,op='RETRACT'),row('o3',rev=3,known=15));self.assertEqual(snapshot(m,15)['records']['001']['state'],'ACTIVE')
    def test_retraction_as_first_revision_unresolved(self):
        self.assertEqual(snapshot(model(row(op='RETRACT')),10)['records']['001']['state'],'UNRESOLVED')
    def test_correct_then_filter_by_event_time(self):
        m=model(row(),row('o2',rev=2,known=14,event=10));self.assertEqual(snapshot(m,14)['records']['001']['state'],'OUTSIDE_WINDOW');self.assertFalse(snapshot(m,14)['active_rows'])
    def test_corrected_event_enters_window(self):
        m=model(row(event=10),row('o2',rev=2,known=14,event=0));self.assertEqual(snapshot(m,10)['records']['001']['state'],'OUTSIDE_WINDOW');self.assertEqual(snapshot(m,14)['records']['001']['state'],'ACTIVE')
    def test_missing_expected_record_is_not_zero(self):
        self.assertEqual(snapshot(model(row()),10)['records']['002']['state'],'NOT_OBSERVED')
    def test_new_identity_retained(self):
        self.assertEqual(snapshot(model(row(key='0001')),10)['active_rows'][0]['record_id'],'0001')
    def test_same_count_different_records(self):
        m=model(row(),row('o2',key='002',value='OPEN'),row('o3',rev=2,known=11,value='OPEN'),row('o4',key='002',rev=2,known=11));d=compare(m,10,11);self.assertEqual(d['semantic_changes'],['001','002'])
    def test_row_order_invariance(self):
        m=model(row(),row('o2',rev=2,known=11,value='OPEN'),row('o3',key='002'));s=snapshot(m,11)
        for p in itertools.permutations(m['observations']):
            x=dict(m,observations=list(p));self.assertEqual(snapshot(x,11),s)
    def test_no_admitted_changes_across_empty_interval(self):
        d=compare(model(row()),10,20);self.assertEqual(d['semantic_changes'],[]);self.assertEqual(d['evidence_only_changes'],[])
    def test_duplicate_observation_id_rejected(self):
        with self.assertRaises(ValueError):snapshot(model(row(),row(key='002')),10)
    def test_event_after_known_at_rejected(self):
        with self.assertRaises(ValueError):snapshot(model(row(event=11)),10)
    def test_boolean_revision_rejected(self):
        with self.assertRaises(ValueError):snapshot(model(row(rev=True)),10)
    def test_partial_payload_rejected(self):
        m=model(row());m['observations'][0]['values']={}
        with self.assertRaises(ValueError):snapshot(m,10)
    def test_unrecognized_fields_rejected(self):
        m=model(row());m['observations'][0]['values']['other']='unknown'
        with self.assertRaises(ValueError):snapshot(m,10)
    def test_retraction_payload_rejected(self):
        r=row(op='RETRACT');r['values']={'outcome':'DONE'}
        with self.assertRaises(ValueError):snapshot(model(r),10)
    def test_reverse_cutoffs_rejected(self):
        with self.assertRaises(ValueError):compare(model(row()),11,10)
    def test_noninteger_time_rejected(self):
        with self.assertRaises(ValueError):snapshot(model(row()),True)
    def test_no_source_mutation(self):
        m=model(row(),row('o2',rev=2,known=14));original=copy.deepcopy(m);compare(m,10,14);self.assertEqual(m,original)
    def test_history_gap_does_not_exhaust_memory(self):
        self.assertEqual(snapshot(model(row(rev=10**12)),10)['records']['001']['state'],'UNRESOLVED')
    def test_future_conflict_not_used_until_available(self):
        m=model(row(),row('o2',known=14,value='OPEN'));self.assertEqual(snapshot(m,10)['records']['001']['state'],'ACTIVE');self.assertEqual(snapshot(m,14)['records']['001']['state'],'UNRESOLVED')

if __name__=='__main__':unittest.main()
