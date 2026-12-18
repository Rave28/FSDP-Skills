"""New owner-side archive and PDF anchor checks; no general anatomy recognition."""
import copy,hashlib,tempfile,unittest,zipfile
from pathlib import Path
import fitz
import tdap_r281 as t
H=lambda b:hashlib.sha256(b).hexdigest()
class BoundArchive(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.p=Path(self.tmp.name)/'release.zip'
        d=fitz.open();p=d.new_page();p.insert_text((50,50),'Question');b=d.tobytes();d.close()
        with zipfile.ZipFile(self.p,'w') as z:z.writestr('paper.pdf',b)
        self.spec={'paper.pdf':{'sha256':H(b),'role':'learner','surface':'learner_render','reviewed':True}};self.r={'archive_sha256':H(self.p.read_bytes()),'members_sha256':t.digest(self.spec),'role':'learner','review_ref':'synthetic independent review','scope':'all member content and container metadata'};self.pin=t.digest(self.r)
    def tearDown(self):self.tmp.cleanup()
    def check(self):return t.check_bound_archive(self.p,self.spec,'learner',self.r,self.pin)
    def test_valid(self):self.assertEqual(self.check(),[])
    def test_archive_change(self):
        with self.p.open('ab') as f:f.write(b'not reviewed')
        self.assertIn('ARCHIVE_BYTES',self.check())
    def test_member_review_changed(self):self.spec['paper.pdf']['surface']='reviewed_public_asset';self.assertIn('ARCHIVE_MEMBER_PIN',self.check())
    def test_forged_reseal(self):self.r['review_ref']='new';self.assertIn('ARCHIVE_REVIEW_PIN',self.check())
    def test_wrong_pdf_type(self):
        b=b'not a PDF';self.spec['paper.pdf']['sha256']=H(b)
        with zipfile.ZipFile(self.p,'w') as z:z.writestr('paper.pdf',b)
        self.r.update(archive_sha256=H(self.p.read_bytes()),members_sha256=t.digest(self.spec));self.pin=t.digest(self.r)
        self.assertTrue(self.check())

class PdfAnchors(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.p=Path(self.tmp.name)/'w.pdf';self.profile={'page':1,'panel':[10,10,290,170],'stroke_rgb':[0.1,0.1,0.1],'stroke_width':1,'tolerance_pt':0.1,'anchors':{'1':{'target_box':[40,35,60,55],'end_box':[220,30,231,50],'label_box':[233,25,255,55],'semantic_ref':'reviewed target A'},'2':{'target_box':[40,105,60,125],'end_box':[220,100,231,120],'label_box':[233,95,255,125],'semantic_ref':'reviewed target B'}}};self.pin=t.digest(self.profile)
    def tearDown(self):self.tmp.cleanup()
    def write(self,wrong=False,extra=False,wrong_label=False,opacity=1):
        d=fitz.open();p=d.new_page(width=300,height=180)
        for y in (45,115):p.draw_rect(fitz.Rect(40,y-10,60,y+10),color=(.6,.6,.6),fill=(.9,.9,.9),width=.5)
        for i,y in enumerate((45,115),1):
            yy=115 if wrong and i==1 else y
            p.draw_line((50,yy),(225,y-5),color=(.1,.1,.1),width=1,stroke_opacity=opacity)
            p.insert_text((238,y),str(2 if wrong_label and i==1 else i),fontsize=11)
        if extra:p.draw_line((80,80),(100,100),color=(.1,.1,.1),width=1)
        d.save(self.p);d.close()
    def check(self):return t.verify_pdf_callouts(self.p,self.profile,H(self.p.read_bytes()),self.pin)
    def test_actual_geometry(self):self.write();self.assertEqual(set(self.check()['labels']),{'1','2'})
    def test_wrong_endpoint(self):
        self.write(wrong=True)
        with self.assertRaises(ValueError):self.check()
    def test_extra(self):
        self.write(extra=True)
        with self.assertRaises(ValueError):self.check()
    def test_wrong_label(self):
        self.write(wrong_label=True)
        with self.assertRaises(ValueError):self.check()
    def test_hidden(self):
        self.write(opacity=.1)
        with self.assertRaises(ValueError):self.check()
    def test_changed_profile(self):
        self.write();self.profile['anchors']['1']['target_box']=[30,30,70,60]
        with self.assertRaises(ValueError):self.check()
    def test_changed_pdf(self):
        self.write()
        with self.assertRaises(ValueError):t.verify_pdf_callouts(self.p,self.profile,'0'*64,self.pin)
if __name__=='__main__':unittest.main(verbosity=2)
