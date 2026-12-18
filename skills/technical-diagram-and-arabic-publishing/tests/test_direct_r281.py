import copy,hashlib,tempfile,unittest,zipfile
from pathlib import Path
from tdap_r28 import verify_leader_targets,check_role_archive
from test_tdap_r28 import SVG
H=lambda b:hashlib.sha256(b).hexdigest()
class Direct(unittest.TestCase):
    def test_A09_overlap(self):
        s=SVG.replace('cx="165" cy="80"','cx="126" cy="55"').replace('x2="165" y2="80"','x2="126" y2="55"')
        with self.assertRaises(ValueError):verify_leader_targets(s.encode(),{'leader1':'region1','leader2':'region2'},['region1','region2'])
    def archive(self,kind):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'a.zip';b=b'fixture';spec={'paper.pdf':{'sha256':H(b),'role':'learner','surface':'learner_render','reviewed':True}}
            with zipfile.ZipFile(p,'w') as z:
                i=zipfile.ZipInfo('paper.pdf')
                if kind=='comment':z.comment=b'SOLUTION:35'
                if kind=='member_comment':i.comment=b'SOLUTION:35'
                if kind=='extra':i.extra=b'\x99\x99\x02\x00AB'
                z.writestr(i,b)
                if kind=='alias':z.writestr('./paper.pdf',b);spec['./paper.pdf']=copy.deepcopy(spec['paper.pdf'])
            return check_role_archive(p,spec,'learner')
    def test_A10_archive_comment(self):self.assertTrue(self.archive('comment'))
    def test_A11_member_comment(self):self.assertTrue(self.archive('member_comment'))
    def test_A11_extra(self):self.assertTrue(self.archive('extra'))
    def test_A12_alias(self):self.assertTrue(self.archive('alias'))
