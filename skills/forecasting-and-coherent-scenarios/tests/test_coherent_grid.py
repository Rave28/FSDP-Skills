import json,sys,unittest
from fractions import Fraction as F
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from coherent_grid import solve,parse,law,dot,columns
class TestPreservedGrid(unittest.TestCase):
    def check_sharp(self,name,lo,hi):
        d=json.loads((ROOT/'examples'/f'{name}.json').read_text());A,b,c,_,_=parse(d);r=solve(d);self.assertEqual(r['status'],'EXACT_SHARP');self.assertEqual((r['outer_lower'],r['outer_upper']),(F(lo),F(hi)))
        for k,objective in [('upper',c),('lower_negative',[-x for x in c])]:
            z=r[k];p=z['witness'];y=z['dual'];self.assertEqual(law(A,p),b);self.assertGreaterEqual(min(p),0);self.assertEqual(dot(objective,p),dot(b,y)+z['residual_correction']);self.assertTrue(all(dot(col,y)+z['residual_correction']>=v for col,v in zip(columns(A),objective)))
    def test_ambiguous(self):self.check_sharp('ambiguous',0,'2/9')
    def test_contrast(self):self.check_sharp('contrast',0,0)
    def test_exact_infeasible(self):
        d=json.loads((ROOT/'examples/inconsistent.json').read_text());A,b,_,_,_=parse(d);r=solve(d);self.assertEqual(r['status'],'EXACT_INFEASIBLE');y=r['upper']['farkas'];self.assertTrue(all(dot(c,y)>=0 for c in columns(A)));self.assertLess(dot(b,y),0)
if __name__=='__main__':unittest.main()
