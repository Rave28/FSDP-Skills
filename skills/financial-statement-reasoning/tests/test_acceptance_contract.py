import copy,unittest
from test_delivery_cash import fixture,rebind
from delivery_cash import analyze,digest

class ReceiptBoundary(unittest.TestCase):
 def reject(self,change):
  x=fixture();change(x['acceptance']);rebind(x)
  with self.assertRaises(ValueError):analyze(x)
 def test_duplicate_cross_order_event(self):self.reject(lambda r:r['orders'][1].update(event_ids=r['orders'][0]['event_ids']))
 def test_missing_input_digest(self):self.reject(lambda r:r.pop('input_sha256'))
 def test_bad_input_digest(self):self.reject(lambda r:r.update(input_sha256='not-a-digest'))
 def test_extra_evidence_field(self):self.reject(lambda r:r['orders'][0].update(evidence_kind='reported'))
 def test_duplicate_event_within_order(self):self.reject(lambda r:r['orders'][0]['event_ids'].append(r['orders'][0]['event_ids'][0]))
 def test_held_header_inconsistent(self):self.reject(lambda r:r.update(status='HELD_INPUT'))
 def test_valid_held_receipt(self):
  x=fixture();x['acceptance']['status']='HELD_INPUT';x['acceptance']['orders'][0].update(status='HELD_NO_AVAILABLE_RECORD',event_ids=[]);rebind(x);self.assertEqual(analyze(x)['status'],'HELD_ACCEPTANCE')
 def test_valid_ready_receipt(self):self.assertEqual(analyze(fixture())['minimum_opening']['adaptive'],6)
