import copy, json, sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts'))
from acceptance_contract import digest
from settlement_worlds import reconcile, allocation_frontier

# The example is a declared synthetic opening receivable and bank snapshot.
def fixture():
    return json.loads((Path(__file__).resolve().parents[1]/'examples/settlement-ambiguity.json').read_text())
def run(d): return reconcile(d,digest(d))
def row(d,k): return d['payment_snapshot']['records'][k]
def sync(d):
    s=d['payment_snapshot'];s['active_rows']=[dict(record_id=k,event_at=v['event_at'],values=v['values']) for k,v in sorted(s['records'].items()) if v['state']=='ACTIVE'];return d

def values(d,k):return row(d,k)['values']

class SettlementTests(unittest.TestCase):
    def test_joint_not_cartesian(self):
        r=run(fixture());self.assertEqual(r['status'],'EXACT_DECLARED_RECONCILIATION');self.assertEqual(r['remaining_vectors'],[[0,5],[5,0]])
        self.assertEqual(r['total_remaining_range'],[5,5]);self.assertEqual(r['observed_receipts'],10)
        self.assertEqual(r['case_decisions']['A']['state'],'ALLOCATION_UNRESOLVED');self.assertEqual(r['case_decisions']['B']['state'],'ALLOCATION_UNRESOLVED')
    def test_cash_invariant_while_eligibility_changes(self):
        a=fixture();b=copy.deepcopy(a);v=values(b,'p1');v['eligibility']=json.dumps({'B':b['claims'][1]['terms_sha256']});sync(b)
        x,y=run(a),run(b);self.assertEqual(x['cash_content_sha256'],y['cash_content_sha256']);self.assertNotEqual(x['model_sha256'],y['model_sha256']);self.assertEqual(y['remaining_vectors'],[[5,0]])
    def test_stale_expected_input(self):
        a=fixture();pin=digest(a);a['as_of']+=1;a['payment_snapshot']['query']['as_of']+=1
        with self.assertRaises(ValueError):reconcile(a,pin)
    def test_wrong_receipt_pin(self):
        a=fixture();a['acceptance_sha256']='0'*64
        with self.assertRaises(ValueError):run(a)
    def test_historical_receipt_not_delivery_evidence(self):
        a=fixture();a['claims']=[]
        with self.assertRaises(ValueError):run(a)
    def test_claim_amount_exceeds_terms(self):
        a=fixture();a['claims'][0]['opening_amount']=11
        with self.assertRaises(ValueError):run(a)
    def test_changed_terms_even_if_amount_same(self):
        a=fixture();a['claims'][0]['terms_sha256']='0'*64
        with self.assertRaises(ValueError):run(a)
    def test_payment_wrong_terms(self):
        a=fixture();values(a,'p1')['eligibility']=json.dumps({'B':'0'*64});sync(a)
        with self.assertRaises(ValueError):run(a)
    def test_unapplied_possible_changes_total(self):
        a=fixture();values(a,'p1')['unapplied']='true';sync(a);r=run(a)
        self.assertEqual(r['total_remaining_range'],[5,10]);self.assertEqual(r['unapplied_range'],[0,5]);self.assertEqual(r['observed_receipts'],10)
    def test_missing_expected_payment_not_zero(self):
        a=fixture();row(a,'p1').update(state='NOT_OBSERVED',revision=None,event_at=None,values=None,observation_ids=[]);a['payment_snapshot']['admitted_count']=len(row(a,'p2')['observation_ids']);sync(a);r=run(a)
        self.assertEqual(r['status'],'HELD_COVERAGE');self.assertNotIn('case_decisions',r)
    def test_incomplete_population(self):
        a=fixture();a['coverage']='INCOMPLETE';self.assertEqual(run(a)['status'],'HELD_COVERAGE')
    def test_unexpected_payment_held(self):
        a=fixture();a['payment_snapshot']['records']['p3']=copy.deepcopy(row(a,'p1'));row(a,'p3')['observation_ids']=['unexpected'];a['payment_snapshot']['admitted_count']+=1;sync(a);self.assertEqual(run(a)['status'],'HELD_COVERAGE')
    def test_conflicting_revision_held(self):
        a=fixture();row(a,'p1').update(state='UNRESOLVED',revision=None,event_at=None,values=None,issues=['CONFLICTING_REVISION']);sync(a);a['payment_snapshot']['status']='UNRESOLVED_RECORDS';self.assertEqual(run(a)['status'],'HELD_COVERAGE')
    def test_same_observation_cannot_support_two_records(self):
        a=fixture();row(a,'p2')['observation_ids']=row(a,'p1')['observation_ids'];sync(a)
        with self.assertRaises(ValueError):run(a)
    def test_admitted_count_mismatch(self):
        a=fixture();a['payment_snapshot']['admitted_count']+=1
        with self.assertRaises(ValueError):run(a)
    def test_source_mode_retained(self):
        self.assertEqual(run(fixture())['evidence_regime'],'synthetic')
    def test_currency_mismatch(self):
        a=fixture();values(a,'p1')['currency']='USD';sync(a)
        with self.assertRaises(ValueError):run(a)
    def test_period_mismatch(self):
        a=fixture();a['payment_snapshot']['query']['window'][0]-=1
        with self.assertRaises(ValueError):run(a)
    def test_future_event(self):
        a=fixture();row(a,'p1')['event_at']=a['closing_at']+1;sync(a)
        with self.assertRaises(ValueError):run(a)
    def test_disagreeing_active_rows(self):
        a=fixture();a['payment_snapshot']['active_rows']=[]
        with self.assertRaises(ValueError):run(a)
    def test_boolean_not_integer_amount(self):
        a=fixture();a['claims'][0]['opening_amount']=True
        with self.assertRaises(ValueError):run(a)
    def test_noncanonical_amount(self):
        a=fixture();values(a,'p1')['amount']='5.0';sync(a)
        with self.assertRaises(ValueError):run(a)
    def test_duplicate_eligibility_keys(self):
        a=fixture();values(a,'p1')['eligibility']='{"A":"x","A":"y"}';sync(a)
        with self.assertRaises(ValueError):run(a)
    def test_empty_worlds_not_zero(self):
        a=fixture();values(a,'p2')['amount']='20';sync(a);r=run(a);self.assertEqual(r['status'],'INCONSISTENT');self.assertNotIn('case_decisions',r)
    def test_exact_different_history_same_residual(self):
        f=allocation_frontier((5,5),[(5,(0,1),False),(5,(0,1),False)]);self.assertEqual(set(f),{(0,0)})
    def test_frontier_limit_explicit(self):
        self.assertIsNone(allocation_frontier((5,5),[(5,(0,1),False)],limit=1))
    def test_no_due_before_invoice_due(self):
        a=fixture();a['claims'][0]['due_at']=a['closing_at']+1;r=run(a);self.assertFalse(r['case_decisions']['A']['due_by_close'])
    def test_historical_admission_not_current_approval(self):
        self.assertEqual(run(fixture())['authority'],'NOT_GRANTED')
    def test_receivable_conservation_all_worlds(self):
        r=run(fixture());self.assertTrue(all(sum(v)==15-10 for v in r['remaining_vectors']))
    def test_input_not_mutated(self):
        a=fixture();b=copy.deepcopy(a);run(a);self.assertEqual(a,b)

if __name__=='__main__':unittest.main()
