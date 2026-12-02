import copy,sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from field_coverage import audit,sha
C='2026-11-29T12:00:00Z'
def data():
 s={'id':'station-A','revision':'s1','crs':'LOCAL_MM:yard-demo','support_kind':'POINT_ZONE','bounds_mm':[0,0,100,100],'quantity':'depth'}
 p={'plan_id':'visits','revision':'v1','stations':[s], 'visits':[{'id':'visit-A','station_id':'station-A','start':'2026-11-29T09:00:00Z','end':'2026-11-29T11:00:00Z'}]}
 r={'observation_id':'o1','event_id':'e1','visit_id':'visit-A','station_id':'station-A','support_sha256':sha(s),'support_revision':'s1','crs':s['crs'],'support_kind':'POINT_ZONE','point_mm':[50,50],'location_error_mm':[2,2],'quantity':'depth','observed_at':'2026-11-29T10:00:00Z','result_at':'2026-11-29T10:01:00Z','available_at':'2026-11-29T10:02:00Z','evidence_kind':'SYNTHETIC','source':'fixture/o1'}
 return p,[r]
class CoverageTests(unittest.TestCase):
 def run_case(self,edit=None):
  p,r=data();edit and edit(p,r);return audit(p,r,C)
 def test_valid(self):self.assertEqual(self.run_case()['visits'][0]['status'],'COVERED')
 def test_no_obs(self):self.assertEqual(self.run_case(lambda p,r:r.clear())['visits'][0]['status'],'MISSING')
 def test_boundary_error(self):self.assertEqual(self.run_case(lambda p,r:r[0].update(point_mm=[99,50]))['visits'][0]['status'],'MISSING')
 def test_closed_boundary(self):self.assertEqual(self.run_case(lambda p,r:r[0].update(point_mm=[98,50]))['visits'][0]['status'],'COVERED')
 def test_stale_support(self):self.assertEqual(self.run_case(lambda p,r:p['stations'][0].update(bounds_mm=[0,0,101,101]))['visits'][0]['status'],'MISSING')
 def test_wrong_crs(self):self.assertEqual(self.run_case(lambda p,r:r[0].update(crs='EPSG:4326'))['visits'][0]['status'],'MISSING')
 def test_support_kind(self):self.assertEqual(self.run_case(lambda p,r:r[0].update(support_kind='AREA'))['visits'][0]['status'],'MISSING')
 def test_early(self):self.assertEqual(self.run_case(lambda p,r:r[0].update(observed_at='2026-11-29T08:59:59Z'))['visits'][0]['status'],'MISSING')
 def test_end_exclusive(self):self.assertEqual(self.run_case(lambda p,r:r[0].update(observed_at='2026-11-29T11:00:00Z',result_at='2026-11-29T11:00:00Z',available_at='2026-11-29T11:00:00Z'))['visits'][0]['status'],'MISSING')
 def test_late(self):self.assertEqual(self.run_case(lambda p,r:r[0].update(available_at='2026-11-29T13:00:00Z'))['visits'][0]['status'],'MISSING')
 def test_multi(self):self.assertEqual(self.run_case(lambda p,r:r.append(dict(r[0],observation_id='o2',event_id='e2')))['visits'][0]['status'],'MULTIPLE_REVIEW')
 def test_event_alias(self):
  p,r=data();r.append(dict(r[0],observation_id='o2'));self.assertRaises(ValueError,audit,p,r,C)
 def test_overlapping_zones(self):
  p,r=data();p['stations'].append(dict(p['stations'][0],id='station-B'));self.assertRaises(ValueError,audit,p,r,C)
 def test_wrong_property(self):self.assertEqual(self.run_case(lambda p,r:r[0].update(quantity='temperature'))['visits'][0]['status'],'MISSING')
 def test_wrong_station(self):self.assertEqual(self.run_case(lambda p,r:r[0].update(station_id='B'))['visits'][0]['status'],'MISSING')
 def test_observation_digest(self):
  p,r=data();self.assertEqual(audit(p,r,C)['visits'][0]['matches'][0]['record_sha256'],sha(r[0]))

 def test_not_due(self):
  p,r=data();r=[];self.assertEqual(audit(p,r,'2026-11-29T08:00:00Z')['visits'][0]['status'],'NOT_YET_DUE')
 def test_open_unfilled(self):
  p,r=data();r=[];self.assertEqual(audit(p,r,'2026-11-29T10:00:00Z')['visits'][0]['status'],'OPEN_UNFILLED')
 def test_overlapping_visits(self):
  p,r=data();p['visits'].append(dict(p['visits'][0],id='visit-B'));self.assertRaises(ValueError,audit,p,r,C)
