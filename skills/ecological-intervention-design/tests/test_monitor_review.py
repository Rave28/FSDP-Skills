import copy,sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from monitor_review import review
C='2026-11-29T12:00:00+00:00';H='a'*64;P='b'*64;S='c'*64;R='d'*64;O='e'*64
def data():
 d={'review_id':'day','revision':'r1','cutoff':C,'measurement_policy_sha256':H,'calibration_set_sha256':P,'visit_plan_sha256':S,'record_set_sha256':R,'evidence_kind':'SYNTHETIC','required_visits':['va'],'guards':[{'id':'a','visit_id':'va','station_id':'A','configuration_id':'cfg-A','quantity':'depth','unit':'mm','relation':'<=','threshold':10}]}
 m={'policy_sha256':H,'calibration_set_sha256':P,'record_set_sha256':R,'cutoff':C,'records':[{'observation_id':'o1','record_sha256':O,'event_id':'e1','status':'ADMITTED_CONDITIONAL','configuration_id':'cfg-A','quantity':'depth','unit':'mm','interval':['8','10'],'evidence_kind':'SYNTHETIC'}]}
 g={'plan_sha256':S,'record_set_sha256':R,'cutoff':C,'visits':[{'visit_id':'va','station_id':'A','quantity':'depth','status':'COVERED','matches':[{'observation_id':'o1','event_id':'e1','record_sha256':O}]}]}
 return d,m,g
class MonitorTests(unittest.TestCase):
 def run_case(self,edit=None):
  d,m,g=data();edit and edit(d,m,g);return review(d,m,g)
 def test_meets_equality(self):self.assertEqual(self.run_case()['status'],'GUARDS_MET_IN_DECLARED_SCOPE')
 def test_no_authority(self):self.assertEqual(self.run_case()['authority'],'NOT_GRANTED')
 def test_breach(self):self.assertEqual(self.run_case(lambda d,m,g:m['records'][0].update(interval=['11','12']))['status'],'REVIEW_PAUSE_PROPOSAL')
 def test_overlap(self):self.assertEqual(self.run_case(lambda d,m,g:m['records'][0].update(interval=['9','11']))['status'],'REINSPECT_REQUIRED')
 def test_lower_bound(self):self.assertEqual(self.run_case(lambda d,m,g:d['guards'][0].update(relation='>=',threshold=8))['status'],'GUARDS_MET_IN_DECLARED_SCOPE')
 def test_missing(self):self.assertEqual(self.run_case(lambda d,m,g:g['visits'][0].update(status='MISSING',matches=[]))['status'],'REINSPECT_REQUIRED')
 def test_held(self):self.assertEqual(self.run_case(lambda d,m,g:m['records'][0].update(status='HELD'))['status'],'REINSPECT_REQUIRED')
 def test_mixed_receipt(self):self.assertEqual(self.run_case(lambda d,m,g:g['visits'][0]['matches'][0].update(record_sha256='f'*64))['status'],'REINSPECT_REQUIRED')
 def test_wrong_unit(self):self.assertEqual(self.run_case(lambda d,m,g:m['records'][0].update(unit='cm'))['status'],'REINSPECT_REQUIRED')
 def test_synthetic_not_observed(self):self.assertEqual(self.run_case(lambda d,m,g:d.update(evidence_kind='OBSERVED'))['status'],'REINSPECT_REQUIRED')
 def test_wrong_station(self):self.assertEqual(self.run_case(lambda d,m,g:g['visits'][0].update(station_id='B'))['status'],'REINSPECT_REQUIRED')
 def test_multiplicity(self):self.assertEqual(self.run_case(lambda d,m,g:g['visits'][0].update(status='MULTIPLE_REVIEW'))['status'],'REINSPECT_REQUIRED')
 def test_stale_plan(self):
  d,m,g=data();g['plan_sha256']='f'*64;self.assertRaises(ValueError,review,d,m,g)
 def test_stale_calibration_set(self):
  d,m,g=data();m['calibration_set_sha256']='f'*64;self.assertRaises(ValueError,review,d,m,g)
 def test_cross_cutoff(self):
  d,m,g=data();m['cutoff']='2026-11-29T11:00:00Z';self.assertRaises(ValueError,review,d,m,g)
 def test_empty(self):
  d,m,g=data();d['guards']=[];self.assertRaises(ValueError,review,d,m,g)
 def test_inverted_interval(self):self.assertEqual(self.run_case(lambda d,m,g:m['records'][0].update(interval=['10','9']))['status'],'REINSPECT_REQUIRED')
 def test_one_breach_not_hidden_by_missing(self):
  def edit(d,m,g):
   m['records'][0]['interval']=['11','12'];d['required_visits'].append('vb');d['guards'].append(dict(d['guards'][0],id='b',visit_id='vb',station_id='B'))
  self.assertEqual(self.run_case(edit)['status'],'REVIEW_PAUSE_PROPOSAL')

 def test_omitted_guard_visit(self):
  d,m,g=data();d['required_visits'].append('vb');self.assertRaises(ValueError,review,d,m,g)
 def test_reused_observation(self):
  d,m,g=data();g['visits'].append(dict(g['visits'][0],visit_id='vb'));self.assertRaises(ValueError,review,d,m,g)
 def test_raw_set_mismatch(self):
  d,m,g=data();g['record_set_sha256']='f'*64;self.assertRaises(ValueError,review,d,m,g)

 def test_wrong_valid_configuration(self):self.assertEqual(self.run_case(lambda d,m,g:m['records'][0].update(configuration_id='cfg-B'))['status'],'REINSPECT_REQUIRED')
