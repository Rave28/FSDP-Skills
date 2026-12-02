import copy,json,sys,unittest
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R/'scripts'))
from offers import run
D=json.loads((R/'examples/synthetic-offers.json').read_text())
class TestOffers(unittest.TestCase):
 def test_unknown(self): self.assertEqual(run(D)['offers'][0]['bounds']['commitment'],['1/8','1/4'])
 def test_threshold(self): self.assertEqual([x['commitment_threshold'] for x in run(D)['offers']],['THRESHOLD_UNRESOLVED','THRESHOLD_MET_EVEN_WITH_UNKNOWN'])
 def test_separation(self): self.assertEqual(run(D)['strict_commitment_interval_separations'][0]['minimum_difference'],'1/8')
 def test_no_exposure(self):
  d=copy.deepcopy(D);d['arms'][0]['opportunities'][0]['exposed']=False;self.assertRaises(ValueError,run,d)
 def test_duplicate(self):
  d=copy.deepcopy(D);d['arms'][0]['opportunities'].append(d['arms'][0]['opportunities'][0]);self.assertRaises(ValueError,run,d)
 def test_funnel(self):
  d=copy.deepcopy(D);d['arms'][0]['opportunities'][0]['completion']='no';self.assertRaises(ValueError,run,d)
 def test_denominator(self):
  d=copy.deepcopy(D);d['arms'][0]['opportunities'].append({'id':'new','eligible':True,'exposed':False,'interest':'not_reached','completion':'not_reached','commitment':'not_reached'});self.assertEqual(run(d)['offers'][0]['bounds']['commitment'],['1/8','1/4'])
