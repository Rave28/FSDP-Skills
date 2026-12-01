import sys,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parent))
from recover_local_publication import publish,canonical,sha
class Recovery(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.r=Path(self.tmp.name)
        self.intent={'task':'tilt','producer':'local','revision':'v1','input_sha256':'a'*64,'output':'result.json'}
        self.capture={'binding':{k:v for k,v in self.intent.items() if k!='output'},'payload':{'Q':[['3/8','5/8'],['1/6','5/6']]}};self.capture['payload_sha256']=sha(canonical(self.capture['payload']));self.write()
    def write(self):
        (self.r/'intent.json').write_bytes(canonical(self.intent));(self.r/'capture.json').write_bytes(canonical(self.capture));self.ip=sha((self.r/'intent.json').read_bytes());self.cp=sha((self.r/'capture.json').read_bytes())
    def pub(self):return publish(self.r,'intent.json','capture.json',self.ip,self.cp)
    def test_actual_conflict_then_recovery(self):
        out=self.r/'result.json';out.mkdir();self.assertEqual(self.pub(),'CONFLICT_RECONCILE');out.rmdir();self.assertEqual(self.pub(),'PUBLISHED_CAPTURE_WITHOUT_PRODUCER_REEXECUTION');self.assertEqual(out.read_bytes(),(self.r/'capture.json').read_bytes());self.assertEqual(self.pub(),'ALREADY_PUBLISHED')
    def test_fault_injection_leaves_capture(self):
        with patch('recover_local_publication.os.link',side_effect=OSError('injected publication failure')):self.assertEqual(self.pub(),'PUBLICATION_UNSUPPORTED_OR_FAILED_RECONCILE')
        self.assertFalse((self.r/'result.json').exists());self.assertEqual(sha((self.r/'capture.json').read_bytes()),self.cp);self.assertFalse(list(self.r.glob('.capture-*')));self.assertEqual(self.pub(),'PUBLISHED_CAPTURE_WITHOUT_PRODUCER_REEXECUTION')
    def test_missing_capture_no_replay(self):
        (self.r/'capture.json').unlink();self.assertEqual(self.pub(),'UNKNOWN_CAPTURE_RECONCILE_NO_RETRY');self.assertFalse((self.r/'result.json').exists())
    def test_valid_hash_wrong_revision(self):
        self.capture['binding']['revision']='v0';self.write();self.assertEqual(self.pub(),'REJECT_STALE_OR_INVALID_CAPTURE')
    def test_changed_consumer_intent(self):
        self.intent['input_sha256']='b'*64;self.write();self.assertEqual(self.pub(),'REJECT_STALE_OR_INVALID_CAPTURE')
    def test_existing_conflict_preserved(self):
        p=self.r/'result.json';p.write_bytes(b'other');self.assertEqual(self.pub(),'CONFLICT_RECONCILE');self.assertEqual(p.read_bytes(),b'other')
    def test_hash_and_payload(self):
        self.capture['payload']['Q']=[];self.write();self.assertEqual(self.pub(),'REJECT_STALE_OR_INVALID_CAPTURE');self.cp='0'*64
        with self.assertRaises(ValueError):self.pub()
    def test_no_path_traversal_or_symlink(self):
        self.intent['output']='../elsewhere';self.write()
        with self.assertRaises(ValueError):self.pub()
        self.intent['output']='result.json';self.write();(self.r/'result.json').symlink_to(self.r/'intent.json')
        with self.assertRaises(ValueError):self.pub()
if __name__=='__main__':unittest.main()
