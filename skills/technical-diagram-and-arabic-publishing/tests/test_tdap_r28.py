import hashlib, tempfile, unittest, zipfile
from pathlib import Path
from tdap_r28 import verify_leader_targets, check_role_archive

SVG='''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 240 130"><rect id="region1" x="60" y="20" width="55" height="40" fill="#f1c8a4" stroke="#333333" stroke-width="1"/><circle id="region2" cx="165" cy="80" r="27" fill="#b4d9f5" stroke="#333333" stroke-width="1"/><line id="leader1" x1="10" y1="40" x2="84" y2="40" stroke="#222222" stroke-width="1.5"/><line id="leader2" x1="230" y1="80" x2="165" y2="80" stroke="#222222" stroke-width="1.5"/></svg>'''

class Leaders(unittest.TestCase):
    def check(self,s,targets=None):
        return verify_leader_targets(s.encode(), targets or {'leader1':'region1','leader2':'region2'}, ['region1','region2'])
    def test_correct(self):self.assertEqual(self.check(SVG)['targets'],{'leader1':'region1','leader2':'region2'})
    def test_wrong_endpoint(self):
        with self.assertRaisesRegex(ValueError,'target mismatch'):self.check(SVG.replace('x2="84" y2="40"','x2="165" y2="80"'))
    def test_gap(self):
        with self.assertRaises(ValueError):self.check(SVG.replace('x2="84" y2="40"','x2="45" y2="40"'))
    def test_boundary(self):
        with self.assertRaises(ValueError):self.check(SVG.replace('x2="84" y2="40"','x2="60" y2="40"'))
    def test_transform(self):
        with self.assertRaises(ValueError):self.check(SVG.replace('id="region1"','id="region1" transform="translate(20)"'))
    def test_hidden(self):
        with self.assertRaises(ValueError):self.check(SVG.replace('id="leader1"','id="leader1" opacity="0"'))
    def test_ambiguous(self):
        with self.assertRaises(ValueError):self.check(SVG.replace('cx="165" cy="80"','cx="84" cy="40"'))
    def test_out_of_bounds(self):
        with self.assertRaises(ValueError):self.check(SVG.replace('x1="230"','x1="300"'))
    def test_extra_primitive(self):
        with self.assertRaises(ValueError):self.check(SVG.replace('</svg>','<rect id="mask" x="0" y="0" width="240" height="130" fill="#ffffff"/></svg>'))
    def test_outside_start(self):
        with self.assertRaises(ValueError):self.check(SVG.replace('x1="10" y1="40"','x1="80" y1="40"'))
    def test_duplicate_id(self):
        with self.assertRaises(ValueError):self.check(SVG.replace('id="region2"','id="region1"'))
    def test_svg_fraction_not_number(self):
        with self.assertRaises(ValueError):self.check(SVG.replace('x2="84"','x2="168/2"'))
    def test_hidden_viewport(self):
        with self.assertRaises(ValueError):self.check(SVG.replace('viewBox="0 0 240 130"','viewBox="0 0 240 130" width="0"'))
    def test_dark_region(self):
        with self.assertRaises(ValueError):self.check(SVG.replace('fill="#f1c8a4"','fill="#222222"'))
    def test_white_line(self):
        with self.assertRaises(ValueError):self.check(SVG.replace('stroke="#222222"','stroke="#ffffff"'))

class Archive(unittest.TestCase):
    def setUp(self):self.t=tempfile.TemporaryDirectory();self.p=Path(self.t.name)/'test.zip'
    def tearDown(self):self.t.cleanup()
    def make(self,files):
        with zipfile.ZipFile(self.p,'w') as z:
            for n,b in files.items():z.writestr(n,b)
    def test_valid(self):
        self.make({'paper.pdf':b'local fixture'});spec={'paper.pdf':{'sha256':hashlib.sha256(b'local fixture').hexdigest(),'role':'learner','surface':'learner_render','reviewed':True}}
        self.assertEqual(check_role_archive(self.p,spec,'learner'),[])
    def test_metadata_leak(self):
        self.make({'paper.pdf':b'x','assets/ASSETS.json':b'{"semantic_scope":"answer"}'});spec={'paper.pdf':{'sha256':hashlib.sha256(b'x').hexdigest(),'role':'learner','surface':'learner_render','reviewed':True}}
        self.assertIn('UNAPPROVED_MEMBER:assets/ASSETS.json',check_role_archive(self.p,spec,'learner'))
    def test_owner_metadata_denied_even_same_role(self):
        b=b'{"answer":"7"}';self.make({'asset.json':b});spec={'asset.json':{'sha256':hashlib.sha256(b).hexdigest(),'role':'learner','surface':'owner_semantics','reviewed':True}}
        self.assertIn('ROLE_OR_SURFACE:asset.json',check_role_archive(self.p,spec,'learner'))
    def test_stale_review(self):
        self.make({'paper.pdf':b'changed'});spec={'paper.pdf':{'sha256':hashlib.sha256(b'old').hexdigest(),'role':'learner','surface':'learner_render','reviewed':True}}
        self.assertIn('BYTES:paper.pdf',check_role_archive(self.p,spec,'learner'))
    def test_unreviewed(self):
        self.make({'paper.pdf':b'x'});spec={'paper.pdf':{'sha256':hashlib.sha256(b'x').hexdigest(),'role':'learner','surface':'learner_render','reviewed':False}}
        self.assertIn('REVIEW_REQUIRED:paper.pdf',check_role_archive(self.p,spec,'learner'))
    def test_missing(self):
        self.make({'paper.pdf':b'x'});self.assertIn('MISSING_MEMBER:other.pdf',check_role_archive(self.p,{'other.pdf':{}},'learner'))
    def test_unsafe_name(self):
        self.make({'../paper.pdf':b'x'});self.assertIn('ARCHIVE_PATH',check_role_archive(self.p,{'paper.pdf':{}},'learner'))

if __name__=='__main__':unittest.main()
