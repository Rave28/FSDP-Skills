import copy,sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from order_admission import admit,terms_digest

def fixture():
 orders=[dict(id='A',opportunity_id='O1',offer_id='assisted',revision='r1',price=10,advance=2,earliest=1,due=1),dict(id='B',opportunity_id='O2',offer_id='assisted',revision='r1',price=5,advance=0,earliest=1,due=2)]
 return dict(mode='synthetic',currency='CU',as_of=5,orders=orders,events=[dict(id='E'+o['id'],order_id=o['id'],terms_sha256=terms_digest('CU',o),kind='accepted',observed=1,available=2,source='fixture:'+o['id'],evidence_kind='synthetic_fixture') for o in orders])
class AdmissionTests(unittest.TestCase):
 def test_complete(self): self.assertEqual(admit(fixture())['status'],'DECLARED_ACCEPTANCE_READY')
 def test_intent_not_acceptance(self):
  d=fixture();d['events'][0]['kind']='intent';r=admit(d);self.assertEqual(r['status'],'HELD_INPUT');self.assertEqual(r['orders'][0]['status'],'HELD_INTENT')
 def test_late_receipt(self):
  d=fixture();d['events'][0]['available']=6;self.assertEqual(admit(d)['orders'][0]['status'],'HELD_NO_AVAILABLE_RECORD')
 def test_wrong_revision(self):
  d=fixture();d['orders'][0]['revision']='r2';self.assertEqual(admit(d)['orders'][0]['status'],'HELD_TERMS_MISMATCH')
 def test_changed_price(self):
  d=fixture();d['orders'][0]['price']=11;self.assertEqual(admit(d)['status'],'HELD_INPUT')
 def test_withdrawn(self):
  d=fixture();d['events'].append(dict(d['events'][0],id='withdraw',kind='withdrawn',observed=3,available=4));self.assertEqual(admit(d)['orders'][0]['status'],'HELD_WITHDRAWN')
 def test_conflicting_latest(self):
  d=fixture();d['events'].append(dict(d['events'][0],id='conflict',kind='withdrawn'));self.assertEqual(admit(d)['orders'][0]['status'],'HELD_CONFLICT')
 def test_reported_is_not_admitted(self):
  d=fixture();d['events'][0]['evidence_kind']='reported';self.assertEqual(admit(d)['orders'][0]['status'],'HELD_EVIDENCE_KIND')
 def test_synthetic_not_observed(self):
  d=fixture();d['mode']='declared_record_review';self.assertEqual(admit(d)['status'],'HELD_INPUT')
 def test_duplicate_event(self):
  d=fixture();d['events'].append(copy.deepcopy(d['events'][0]));self.assertRaises(ValueError,admit,d)
 def test_duplicate_opportunity(self):
  d=fixture();d['orders'][1]['opportunity_id']='O1';self.assertRaises(ValueError,admit,d)
 def test_invalid_clock(self):
  d=fixture();d['events'][0]['available']=0;self.assertRaises(ValueError,admit,d)
 def test_all_required_orders_retained(self):
  d=fixture();d['events'].pop();r=admit(d);self.assertEqual([x['terms']['id'] for x in r['orders']],['A','B']);self.assertEqual(r['authority'],'NOT_GRANTED')
 def test_pending_cancellation_not_visible(self):
  d=fixture();d['events'].append(dict(d['events'][0],id='withdraw',kind='withdrawn',observed=3,available=6));self.assertEqual(admit(d)['status'],'DECLARED_ACCEPTANCE_READY')
 def test_no_invented_payment(self):
  r=admit(fixture());self.assertNotIn('available_cash',r);self.assertEqual(r['orders'][0]['terms']['advance'],2)
 def test_advance_above_price(self):
  d=fixture();d['orders'][0]['advance']=11;self.assertRaises(ValueError,admit,d)
