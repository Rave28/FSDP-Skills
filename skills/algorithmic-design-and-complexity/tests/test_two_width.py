import sys,unittest,itertools,random
from pathlib import Path
from fractions import Fraction as F
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from two_width import floor_sum,choose,compare_pair

def frontier(R,w,v):
    out=[0]
    for r in R:
        nxt=[int((r-k*w)//v) for k in range(int(r//w)+1)]
        u=[-1]*(len(out)+len(nxt)-1)
        for i,x in enumerate(out):
            for j,y in enumerate(nxt):u[i+j]=max(u[i+j],x+y)
        out=u
    return tuple(out)

def check(R,w,v):
    a=choose(R,w,v)
    if a['index'] is None:return max(R,default=0)<w
    i=a['index'];n=list(R);n[i]-=w
    return R[i]>=w and frontier(n,w,v)==frontier(R,w,v)[1:] and len(a['comparisons'])==sum(r>=w for r in R)-1

class TestTwoWidth(unittest.TestCase):
    def test_floor_sum_matches_direct(self):
        for n,m,a,b in itertools.product(range(8),range(1,9),range(8),range(8)):
            self.assertEqual(floor_sum(n,m,a,b),sum((a*i+b)//m for i in range(n)))
    def test_small_bins_exhaustive(self):
        for w,v in itertools.product(range(1,7),repeat=2):
            for x,y in itertools.combinations_with_replacement(range(24),2):self.assertTrue(check([x,y],w,v),(x,y,w,v))
    def test_multi_bins(self):
        r=random.Random(341)
        for _ in range(350):
            w,v=r.sample(range(1,12),2);R=[r.randrange(30) for _ in range(r.randrange(2,7))];self.assertTrue(check(R,w,v),(R,w,v))
    def test_rational(self):
        self.assertTrue(check([F('7/3'),F('9/4'),F('6/5')],F('2/3'),F('3/5')))
    def test_large_exact(self):
        R=[10**80+7,10**80+8,10**81+3];a=choose(R,7,11);self.assertIn(a['index'],range(3));self.assertEqual(len(a['comparisons']),2)
    def test_absent_and_single(self):
        self.assertIsNone(choose([1,2],3,5)['index']);self.assertEqual(choose([2,7],3,5)['index'],1)
    def test_invalid(self):
        for R,w,v in [([-1,2],1,2),([1],0,2),([1.1],1,2),([1],1,0),([True],1,2)]:
            with self.assertRaises((ValueError,TypeError)):choose(R,w,v)
    def test_shorter_strict_prefix(self):
        # With w=3,v=5, x=4,y=10; loss_x(1)=0, loss_y(1)=1.
        self.assertEqual(compare_pair(4,10,3,5)['winner'],0)
        self.assertTrue(check([4,10],3,5))
    def test_tie_prefers_longer(self):
        self.assertEqual(compare_pair(5,10,3,5)['winner'],1)
        self.assertTrue(check([5,10],3,5))
