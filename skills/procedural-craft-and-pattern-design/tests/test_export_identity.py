import hashlib,json,subprocess,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class ExportIdentity(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name)
        self.src=ROOT/'examples/ribbon-variants.json';self.dest=self.root/'packet'
    def run_export(self,src=None):return subprocess.run([sys.executable,'-B',str(ROOT/'scripts/export_pattern.py'),str(src or self.src),str(self.dest)],capture_output=True,text=True)
    def test_source_and_member_identity(self):
        self.assertEqual(self.run_export().returncode,0)
        m=json.loads((self.dest/'export-manifest.json').read_text());self.assertEqual(m['source_sha256'],hashlib.sha256(self.src.read_bytes()).hexdigest())
        self.assertEqual(set(m['files']),{'ribbon-1-loops.svg','ribbon-2-loops.svg','pattern-ledger.json'})
        for k,h in m['files'].items():self.assertEqual(h,hashlib.sha256((self.dest/k).read_bytes()).hexdigest())
    def test_existing_nonempty_refused_unchanged(self):
        self.dest.mkdir();p=self.dest/'ribbon-2-loops.svg';p.write_text('old');r=self.run_export(ROOT/'examples/blank-contrast.json')
        self.assertNotEqual(r.returncode,0);self.assertEqual(list(self.dest.iterdir()),[p]);self.assertEqual(p.read_text(),'old')
    def test_empty_dir_supported(self):
        self.dest.mkdir();self.assertEqual(self.run_export().returncode,0);self.assertTrue((self.dest/'export-manifest.json').is_file())
    def test_partial_search_not_promoted(self):
        src=self.root/'small.json';d=json.loads(self.src.read_text());d['search_limit']=1;src.write_text(json.dumps(d));self.assertEqual(self.run_export(src).returncode,0)
        m=json.loads((self.dest/'export-manifest.json').read_text());self.assertEqual(m['search_status'],'SEARCH_LIMIT');self.assertEqual(set(m['files']),{'pattern-ledger.json'})
if __name__=='__main__':unittest.main()
