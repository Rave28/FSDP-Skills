import itertools,sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from stability import *
class Test(unittest.TestCase):
    def test_switching(self):
        d={'mode':'periodic','matrices':[[['1/2',1],[0,'1/2']],[['1/2',0],[1,'1/2']]],'word':[0,1]};r=solve(d);self.assertEqual(r['individual'],['STRICTLY_STABLE']*2);self.assertEqual(r['status'],'SPECTRAL_RADIUS_GT_ONE');self.assertEqual(r['trace'],s.Rational(3,2))
    def test_order(self):
        As=[s.Matrix([[1,2],[0,1]]),s.Matrix([[1,0],[3,1]])];self.assertEqual(product(As,[0,1]),As[1]*As[0]);self.assertNotEqual(product(As,[0,1]),product(As,[1,0]))
    def test_boundary(self):self.assertEqual(schur2(s.Matrix([[1,1],[0,1]])),'UNIT_CIRCLE_BOUNDARY')
    def test_schur(self):
        for a,b in itertools.product([s.Rational(-3,2),-1,0,s.Rational(1,2),1,2],repeat=2):
            r=max(abs(a),abs(b));self.assertEqual(schur2(s.diag(a,b)),'STRICTLY_STABLE' if r<1 else 'UNIT_CIRCLE_BOUNDARY' if r==1 else 'SPECTRAL_RADIUS_GT_ONE')
    def test_complex_pair(self):self.assertEqual(schur2(s.Matrix([[0,-2],[2,0]])),'SPECTRAL_RADIUS_GT_ONE')
    def test_common(self):
        r=solve({'mode':'common','matrices':[[['1/2',0],[0,'1/3']],[['1/3',0],[0,'1/2']]]});self.assertEqual(r['status'],'CERTIFIED_ARBITRARY_SWITCHING');self.assertTrue(all(psd(x) for x in r['inequality_residuals']))
    def test_construct(self):
        A=s.Matrix([[s.Rational(1,2),2],[0,s.Rational(1,2)]]);P=lyap(A);self.assertTrue(pd(P));self.assertEqual(P-A.T*P*A,s.eye(2))
    def test_no_certificate(self):self.assertEqual(solve({'mode':'common','matrices':[[[2]] ]})['status'],'NO_CERTIFICATE_FOUND')
    def test_word_search(self):
        r=solve({'mode':'periodic','matrices':[[['1/2',1],[0,'1/2']],[['1/2',0],[1,'1/2']]],'max_length':2,'target':'SPECTRAL_RADIUS_GT_ONE'});self.assertEqual(r['word'],[0,1])
    def test_reach(self):
        d={'mode':'reach','matrices':[[[1,1],[0,1]],[[1,0],[1,1]]],'word':[0,1],'initial_box':[[0,1],[0,1]],'disturbance_boxes':[[[0,1],[-1,0]],[[0,0],[0,1]]],'direction':[1,-1]};r=solve(d);A,B=map(mat,d['matrices']);vals=[]
        for x,y,u,v,w in itertools.product([0,1],repeat=5):
            z=B*(A*s.Matrix([x,y])+s.Matrix([u,v-1]))+s.Matrix([0,w]);vals.append(z[0]-z[1])
        self.assertEqual((r['min'],r['max']),(min(vals),max(vals)))
    def test_invalid(self):
        with self.assertRaises(ValueError):solve({'mode':'common','matrices':[[[1]]],'P':[[-1]]})
    def test_invalid_float(self):
        with self.assertRaises(ValueError):q(0.1)
    def test_reject_exponent(self):
        with self.assertRaises(ValueError):q('1e999999999')
    def test_duplicate_key(self):
        with self.assertRaises(ValueError):json.loads('{"mode":"x","mode":"y"}',object_pairs_hook=unique)
if __name__=='__main__':unittest.main()
