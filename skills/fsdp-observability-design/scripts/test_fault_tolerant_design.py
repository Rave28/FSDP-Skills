import unittest
from fractions import Fraction as F
from itertools import combinations
from random import Random
from fault_tolerant_design import certify, compare


def direct_radius(t,u,e,s):
    """Independent exact elimination of offset and slope, no triple contrasts."""
    t,u,e=map(lambda a:list(map(F,a)),(t,u,e))
    worst=F(0)
    for J in combinations(range(len(t)),max(0,len(t)-2*s)):
        pairs=[((u[j]-u[i])/(t[j]-t[i]),(e[i]+e[j])/abs(t[j]-t[i])) for i,j in combinations(J,2)]
        bounds=[(r+q)/abs(v-w) for (v,r),(w,q) in combinations(pairs,2) if v!=w]
        if not bounds:return None
        worst=max(worst,min(bounds))
    return worst

class FaultDesignTests(unittest.TestCase):
    def check(self,t,u,e,s):
        r=certify(t,u,e,s)
        self.assertEqual(r['radius'],direct_radius(t,u,e,s))
        self.assertEqual(len(r['surviving_certificates']),__import__('math').comb(len(t),max(0,len(t)-2*s)))
        worlds=r['worlds'];y=r['common_record']; e=list(map(F,e));t=list(map(F,t));u=list(map(F,u))
        for theta,a,b in worlds:
            self.assertLessEqual(sum(abs(v-theta*x-a-b*z)>h for v,x,z,h in zip(y,u,t,e)),s)
        if r['radius'] is None:self.assertNotEqual(worlds[0][0],worlds[1][0])
        else:self.assertEqual(abs(worlds[0][0]-worlds[1][0]),2*r['radius'])
        for c in r['surviving_certificates']:
            if c['triple'] is None:self.assertIsNone(c['radius']);continue
            I=c['triple'];w=c['weights'];self.assertTrue(set(I)<=set(c['rows']))
            self.assertEqual(sum(w),0);self.assertEqual(sum(wi*t[i] for i,wi in zip(I,w)),0)
            self.assertEqual(sum(wi*u[i] for i,wi in zip(I,w)),1)
            self.assertEqual(sum(abs(wi)*e[i] for i,wi in zip(I,w)),c['radius'])
        return r
    def test_source_example(self):self.assertEqual(self.check([-2,-1,0,1,2],[0,-1,1,-1,0],[1]*5,1)['radius'],3)
    def test_quadratic_is_not_optimal(self):self.assertEqual(self.check([-2,-1,0,1,2],[1,'1/4',0,'1/4',1],[1]*5,1)['radius'],8)
    def test_noiseless(self):self.assertEqual(self.check(range(5),[0,-1,1,-1,0],[0]*5,1)['radius'],0)
    def test_corruption_breaks_identification(self):self.assertIsNone(self.check(range(4),[0,1,0,1],[0]*4,1)['radius'])
    def test_affine_alias(self):self.assertIsNone(self.check(range(6),range(6),[1]*6,0)['radius'])
    def test_mixed_zero_and_heterogeneous(self):self.check([5,0,3,2,7,1],[2,0,4,-1,0,2],[0,'1/2',2,0,1,3],1)
    def test_no_survivors(self):self.assertIsNone(self.check([0,1],[0,1],[0,0],2)['radius'])
    def test_menu_ties(self):
        r=compare(range(5),[1]*5,1,{'a':[0,-1,1,-1,0],'b':[0,1,-1,1,0],'c':[0,0,0,0,0]})
        self.assertEqual(r['best'],['a','b']);self.assertEqual(r['radius'],3)
    def test_all_unbounded(self):self.assertEqual(compare([0,1],[1,1],0,{'a':[0,1]})['status'],'NO_FINITE_GUARANTEE')
    def test_validation(self):
        for args in [([0,0],[0,1],[1,1],0),([0,1],[0,1],[1,-1],0),([0,1],[0,1],[1,1],True),([0,1],[0,1],[1,1],3),([0,1],[0.5,1],[1,1],0),([],[],[],0),(range(13),range(13),[1]*13,0)]:
            with self.assertRaises(ValueError):certify(*args)
    def test_random_exact_oracle(self):
        rng=Random(651)
        for _ in range(150):
            n=rng.randrange(1,9);t=rng.sample(range(-10,11),n);u=[F(rng.randrange(-5,6),rng.randrange(1,4)) for _ in t];e=[F(rng.randrange(0,5),rng.randrange(1,4)) for _ in t]
            self.check(t,u,e,rng.randrange(n+1))
