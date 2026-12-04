"""Local recovery publication regression; no user artifacts or network."""
from contextlib import closing
import hashlib
import json
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import unittest
from zipfile import ZipFile
try:
    import resource
except ImportError:
    resource=None
import recover_context as rc

SCRIPT=Path(__file__).with_name('recover_context.py').resolve()
PAYLOAD=b'recovered-resource\n'*110
PIN=hashlib.sha256(PAYLOAD).hexdigest()

def restrict_file_size():
    signal.signal(signal.SIGXFSZ,signal.SIG_IGN)
    resource.setrlimit(resource.RLIMIT_FSIZE,(1024,1024))

class RecoveryPublicationTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name);self.db=self.root/'index.sqlite';self.dest=self.root/'recovered.bin'
        self.source=self.root/'source.zip'
        with ZipFile(self.source,'w') as z:z.writestr('payload.bin',PAYLOAD)
        rc.build(self.db,sources=[self.source])
        with closing(rc.connect(self.db)) as c:
            f=rc.artifact(c,'payload.bin',PIN);self.assertEqual(f['status'],'EXPECTED_HASH_MATCH');self.sid=f['candidates'][0]['id']
    def test_publish_and_reject_overwrite(self):
        with closing(rc.connect(self.db)) as c:
            result=rc.copy_artifact(c,self.sid,self.dest)
            self.assertEqual(result['status'],'EXACT_BYTES_COPIED');self.assertEqual(self.dest.read_bytes(),PAYLOAD)
            with self.assertRaises(FileExistsError):rc.copy_artifact(c,self.sid,self.dest)
        self.assertEqual(self.dest.read_bytes(),PAYLOAD)
    def test_stale_archive_is_rejected_before_publication(self):
        with ZipFile(self.source,'a') as z:z.writestr('unrelated.txt','new revision')
        with closing(rc.connect(self.db)) as c:
            with self.assertRaises(ValueError):rc.copy_artifact(c,self.sid,self.dest)
        self.assertFalse(self.dest.exists())
    @unittest.skipUnless(resource is not None and hasattr(signal,'SIGXFSZ'),'POSIX file-size fault model required')
    def test_file_limit_failure_then_retry(self):
        cmd=[sys.executable,'-B',str(SCRIPT),'copy','--db',str(self.db),'--id',str(self.sid),'--out',str(self.dest)]
        first=subprocess.run(cmd,capture_output=True,timeout=15,preexec_fn=restrict_file_size)
        self.assertNotEqual(first.returncode,0);self.assertFalse(self.dest.exists());self.assertEqual(list(self.root.glob('.ack-stage-*')),[])
        second=subprocess.run(cmd,capture_output=True,timeout=15)
        self.assertEqual(second.returncode,0,second.stderr);self.assertEqual(json.loads(second.stdout)['status'],'EXACT_BYTES_COPIED');self.assertEqual(self.dest.read_bytes(),PAYLOAD)

if __name__=='__main__':unittest.main()
