import unittest, math
from fractions import Fraction as F
from spectral_exchange import log_interval, moment_nodes, bounds, certificate, propagate, window_correct, solve
class Exchange(unittest.TestCase):
    def test_log(self):
        for z in [F(1),F(1,2),F(1,100),F(7,9),F(1,2**100)]:
            lo,hi=log_interval(z)
            self.assertLessEqual(float(lo)-1e-14,-math.log(float(z)))
            self.assertGreaterEqual(float(hi)+1e-14,-math.log(float(z)))
            self.assertLess(hi-lo,F(1,10**24))
    def test_moments(self):
        a,m,q=F(1,16),F(2,5),F(7,40)
        lo,hi=moment_nodes(a,m,q)
        self.assertEqual(lo,[(F(3,8),F(24,25)),(F(1),F(1,25))])
        for d in (lo,hi):
            self.assertEqual(sum(w for x,w in d),1)
            self.assertEqual(sum(x*w for x,w in d),m)
            self.assertEqual(sum(x*x*w for x,w in d),q)
    def test_bad(self):
        for a,m,q in [(0,F(1,2),F(1,3)),(F(1,16),F(1,2),F(1,8)),(F(1,16),F(1,2),F(3,4)),(1,1,1)]:
            with self.assertRaises(ValueError): moment_nodes(a,m,q)
    def test_single_atom(self):
        for z in [F(1,16),F(1,3),F(1)]:
            lo,hi=moment_nodes(F(1,16),z,z*z)
            for d in (lo,hi):
                self.assertEqual(sum(w*x for x,w in d),z)
                self.assertEqual(sum(w*x*x for x,w in d),z*z)
    def test_bounds(self):
        lo,hi=bounds(F(1,16),F(1),F(2,5),F(7,40),F(1),'point')
        self.assertLess(float(lo),1.4*math.log(2))
        self.assertGreater(float(hi),1.4*math.log(2))
    def test_certificate(self):
        for kind in ('point','window'):
            lo,hi=certificate(F(1,16),F(2,5),F(7,40),F(1),kind)
            for i in range(1,257):
                z=F(1,16)+F(i,256)*F(15,16)
                g=-math.log(float(z))
                if kind=='window': g=g*g/(1-float(z)) if z!=1 else 0
                p=lambda c: float(sum(c[j]*z**j for j in range(3)))
                self.assertLessEqual(p(lo)-1e-12,g)
                self.assertGreaterEqual(p(hi)+1e-12,g)
    def test_propagate(self):
        p=(F(1),F(-2),F(1)); y=(F(1),F(2),F(3)); e=(F(1,10),)*3
        self.assertEqual(propagate(p,y,e,F(5)),(F(-2,5),F(2,5)))
    def test_window(self):
        self.assertEqual(window_correct([1,2,3],[2,4,6,8],F(1,2),1),[2,3,4])
        p=(F(1),F(1),F(1))
        self.assertEqual(propagate(p,[2,3,4],[0,0,0],0,F(1,2),[1]*4),(F(8),F(10)))
    def test_mass_reference(self):
        y=['0.6492127684000336','0.27050532016668066','0.1217273940750063']
        obj=dict(z_min='1/16',T='1',kind='window',moments=y,errors=['0.002']*3)
        a=solve(obj); b=solve(dict(obj,initial_mass='1'))
        self.assertGreater(b['lower_approx'],a['lower_approx'])
        self.assertLess(b['upper_approx'],a['upper_approx'])
        self.assertLess(b['lower_approx'],1.4*math.log(2))
        self.assertGreater(b['upper_approx'],1.4*math.log(2))
    def test_mass_certificate(self):
        k=F(11,6)
        lo,hi=certificate(F(1,16),F(2,5),F(7,40),F(1),'window',k)
        for i in range(1,257):
            z=F(1,16)+F(i,256)*F(15,16); x=float(z); L=-math.log(x)
            H=L/(1-x) if z!=1 else 1
            g=(L-float(k))*H
            p=lambda c: float(sum(c[j]*z**j for j in range(3)))
            self.assertLessEqual(p(lo)-1e-12,g)
            self.assertGreaterEqual(p(hi)+1e-12,g)
    def test_bad_bounds(self):
        with self.assertRaises(ValueError): bounds(F(1,16),0,0,0,1,'point')
        with self.assertRaises(ValueError): bounds(F(1,16),1,F(2,5),F(7,40),0,'point')
if __name__=='__main__':unittest.main()
