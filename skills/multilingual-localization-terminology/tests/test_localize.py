import copy,json,sys,unittest
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R/'scripts'))
from localize import run
D=json.loads((R/'examples/reservation.json').read_text())
class TestLocalization(unittest.TestCase):
 def test_arabic(self): self.assertIn('تم استلام الطلب',run(D)['segments'][0]['rendered']['ar'])
 def test_missing_var(self):
  d=copy.deepcopy(D);d['segments'][0]['translations']['fr']='{term:received}';self.assertRaises(ValueError,run,d)
 def test_term_confusion(self):
  d=copy.deepcopy(D);d['segments'][0]['translations']['fr']=d['segments'][0]['translations']['fr'].replace('term:received','term:confirmed');self.assertRaises(ValueError,run,d)
 def test_duplicate_token(self):
  d=copy.deepcopy(D);d['segments'][0]['translations']['ar']+=' {var:ref}';self.assertRaises(ValueError,run,d)
 def test_unknown_braces(self):
  d=copy.deepcopy(D);d['segments'][0]['translations']['en']+=' {x}';self.assertRaises(ValueError,run,d)
 def test_direction_override(self):
  d=copy.deepcopy(D);d['segments'][0]['translations']['ar']+='\u202e';self.assertRaises(ValueError,run,d)
 def test_semantic_limitation(self):
  d=copy.deepcopy(D);d['segments'][0]['translations']['en']=d['segments'][0]['translations']['en'].replace('Do not travel yet.','Travel now.');self.assertEqual(run(d)['segments'][0]['semantic_review'],'REQUIRED_NOT_AUTOMATIC')
