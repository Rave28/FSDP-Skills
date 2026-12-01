import sys, unittest, json
from fractions import Fraction as F
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import interaction_order as io

def chain(k):
    n=k+1
    return {'A':[[int(i==j) for j in range(n)] for i in range(n)],'columns':[[int(j==i)-int(j==i+1) for j in range(n)] for i in range(k)],'p':[1]+[0]*k,'c':[0]*k+[1]}
class Tests(unittest.TestCase):
    def test_two_links(self):
        r=io.analyze(chain(2)); self.assertEqual(r['order'],2); self.assertEqual(r['witness_delta'],'1/8'); self.assertEqual(r['leading_path_coefficient'],'1')
    def test_single(self):
        self.assertEqual(io.analyze(chain(1))['order'],1)
    def test_long(self):
        self.assertEqual(io.analyze(chain(6))['order'],6)
    def test_zero_u(self):
        d=chain(3);d['p']=[1]*4;self.assertIsNone(io.analyze(d)['order'])
    def test_zero_v(self):
        d=chain(3);d['c']=[1]*4;self.assertIsNone(io.analyze(d)['order'])
    def test_zero_column(self):
        d=chain(2);d['columns'].append([0,0,0]); self.assertEqual(io.analyze(d)['order'],2)
    def test_empty(self):
        d=chain(1);d['columns']=[]; self.assertIsNone(io.analyze(d)['order'])
    def test_cut(self):
        r=io.analyze(chain(4));self.assertEqual(r['separator_size'],1)
    def test_protected(self):
        d=chain(2);d['protected']=[0,1]; self.assertIsNone(io.analyze(d)['separator_size'])
    def test_overlap(self):
        d=chain(1);d['protected']=[0];self.assertIsNone(io.analyze(d)['separator_size'])
    def test_tied_cancel(self):
        d={'A':[[1,0],[0,1]],'columns':[[1,1],[1,-1]],'p':[1,0],'c':[0,1]}; r=io.analyze(d);self.assertEqual(r['order'],1);self.assertIsNone(r['tied_order']);self.assertEqual(io.evaluate(d,[1,1]),F(0))
    def test_tied_unequal(self):
        d={'A':[[1,0],[0,1]],'columns':[[1,1],[1,-1]],'p':[1,0],'c':[0,1],'tied_weights':[1,2]};self.assertEqual(io.analyze(d)['tied_order'],1)
    def test_disconnected(self):
        d=chain(3);d['columns'].pop(1);self.assertIsNone(io.analyze(d)['order'])
    def test_wrong_symmetry(self):
        d=chain(1);d['A'][0][1]=1;self.assertRaises(ValueError,io.analyze,d)
    def test_not_spd(self):
        d=chain(1);d['A']=[[1,2],[2,1]];self.assertRaises(ValueError,io.analyze,d)
    def test_float(self):
        d=chain(1);d['p'][0]=1.0;self.assertRaises(ValueError,io.analyze,d)
    def test_bad_weight(self):
        d=chain(1);d['tied_weights']=[0];self.assertRaises(ValueError,io.analyze,d)
    def test_negative_strength(self):
        self.assertRaises(ValueError,io.evaluate,chain(2),[1,-1])
    def test_duplicate_key(self):
        self.assertRaises(ValueError,io.loads,'{"A":[],"A":[]}')
    def test_unknown_key(self):
        d=chain(2);d['other']=1;self.assertRaises(ValueError,io.analyze,d)
    def test_bad_protected(self):
        d=chain(1);d['protected']=[1];self.assertRaises(ValueError,io.analyze,d)
    def test_positive_arbitrary_witness(self):
        self.assertEqual(io.evaluate(chain(2),['1/2',2]),F(1,9))
if __name__=='__main__':unittest.main()
