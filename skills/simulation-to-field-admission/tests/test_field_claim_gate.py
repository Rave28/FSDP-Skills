import unittest,sys,copy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from field_claim_gate import assess, digest


def fixture(kind='SYNTHETIC',interval=('13/10','17/10')):
    b={'schema':'hard-target-result/v1','packet_sha256':'a'*64,'model_sha256':'b'*64,'target_id':'gap','target_unit':'mm','cutoff':'2026-11-29T12:00:00+00:00','evidence_kind':kind,'status':'EXACT_DECLARED_RANGE','interval':list(interval)}
    result={'body':b,'sha256':digest(b)}
    expected={k:b[k] for k in ('packet_sha256','model_sha256','target_id','target_unit','cutoff','evidence_kind')};expected['result_sha256']=result['sha256']
    return {'claim_id':'c','result':result,'expected':expected,'comparison':'>','threshold':'6/5'}

class ClaimTests(unittest.TestCase):
    def test_synthetic_never_field_promoted(self):
        r=assess(fixture());self.assertEqual(r['decision'],'SUPPORTED_CONDITIONAL');self.assertEqual(r['field_status'],'SIMULATION_ONLY')
    def test_observed_still_requires_field_bridge(self):
        r=assess(fixture('OBSERVED'));self.assertEqual(r['field_status'],'FIELD_LINK_UNRESOLVED')
    def test_strict_boundary(self):
        x=fixture(interval=('6/5','6/5'));self.assertEqual(assess(x)['decision'],'REFUTED_CONDITIONAL');x['comparison']='>=';self.assertEqual(assess(x)['decision'],'SUPPORTED_CONDITIONAL')
    def test_stale_result_pin(self):
        x=fixture();x['result']['body']['interval']=['2','3'];x['result']['sha256']=digest(x['result']['body']);self.assertEqual(assess(x)['decision'],'HOLD_BINDING_MISMATCH')
    def test_wrong_target(self):
        x=fixture();x['expected']['target_id']='other';self.assertEqual(assess(x)['decision'],'HOLD_BINDING_MISMATCH')
    def test_inconsistent_record(self):
        x=fixture();b=x['result']['body'];b['status']='INCONSISTENT_RECORD';b.pop('interval');x['result']['sha256']=x['expected']['result_sha256']=digest(b);self.assertEqual(assess(x)['decision'],'INCONSISTENT_DECLARED_MODEL')
