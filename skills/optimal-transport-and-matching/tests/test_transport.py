import unittest,sys,random,itertools
from pathlib import Path
from fractions import Fraction as F
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from transport import solve,verify,model
class Test(unittest.TestCase):
    def test_assignment(self):self.assertEqual(solve({'supply':[1,1],'demand':[1,1],'cost':[[1,0],[0,3]]})['objective'],0)
    def test_forbidden(self):self.assertEqual(solve({'supply':[2,1],'demand':[1,2],'cost':[[None,3],[0,None]]})['objective'],6)
    def test_infeasible(self):
        r=solve({'supply':[2,1],'demand':[1,2],'cost':[[1,None],[1,1]]});self.assertEqual(r['status'],'INFEASIBLE');self.assertEqual(r['mass_deficit'],1)
    def test_fractional(self):self.assertEqual(solve({'supply':['1/2','1/2'],'demand':['1/3','2/3'],'cost':[[0,2],[2,0]]})['objective'],F(1,3))
    def test_range(self):self.assertEqual(solve({'mode':'range','supply':['3/5','2/5'],'demand':['2/5','3/5'],'cost':[[0,1],[1,0]]})['range'],[F(1,5),1])
    def test_negative(self):self.assertEqual(solve({'supply':[1,1],'demand':[1,1],'cost':[[-2,0],[0,-3]]})['objective'],-5)
    def test_zero_marginal(self):self.assertEqual(solve({'supply':[0,1],'demand':[1,0],'cost':[[None,None],[3,None]]})['objective'],3)
    def test_verify(self):
        d={'supply':[1,1],'demand':[1,1],'cost':[[1,0],[0,3]]};r=solve(d);from exact import encode
        self.assertEqual(solve(dict(d,mode='verify',certificate=encode(r)))['status'],'CERTIFICATE_VALID');r=encode(r);r['row_potential'][0]='5'
        with self.assertRaises(ValueError):solve(dict(d,mode='verify',certificate=r))
    def test_90_permutations(self):
        rng=random.Random(18)
        for _ in range(90):
            n=rng.randrange(2,5);c=[[None if rng.randrange(4)==0 else rng.randrange(-5,8) for j in range(n)] for i in range(n)];r=solve({'supply':[1]*n,'demand':[1]*n,'cost':c})
            vals=[sum(c[i][j] for i,j in enumerate(p)) for p in itertools.permutations(range(n)) if all(c[i][j] is not None for i,j in enumerate(p))]
            if vals:self.assertEqual(r['objective'],min(vals))
            else:self.assertEqual(r['status'],'INFEASIBLE')
    def test_80_integer_2x2(self):
        rng=random.Random(19)
        for _ in range(80):
            t=rng.randrange(1,9);a=rng.randrange(t+1);b=rng.randrange(t+1);c=[[rng.randrange(-5,6) for _ in range(2)] for _ in range(2)]
            r=solve({'mode':'range','supply':[a,t-a],'demand':[b,t-b],'cost':c});vals=[]
            for x in range(max(0,a+b-t),min(a,b)+1):vals.append(x*c[0][0]+(a-x)*c[0][1]+(b-x)*c[1][0]+(t-a-b+x)*c[1][1])
            self.assertEqual(r['range'],[min(vals),max(vals)])
    def test_mass_mismatch(self):
        with self.assertRaises(ValueError):solve({'supply':[2],'demand':[1],'cost':[[0]]})
if __name__=='__main__':unittest.main()
