import sys, unittest
from fractions import Fraction as F
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from goal_certificate import Model, Certificate, prepare, verify, query, solve_target, difference, exact_solve

class Tests(unittest.TestCase):
    def setUp(self):
        self.m=Model([1,1],[(0,1,1)])
        self.c=(1,0)
    def test_exact(self):
        self.assertEqual(exact_solve(self.m,self.c),(F(2,3),F(1,3)))
    def test_contains(self):
        cert=prepare(self.m,self.c,[7,3],10,4)
        a,b=query(verify(self.m,self.c,cert),{0:1})
        self.assertLessEqual(a,F(2,3)); self.assertGreaterEqual(b,F(2,3))
    def test_zero(self):
        m=Model([2],[]); cert=prepare(m,(2,),[10],10,2)
        self.assertEqual(query(verify(m,(2,),cert),{0:3}),(F(3),F(3)))
    def test_tighter(self):
        m=Model([1]*10,[(i,i+1,1) for i in range(9)])
        a=prepare(m,(0,)*10,[0]*9+[100],100,0)
        b=prepare(m,(0,)*10,[0]*9+[100],100,8)
        self.assertTrue(all(x<=y for x,y in zip(b.h,a.h)))
        self.assertLess(b.h[0],a.h[0])
    def test_stale_matrix(self):
        cert=prepare(self.m,self.c,[7,3],10,0)
        with self.assertRaises(ValueError):verify(Model([2,1],[(0,1,1)]),self.c,cert)
    def test_stale_goal(self):
        cert=prepare(self.m,self.c,[7,3],10,0)
        with self.assertRaises(ValueError):verify(self.m,(0,1),cert)
    def test_bad_barrier(self):
        cert=prepare(self.m,self.c,[7,3],10,0)
        with self.assertRaises(ValueError):verify(self.m,self.c,Certificate(cert.fingerprint,10,(7,3),(0,0)))
    def test_difference(self):
        self.assertEqual(difference({0:10**20,1:1},{0:10**20,1:2}),{1:1})
    def test_fallback(self):
        cert=prepare(self.m,self.c,[0,0],1,0)
        result=solve_target(self.m,self.c,cert,{0:1},F(1,1000),exact_limit=2)
        self.assertEqual(result['method'],'EXACT_FALLBACK');self.assertEqual(result['interval'],(F(2,3),F(2,3)))
    def test_hold(self):
        cert=prepare(self.m,self.c,[0,0],1,0)
        self.assertEqual(solve_target(self.m,self.c,cert,{0:1},F(1,1000),exact_limit=1)['method'],'UNRESOLVED')
    def test_accept(self):
        cert=prepare(self.m,self.c,[666667,333333],10**6,3)
        self.assertEqual(solve_target(self.m,self.c,cert,{0:1},F(1,1000))['method'],'CERTIFIED_ADJOINT')
    def test_invalid_model(self):
        for d,e in [([0],[]),([True],[]),([1,1],[(0,0,1)]),([1,1],[(0,1,-1)]),([1,1],[(0,1,1),(1,0,1)])]:
            with self.subTest(d=d,e=e), self.assertRaises(ValueError):Model(d,e)
    def test_invalid_query(self):
        v=verify(self.m,self.c,prepare(self.m,self.c,[7,3],10,1))
        for b in [{2:1},{0:1.5},{True:2}]:
            with self.subTest(b=b),self.assertRaises(ValueError):query(v,b)
    def test_invalid_candidate(self):
        for z,s,k in [([1],2,0),([1,2],0,0),([1,2],2,-1),([True,1],2,0)]:
            with self.subTest(z=z,s=s,k=k),self.assertRaises(ValueError):prepare(self.m,self.c,z,s,k)
    def test_exact_large_integer(self):
        m=Model([10**30],[]); c=(10**60,); cert=prepare(m,c,[10**40],10**10,0)
        self.assertEqual(query(verify(m,c,cert),{0:10**30}),(F(10**60),F(10**60)))
    def test_weak_anchoring_loose_absolute_residual(self):
        m=Model([1,1],[(0,1,1000000)]);c=(1,-1);cert=prepare(m,c,[0,0],1,8)
        self.assertEqual(query(verify(m,c,cert),{0:1}),(F(-1),F(1)))
        result=solve_target(m,c,cert,{0:1},F(1,100000),exact_limit=2)
        self.assertEqual(result['interval'],(F(1,2000001),F(1,2000001)))
        self.assertEqual(result['method'],'EXACT_FALLBACK')
    def test_signed_query(self):
        v=verify(self.m,self.c,prepare(self.m,self.c,[7,3],10,2))
        a,b=query(v,{0:1,1:-1});self.assertLessEqual(a,F(1,3));self.assertGreaterEqual(b,F(1,3))
if __name__=='__main__':unittest.main()
