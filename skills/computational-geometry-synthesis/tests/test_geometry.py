import unittest,sys,random
from pathlib import Path
from fractions import Fraction as F
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from geometry import solve, hull, orient, point

def box(x,y,w,h):return [[x,y],[x+w,y],[x+w,y+h],[x,y+h]]
class Test(unittest.TestCase):
    def test_overlap(self):self.assertEqual(solve({'mode':'intersection','a':box(0,0,2,2),'b':box(1,1,2,2)})['area'],1)
    def test_containment(self):self.assertEqual(solve({'mode':'intersection','a':box(0,0,4,4),'b':box(1,1,1,2)})['area'],2)
    def test_edge_contact(self):self.assertEqual(solve({'mode':'intersection','a':box(0,0,2,2),'b':box(2,0,1,1)})['contact_dimension'],1)
    def test_point_contact(self):self.assertEqual(solve({'mode':'intersection','a':box(0,0,2,2),'b':box(2,2,1,1)})['contact_dimension'],0)
    def test_separation(self):
        r=solve({'mode':'intersection','a':box(0,0,2,2),'b':box(3,1,1,1)});self.assertEqual(r['contact_dimension'],-1);self.assertLess(r['separation']['left_max'],r['separation']['right_min'])
    def test_tunneling(self):
        r=solve({'mode':'translation','body':box(0,0,1,1),'obstacle':box(3,0,1,1),'start':[0,0],'end':[6,0]});self.assertEqual(r['collision_interval'],[F(1,3),F(2,3)]);self.assertEqual(r['endpoints_clear'],[True,True])
    def test_stationary(self):
        r=solve({'mode':'translation','body':box(0,0,1,1),'obstacle':box(3,0,1,1),'start':[3,0],'end':[3,0]});self.assertEqual(r['collision_interval'],[0,1])
    def test_no_crossing(self):self.assertIsNone(solve({'mode':'translation','body':box(0,0,1,1),'obstacle':box(3,0,1,1),'start':[0,3],'end':[6,3]})['collision_interval'])
    def test_triangle(self):
        r=solve({'mode':'intersection','a':[[0,0],[2,0],[0,2]],'b':[[0,0],[2,0],[2,2]]});self.assertEqual(r['area'],1)
    def test_rectangles_120(self):
        rng=random.Random(191)
        for _ in range(120):
            x,y,u,v=[rng.randrange(-4,5) for _ in range(4)];w,h,s,t=[rng.randrange(1,5) for _ in range(4)]
            r=solve({'mode':'intersection','a':box(x,y,w,h),'b':box(u,v,s,t)})
            a=min(x+w,u+s)-max(x,u);b=min(y+h,v+t)-max(y,v)
            self.assertEqual(r['area'],max(0,a)*max(0,b));self.assertEqual(r['contact_dimension'],-1 if min(a,b)<0 else int(a>0)+int(b>0))
    def test_translation_80(self):
        rng=random.Random(192)
        for _ in range(80):
            x,y=[rng.randrange(-5,6) for _ in range(2)];w,h=[rng.randrange(1,5) for _ in range(2)];s,e=[rng.randrange(-8,9) for _ in range(2)];by=rng.randrange(-6,7)
            r=solve({'mode':'translation','body':box(0,0,2,1),'obstacle':box(x,y,w,h),'start':[s,by],'end':[e,by]})['collision_interval']
            # independent direct 1D time clip with rectangle overlap
            for k in range(21):
                t=F(k,20);p=s+(e-s)*t;expected=p<=x+w and p+2>=x and by<=y+h and by+1>=y
                self.assertEqual(r is not None and r[0]<=t<=r[1],expected)
    def test_degenerate(self):
        with self.assertRaises(ValueError):solve({'mode':'intersection','a':[[0,0],[1,1],[2,2]],'b':box(0,0,1,1)})
if __name__=='__main__':unittest.main()
