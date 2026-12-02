import sys,unittest
from pathlib import Path
from fractions import Fraction as F
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from tilted_tail import analyze

def model():return {'groups':[{'n':50,'p':'1/4'},{'n':50,'p':'3/4'}],'k':75,'ell':90,'z':'6'}
class Tests(unittest.TestCase):
    def test_bounds(self):
        r=analyze(model());self.assertGreater(F(r['lower']),0);self.assertLess(F(r['upper']),1);self.assertLessEqual(F(r['lower']),F(r['upper']))
    def test_all_success(self):
        d=model();d.update(k=100,ell=100);r=analyze(d);self.assertEqual(F(r['upper']),F(3,16)**50);self.assertEqual(r['lower'],r['upper'])
    def test_no_threshold(self):
        d=model();d.update(k=0,ell=30);r=analyze(d);self.assertEqual(r['lower'],'1');self.assertEqual(r['upper'],'1')
    def test_vacuous(self):
        d=model();d.update(z=1,k=75,ell=75);self.assertEqual(analyze(d)['lower'],'0')
    def test_deterministic(self):
        d={'groups':[{'n':2,'p':1},{'n':3,'p':0}],'k':3,'ell':5,'z':2};self.assertEqual(analyze(d)['upper'],'0');d['k']=2;self.assertEqual(analyze(d)['lower'],'1')
    def test_bad(self):
        for change in ['z','k','ell','p','n','float','extra']:
            d=model()
            if change=='z':d['z']='1/2'
            if change=='k':d['k']=-1
            if change=='ell':d['ell']=74
            if change=='p':d['groups'][0]['p']='5/4'
            if change=='n':d['groups'][0]['n']=1001
            if change=='float':d['z']=2.0
            if change=='extra':d['extra']=1
            with self.subTest(change=change),self.assertRaises(ValueError):analyze(d)
