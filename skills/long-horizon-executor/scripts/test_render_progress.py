import copy, unittest
from render_progress import render

def fixture():
    return {'schema_version':1,'project':'Lab','goal':'Check results','authority':'synthetic fixture','last_checked_at':'2026-11-25','next_exact_action':'Run B check','tasks':[
        {'id':'A','title':'Source','status':'VERIFIED_DONE','depends_on':[],'acceptance':'Known check','evidence':[{'kind':'LOCAL_CHECKED','ref':'test.log','result':'pass'}]},
        {'id':'B','title':'Analysis','status':'PENDING','depends_on':['A'],'acceptance':'check B','evidence':[]},
        {'id':'C','title':'Field work','status':'BLOCKED','depends_on':[],'notes':'no data','evidence':[]},
        {'id':'D','title':'Old branch','status':'CANCELLED','depends_on':[],'evidence':[]},
        {'id':'E','title':'Exploration','status':'PROVISIONAL','depends_on':[],'evidence':[],'notes':'source report only'}]}

class RenderTests(unittest.TestCase):
    def test_en_and_ar_labels(self):
        s=render(fixture(),'en','B');self.assertIn('✓ A',s);self.assertIn('→ B',s);self.assertIn('no data',s);self.assertIn('2026-11-25',s);self.assertIn('recorded',s.lower());self.assertIn('1/4',s)
        s=render(fixture(),'ar','B');self.assertIn('الخطوة التالية',s);self.assertIn('مشروط',s)
    def test_no_unsupported_green(self):
        f=fixture();f['tasks'][0]['evidence']=[]
        with self.assertRaises(ValueError):render(f)
    def test_next_not_ready(self):
        for n in ('C','D','E','missing','A'):
            with self.subTest(n=n):
                with self.assertRaises(ValueError):render(fixture(),'en',n)
    def test_no_automatic_inference(self):
        s=render(fixture());self.assertNotIn('→ B',s);self.assertIn('Run B check',s)
    def test_missing_time_disclosed(self):
        f=fixture();del f['last_checked_at'];self.assertIn('time unknown',render(f).lower())
    def test_invalid_dep_status_rejected(self):
        f=fixture();f['tasks'][1]['status']='IN_PROGRESS';f['tasks'][1]['depends_on']=['C']
        with self.assertRaises(ValueError):render(f)
    def test_titles_plain_and_no_injected_rows(self):
        f=fixture();f['tasks'][0]['title']='Source\n✓ fake <tag> **a**';s=render(f)
        self.assertNotIn('\n✓ fake',s);self.assertNotIn('<tag>',s);self.assertNotIn('**a**',s)
    def test_canceled_denominator_and_no_percent(self):
        s=render(fixture());self.assertIn('1/4',s);self.assertNotIn('%',s)
    def test_nonmutation(self):
        f=fixture();old=copy.deepcopy(f);render(f);self.assertEqual(f,old)
    def test_bad_shapes_fail_closed(self):
        f=fixture();f['tasks'][0]['status']=[]
        with self.assertRaises(ValueError):render(f)
if __name__=='__main__':unittest.main()
