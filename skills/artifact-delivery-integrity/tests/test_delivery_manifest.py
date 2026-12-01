import hashlib,sys,tempfile,unittest,zipfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from delivery_manifest import verify

def h(b): return hashlib.sha256(b).hexdigest()

class TestDelivery(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.root=Path(self.tmp.name)
        (self.root/'source.txt').write_bytes(b'editable version 2\n'); (self.root/'export.pdf').write_bytes(b'%PDF-1.7\nfixture, not a rendered PDF\n')
        self.rows=[{'id':'src','path':'source.txt','sha256':h((self.root/'source.txt').read_bytes()),'parents':{},'format':'txt','qa_sha256':None}, {'id':'pdf','path':'export.pdf','sha256':h((self.root/'export.pdf').read_bytes()),'parents':{'src':h((self.root/'source.txt').read_bytes())},'format':'pdf','qa_sha256':h((self.root/'export.pdf').read_bytes())}]
    def tearDown(self): self.tmp.cleanup()
    def test_byte_level_checks(self): self.assertEqual(verify(self.root,self.rows)['status'],'BYTE_BINDINGS_MATCH')
    def test_stale_export_parent(self):
        self.rows[1]['parents']['src']=h(b'editable version 1'); self.assertEqual(verify(self.root,self.rows)['files']['pdf']['status'],'STALE_PARENT')
    def test_missing_file(self):
        (self.root/'export.pdf').unlink(); self.assertEqual(verify(self.root,self.rows)['files']['pdf']['status'],'MISSING')
    def test_modified_after_qa(self):
        (self.root/'export.pdf').write_bytes(b'%PDF-1.7\nnew content'); self.rows[1]['sha256']=h((self.root/'export.pdf').read_bytes()); self.assertEqual(verify(self.root,self.rows)['files']['pdf']['status'],'STALE_QA')
    def test_modified_source_blocked(self):
        (self.root/'source.txt').write_bytes(b'changed'); r=verify(self.root,self.rows); self.assertEqual(r['files']['src']['status'],'HASH_MISMATCH'); self.assertEqual(r['files']['pdf']['status'],'BLOCKED_PARENT')
    def test_unsafe_path(self): self.rows[0]['path']='../source.txt'; self.assertRaises(ValueError,verify,self.root,self.rows)
    def test_duplicate_path(self): self.rows[1]['path']='source.txt'; self.assertRaises(ValueError,verify,self.root,self.rows)
    def test_unknown_parent(self): self.rows[1]['parents']['other']=h(b'unknown'); self.assertRaises(ValueError,verify,self.root,self.rows)
    def test_bad_format(self):
        self.rows[1]['format']='xlsx'; self.assertEqual(verify(self.root,self.rows)['files']['pdf']['status'],'FORMAT_MISMATCH')
    def test_symlink_rejected(self):
        (self.root/'source.txt').unlink(); (self.root/'source.txt').symlink_to(self.root/'export.pdf'); self.assertEqual(verify(self.root,self.rows)['files']['src']['status'],'UNSAFE_PATH')
    def test_zip_renamed_not_ooxml(self):
        p=self.root/'plain.xlsx';
        with zipfile.ZipFile(p,'w') as z: z.writestr('a.txt','x')
        rows=[{'id':'x','path':'plain.xlsx','sha256':h(p.read_bytes()),'format':'xlsx','parents':{},'qa_sha256':None}]
        self.assertEqual(verify(self.root,rows)['files']['x']['status'],'FORMAT_MISMATCH')
    def test_default_content_type_is_valid(self):
        p=self.root/'native.xlsx'
        with zipfile.ZipFile(p,'w') as z:
            z.writestr('xl/workbook.xml','<workbook/>');z.writestr('[Content_Types].xml','<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/></Types>')
        rows=[{'id':'x','path':'native.xlsx','sha256':h(p.read_bytes()),'format':'xlsx','parents':{},'qa_sha256':None}]
        self.assertEqual(verify(self.root,rows)['files']['x']['status'],'MATCH')
    def test_override_precedence(self):
        p=self.root/'native.xlsx'
        with zipfile.ZipFile(p,'w') as z:
            z.writestr('xl/workbook.xml','<workbook/>');z.writestr('[Content_Types].xml','<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/><Override PartName="/xl/workbook.xml" ContentType="application/xml"/></Types>')
        rows=[{'id':'x','path':'native.xlsx','sha256':h(p.read_bytes()),'format':'xlsx','parents':{},'qa_sha256':None}]
        self.assertEqual(verify(self.root,rows)['files']['x']['status'],'FORMAT_MISMATCH')
    def test_cycle(self): self.rows[0]['parents']['pdf']=self.rows[1]['sha256']; self.assertRaises(ValueError,verify,self.root,self.rows)
    def test_empty_file(self):
        (self.root/'source.txt').write_bytes(b''); self.rows[0]['sha256']=h(b''); self.assertEqual(verify(self.root,self.rows)['files']['src']['status'],'EMPTY')
if __name__=='__main__': unittest.main()
