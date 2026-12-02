import unittest,copy
from test_order_admission import fixture
from order_admission import admit
from acceptance_contract import validate_receipt
class ProducerBoundary(unittest.TestCase):
 def test_ready(self):self.assertIsNone(validate_receipt(admit(fixture())))
 def test_all_held_types(self):
  for kind in ('intent','rejected','withdrawn'):
   x=fixture();x['events'][0]['kind']=kind;self.assertIsNone(validate_receipt(admit(x)))
 def test_no_available_event(self):
  x=fixture();x['events']=[];self.assertIsNone(validate_receipt(admit(x)))
 def test_conflict(self):
  x=fixture();x['events'].append(dict(x['events'][0],id='different',kind='intent'));self.assertIsNone(validate_receipt(admit(x)))
 def test_ready_inconsistent_row(self):
  x=admit(fixture());x['orders'][0]['status']='HELD_INTENT'
  with self.assertRaises(ValueError):validate_receipt(x)
 def test_unknown_fields(self):
  x=admit(fixture());x['orders'][0]['evidence_kind']='reported'
  with self.assertRaises(ValueError):validate_receipt(x)
 def test_wrong_terms_digest(self):
  x=admit(fixture());x['orders'][0]['terms']['price']+=1
  with self.assertRaises(ValueError):validate_receipt(x)
