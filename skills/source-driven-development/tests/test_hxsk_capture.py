import json,sys,unittest
from dataclasses import replace
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from evidence_reuse import make_capture,project,Receipt,decide

class CaptureTransfer(unittest.TestCase):
    def setUp(self):
        self.raw=b'{"gain":4,"offset":-3,"unit":"mV"}'
        self.c=make_capture(('calibration/bridge','device-A','public-calibration'),'"a7"',self.raw)
        self.r=Receipt(self.c.key,self.c.digest,self.c.etag,304,self.c.etag)
        self.p=project(self.c,['gain'])
    def test_current_projection_insufficient_for_absolute_measurement(self):
        keys=['gain','offset','unit'];mode,values=decide(self.c,self.p,self.r,keys,self.raw)
        direct={k:json.loads(self.raw)[k] for k in keys}
        self.assertEqual((mode,values),('REPROJECT_RAW',direct));self.assertEqual(values['gain']*6+values['offset'],21)
        self.assertEqual(decide(self.c,self.p,self.r,keys,None)[0],'REACQUIRE')
    def test_known_gain_no_extra_retrieval(self):
        self.assertEqual(decide(self.c,self.p,self.r,['gain'],None),('REUSE_PROJECTION',{'gain':4}))
    def test_same_validator_wrong_capture_or_device_is_rejected(self):
        other=make_capture(('calibration/bridge','device-B','public-calibration'),'"a7"',b'{"gain":8}')
        self.assertEqual(decide(self.c,self.p,Receipt(other.key,other.digest,other.etag,304,other.etag),['gain'],None)[0],'REACQUIRE')
        self.assertEqual(decide(self.c,self.p,replace(self.r,capture_digest=other.digest),['gain'],None)[0],'REACQUIRE')
    def test_unpaired_later_validator_and_disallowed_use(self):
        self.assertEqual(decide(replace(self.c,paired=False),self.p,self.r,['gain'],None)[0],'REACQUIRE')
        self.assertEqual(decide(self.c,self.p,self.r,['gain'],None,allowed=False)[0],'HOLD')
    def test_wrong_bytes_or_missing_field_never_reconstructs(self):
        self.assertEqual(decide(self.c,self.p,self.r,['offset'],b'{"offset":-3}')[0],'REACQUIRE')
        self.assertEqual(decide(self.c,self.p,self.r,['precision'],self.raw)[0],'REACQUIRE')
if __name__=='__main__':unittest.main()
