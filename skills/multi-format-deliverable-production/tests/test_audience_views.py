import copy,hashlib,sys,tempfile,unittest,zipfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from audience_views import build,audit
class Tests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name)/'src';self.root.mkdir();self.out=Path(self.tmp.name)/'packet.zip'
        for f,t in [('lesson.txt','lesson'),('item.txt','question'),('key.txt','answer'),('later.txt','later question')]: (self.root/f).write_text(t)
        self.spec={'revision':'v1','units':{'L':{'audiences':['learner','instructor'],'min_phase':0},'Q':{'audiences':['learner','instructor'],'min_phase':1},'K':{'audiences':['instructor'],'min_phase':0},'D':{'audiences':['learner','instructor'],'min_phase':2}},'files':{},'views':{'student':{'audience':'learner','phase':1,'files':['lesson.txt','item.txt'],'required_units':['L','Q']},'teacher':{'audience':'instructor','phase':2,'files':['lesson.txt','item.txt','key.txt','later.txt'],'required_units':['L','Q','K','D']}}}
        for f,u in [('lesson.txt','L'),('item.txt','Q'),('key.txt','K'),('later.txt','D')]: self.spec['files'][f]={'units':[u],'sha256':hashlib.sha256((self.root/f).read_bytes()).hexdigest(),'reviewed':True}
    def test_build(self):
        build(self.spec,'student',self.root,self.out);self.assertEqual(audit(self.spec,'student',self.out)['status'],'MATCH_DECLARED_VIEW')
    def test_teacher(self):
        build(self.spec,'teacher',self.root,self.out);self.assertEqual(set(zipfile.ZipFile(self.out).namelist()),set(self.spec['views']['teacher']['files']))
    def test_key_forbidden(self):
        self.spec['views']['student']['files'].append('key.txt');self.assertRaises(ValueError,build,self.spec,'student',self.root,self.out);self.assertFalse(self.out.exists())
    def test_future_task_forbidden(self):
        self.spec['views']['student']['files'].append('later.txt');self.assertRaises(ValueError,build,self.spec,'student',self.root,self.out)
    def test_embedded_key_unit(self):
        self.spec['files']['item.txt']['units'].append('K');self.assertRaises(ValueError,build,self.spec,'student',self.root,self.out)
    def test_required_missing(self):
        self.spec['views']['student']['files'].remove('item.txt');self.assertRaises(ValueError,build,self.spec,'student',self.root,self.out)
    def test_unreviewed(self):
        self.spec['files']['lesson.txt']['reviewed']=False;self.assertRaises(ValueError,build,self.spec,'student',self.root,self.out)
    def test_changed_bytes(self):
        (self.root/'lesson.txt').write_text('different');self.assertRaises(ValueError,build,self.spec,'student',self.root,self.out)
    def test_extra_file(self):
        build(self.spec,'student',self.root,self.out)
        with zipfile.ZipFile(self.out,'a') as z:z.writestr('key.txt','answer')
        self.assertEqual(audit(self.spec,'student',self.out)['status'],'MISMATCH')
    def test_missing_file(self):
        with zipfile.ZipFile(self.out,'w') as z:z.write(self.root/'lesson.txt','lesson.txt')
        self.assertEqual(audit(self.spec,'student',self.out)['status'],'MISMATCH')
    def test_changed_zip(self):
        with zipfile.ZipFile(self.out,'w') as z:z.writestr('lesson.txt','wrong');z.write(self.root/'item.txt','item.txt')
        self.assertEqual(audit(self.spec,'student',self.out)['status'],'MISMATCH')
    def test_unsafe_path(self):
        self.spec['views']['student']['files'].append('../key.txt');self.assertRaises(ValueError,build,self.spec,'student',self.root,self.out)
    def test_symlink(self):
        p=self.root/'lesson.txt';p.unlink();p.symlink_to(self.root/'key.txt');self.assertRaises(ValueError,build,self.spec,'student',self.root,self.out)
    def test_duplicate_member(self):
        with zipfile.ZipFile(self.out,'w') as z:z.write(self.root/'lesson.txt','lesson.txt');z.write(self.root/'item.txt','item.txt');z.write(self.root/'item.txt','item.txt')
        self.assertEqual(audit(self.spec,'student',self.out)['status'],'MISMATCH')
    def test_existing_output_preserved(self):
        self.out.write_bytes(b'old');self.assertRaises((ValueError,FileExistsError),build,self.spec,'student',self.root,self.out);self.assertEqual(self.out.read_bytes(),b'old')
