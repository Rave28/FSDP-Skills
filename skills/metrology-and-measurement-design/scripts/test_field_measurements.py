import copy,unittest
from field_measurements import admit,sha
T='2026-11-29T10:00:00+00:00';C='2026-11-29T12:00:00+00:00'
def data():
 bind={'instrument_serial':'serial-A','configuration_signature':'sig-1','datum_id':'base-mark'}
 p={'policy_id':'depth','revision':'p1','configurations':[{'id':'config-A','binding':bind,'quantity':'depth','unit':'mm','required_error_terms':['reference','reading','mounting'],'max_setup_age_seconds':7200}]}
 c={'id':'cal-A','binding':copy.deepcopy(bind),'quantity':'depth','unit':'mm','established_at':'2026-11-29T08:00:00Z','available_at':'2026-11-29T08:30:00Z','valid_from':'2026-11-29T09:00:00Z','valid_until':'2026-11-29T11:00:00Z','raw_range':[0,100],'scale':'1','offset':'-1','hard_errors':{'reference':'1/2','reading':'1/4','mounting':'1/4'},'status':'ADMITTED','evidence_kind':'SYNTHETIC','source':'fixture/cal-A'}
 r={'observation_id':'o1','event_id':'e1','configuration_id':'config-A','binding':copy.deepcopy(bind),'quantity':'depth','unit':'mm','calibration_id':'cal-A','observed_at':T,'result_at':'2026-11-29T10:01:00Z','available_at':'2026-11-29T10:02:00Z','reading':11,'setup_check':{'status':'PASS','binding':copy.deepcopy(bind),'checked_at':'2026-11-29T09:00:00Z','available_at':'2026-11-29T09:01:00Z','source':'fixture/check-A','evidence_kind':'SYNTHETIC'},'evidence_kind':'SYNTHETIC','source':'fixture/o1'}
 return p,[c],[r]
class MeasurementTests(unittest.TestCase):
 def run_case(self,edit=None):
  p,c,r=data();edit and edit(p,c,r);return admit(p,c,r,C)['records'][0]
 def test_interval(self):self.assertEqual(self.run_case()['interval'],['9','11'])
 def test_binding(self):self.assertEqual(self.run_case(lambda p,c,r:r[0]['binding'].update(configuration_signature='new'))['status'],'HELD')
 def test_old_calibration(self):self.assertEqual(self.run_case(lambda p,c,r:c[0]['binding'].update(configuration_signature='old'))['status'],'HELD')
 def test_expiry_equality(self):self.assertEqual(self.run_case(lambda p,c,r:c[0].update(valid_until=T))['status'],'HELD')
 def test_late_evidence(self):self.assertEqual(self.run_case(lambda p,c,r:r[0].update(available_at='2026-11-29T13:00:00Z'))['status'],'HELD')
 def test_late_calibration(self):self.assertEqual(self.run_case(lambda p,c,r:c[0].update(available_at='2026-11-29T13:00:00Z'))['status'],'HELD')
 def test_retroactive_calibration(self):self.assertEqual(self.run_case(lambda p,c,r:c[0].update(established_at='2026-11-29T10:30:00Z',available_at='2026-11-29T10:31:00Z'))['status'],'HELD')
 def test_missing_bound(self):self.assertEqual(self.run_case(lambda p,c,r:c[0]['hard_errors'].pop('mounting'))['status'],'HELD')
 def test_missing_reading(self):self.assertEqual(self.run_case(lambda p,c,r:r[0].update(reading=None))['status'],'HELD')
 def test_zero_reading(self):self.assertEqual(self.run_case(lambda p,c,r:r[0].update(reading=0))['interval'],['-2','0'])
 def test_negative_bound(self):self.assertEqual(self.run_case(lambda p,c,r:c[0]['hard_errors'].update(reading='-1'))['status'],'HELD')
 def test_reading_range(self):self.assertEqual(self.run_case(lambda p,c,r:r[0].update(reading=101))['status'],'HELD')
 def test_setup(self):self.assertEqual(self.run_case(lambda p,c,r:r[0]['setup_check'].update(status='UNKNOWN'))['status'],'HELD')
 def test_scope(self):self.assertEqual(self.run_case(lambda p,c,r:r[0].update(evidence_kind='OBSERVED'))['status'],'HELD')
 def test_unit(self):self.assertEqual(self.run_case(lambda p,c,r:r[0].update(unit='cm'))['status'],'HELD')
 def test_tz(self):self.assertEqual(self.run_case(lambda p,c,r:r[0].update(observed_at='2026-11-29T10:00:00'))['status'],'HELD')
 def test_duplicate_event(self):
  p,c,r=data();r.append(dict(r[0],observation_id='o2'));self.assertRaises(ValueError,admit,p,c,r,C)
 def test_binding_receipt(self):
  p,c,r=data();a=admit(p,c,r,C);self.assertEqual(a['records'][0]['record_sha256'],sha(r[0]));self.assertEqual(a['policy_sha256'],sha(p))
 def test_missing_bound_not_default_zero(self):self.assertNotIn('interval',self.run_case(lambda p,c,r:c[0].pop('hard_errors')))
 def test_boolean_invalid(self):self.assertEqual(self.run_case(lambda p,c,r:r[0].update(reading=True))['status'],'HELD')

 def test_setup_requires_record(self):self.assertEqual(self.run_case(lambda p,c,r:r[0].update(setup_check='PASS'))['status'],'HELD')
 def test_setup_stale(self):self.assertEqual(self.run_case(lambda p,c,r:r[0]['setup_check'].update(checked_at='2026-11-29T07:00:00Z'))['status'],'HELD')
 def test_setup_wrong_binding(self):self.assertEqual(self.run_case(lambda p,c,r:r[0]['setup_check']['binding'].update(configuration_signature='old'))['status'],'HELD')
 def test_setup_after_observation(self):self.assertEqual(self.run_case(lambda p,c,r:r[0]['setup_check'].update(checked_at='2026-11-29T10:10:00Z',available_at='2026-11-29T10:11:00Z'))['status'],'HELD')
 def test_known_invalidation(self):self.assertEqual(self.run_case(lambda p,c,r:c[0].update(invalidated_at='2026-11-29T09:59:00Z',invalidation_available_at='2026-11-29T11:00:00Z'))['status'],'HELD')
 def test_late_invalidation(self):self.assertEqual(self.run_case(lambda p,c,r:c[0].update(invalidated_at='2026-11-29T09:59:00Z',invalidation_available_at='2026-11-29T13:00:00Z'))['status'],'ADMITTED_CONDITIONAL')
 def test_partial_invalidation(self):self.assertEqual(self.run_case(lambda p,c,r:c[0].update(invalidated_at='2026-11-29T09:59:00Z'))['status'],'HELD')
