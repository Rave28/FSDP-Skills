import sys, unittest, json, tempfile, copy
from pathlib import Path
from PIL import Image
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from visual_assets18 import *
ASSETS=Path(__file__).resolve().parents[1]/'assets'/'educational-visuals-r18'
class VisualAssets(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.records=json.loads((ASSETS/'ASSETS.json').read_text())['assets'];cls.by={r['id']:r for r in cls.records}
    def test_all_vector_exports_color_and_mono(self):
        self.assertEqual(len(self.by),13)
        for r in self.records:
            for mono in (False,True):
                im=render_asset(ASSETS,r,'learner',800,mono)
                self.assertEqual(im.size,(800,round(800*r['canvas'][1]/r['canvas'][0])))
                self.assertEqual(im.mode,'RGB' if mono else 'RGBA')
                self.assertGreater(len(im.getcolors(1_000_000)),1)
    def test_role(self):
        r=copy.deepcopy(self.by['books']);r['allowed_roles']=['teacher']
        with self.assertRaisesRegex(ValueError,'role'): render_asset(ASSETS,r,'learner',800)
    def test_source_and_license_required(self):
        for k in ['source','license','semantic_scope']:
            r=copy.deepcopy(self.by['books']);r[k]=''
            with self.assertRaises(ValueError): render_asset(ASSETS,r,'learner',800)
    def test_documentary_not_confused_with_illustration(self):
        r=copy.deepcopy(self.by['books']);r['class']='documentary'
        with self.assertRaisesRegex(ValueError,'documentary'):render_asset(ASSETS,r,'learner',800)
    def test_exact_route(self):
        r=copy.deepcopy(self.by['books']);r['class']='exact'
        with self.assertRaisesRegex(ValueError,'exact'):render_asset(ASSETS,r,'learner',800)
    def test_digests(self):
        r=copy.deepcopy(self.by['villus_cutaway']);r['sha256']='0'*64
        with self.assertRaisesRegex(ValueError,'digest'):render_asset(ASSETS,r,'learner',800)
        r=copy.deepcopy(self.by['villus_cutaway']);r['label_sha256']='0'*64
        with self.assertRaisesRegex(ValueError,'digest'):render_asset(ASSETS,r,'learner',800)
    def test_paths(self):
        for x in ['../SKILL.md','/etc/passwd']:
            with self.assertRaisesRegex(ValueError,'local path'):local_file(ASSETS,x,'0'*64)
    def test_svg_screen(self):
        for body in ['<script/>','<foreignObject/>','<path onload="x" d="M0 0"/>','<path fill="url(https://example.org/a.svg)" d="M0 0"/>','<image href="x"/>']:
            b=('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">'+body+'</svg>').encode()
            with self.assertRaises(ValueError):inspect_svg(b)
    def test_contain(self):
        self.assertEqual(fit_size(400,200,150,100),(150,75)); self.assertEqual(fit_size(200,400,150,100),(50,100))
        with self.assertRaises(ValueError):fit_size(0,100,100,100)
    def test_panel_actual(self):
        im,recs=compose_panel(ASSETS,[{'record':self.by['books'],'box':[0,0,320,240]},{'record':self.by['villus_cutaway'],'box':[340,0,850,240]}],'learner',(1200,260))
        self.assertEqual(im.size,(1200,260));self.assertEqual(len(recs),2)
        for z in recs:
            x,y,w,h=z['actual'];a,b,c,d=z['box'];self.assertTrue(a<=x and b<=y and x+w<=a+c and y+h<=b+d)
    def test_panel_conflicts(self):
        for b in ([10,10,90,90],[110,0,20,20],[-1,0,10,10]):
            with self.assertRaises(ValueError):compose_panel(ASSETS,[{'record':self.by['books'],'box':[0,0,100,100]},{'record':self.by['beaker'],'box':b}],'learner',(120,120))
    def test_raster_input(self):
        # This is an authored image test, not an authentic photograph.
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/'copy.jpg';Image.new('RGB',(400,200),(230,220,210)).save(p)
            r=copy.deepcopy(self.by['books']);r.update(file=p.name,sha256=sha(p),canvas=[400,200],source='synthetic JPEG test',source_locator='synthetic fixture')
            r.pop('label_file');r.pop('label_sha256')
            self.assertEqual(render_asset(td,r,'teacher',300).size,(300,150))
            with self.assertRaisesRegex(ValueError,'upsampling'):render_asset(td,r,'teacher',401)
    def test_label_bounds_and_fit(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td);r=copy.deepcopy(self.by['villus_cutaway']);(root/r['file']).write_bytes((ASSETS/r['file']).read_bytes());p=root/r['label_file']
            for labels in [[{'box':[995,0,15,30],'text':'أ','font_size':18}],[{'box':[0,0,10,20],'text':'عبارة طويلة جدا','font_size':25}],[{'box':[0,0,200,50],'text':'أ','font_size':20},{'box':[10,10,200,50],'text':'ب','font_size':20}]]:
                p.write_text(json.dumps(labels,ensure_ascii=False));r['label_sha256']=sha(p)
                with self.assertRaises(ValueError):render_asset(root,r,'teacher',1000)
if __name__=='__main__':unittest.main()
