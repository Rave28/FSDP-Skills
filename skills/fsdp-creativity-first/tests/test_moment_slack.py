"""Exact public worked example, not a model comparison or protected task."""
from fractions import Fraction as Q
from itertools import product
from pathlib import Path
import sys
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from moment_slack import bounds, endpoint_laws, slack, support_distance_sq


def moment(law, k):
    return sum(p*x**k for x,p in law)


class MomentSlackTests(unittest.TestCase):
    def test_example(self):
        self.assertEqual(bounds(Q(1,2), Q(1,3)), (Q(2,9), Q(5,18)))

    def test_constant(self):
        self.assertEqual(bounds(Q(2,3), Q(4,9)), (Q(8,27),)*2)

    def test_bernoulli(self):
        self.assertEqual(bounds(Q(2,3), Q(2,3)), (Q(2,3),)*2)

    def test_degenerate(self):
        for m in (Q(0), Q(1)):
            self.assertEqual(bounds(m, m), (m,m))
            self.assertEqual(endpoint_laws(m,m), (((m,Q(1)),),)*2)

    def test_invalid_moments(self):
        for m,s in [(Q(-1),Q(0)),(Q(2),Q(1)),(Q(1,2),Q(1,8)),(Q(1,2),Q(3,4))]:
            with self.assertRaises(ValueError): bounds(m,s)

    def test_endpoint_witnesses(self):
        for m in (Q(1,5),Q(1,2),Q(4,5)):
            for w in (Q(0),Q(1,4),Q(1,2),Q(1)):
                s=(1-w)*m*m+w*m
                for law,t in zip(endpoint_laws(m,s),bounds(m,s)):
                    self.assertTrue(all(0<=x<=1 and p>=0 for x,p in law))
                    self.assertEqual(tuple(moment(law,k) for k in range(4)),(1,m,s,t))

    def test_pointwise_sharp_constant(self):
        for a in (Q(1,5),Q(1,2),Q(1)):
            m=a/2;s=a*m;x=a/2
            self.assertEqual(slack(x,m,s)[0], a/2*support_distance_sq(x,m,s)[0])

    def test_all_small_empirical_laws(self):
        count=0
        for counts in product(range(7),repeat=5):
            if sum(counts)!=6:continue
            count+=1
            law=tuple((Q(i,4),Q(k,6)) for i,k in enumerate(counts) if k)
            m,s,t=[moment(law,k) for k in (1,2,3)]
            lo,hi=bounds(m,s)
            self.assertLessEqual(lo,t);self.assertLessEqual(t,hi)
            if m in (0,1):continue
            a=s/m;b=(m-s)/(1-m)
            gaps=[sum(p*slack(x,m,s)[i] for x,p in law) for i in range(2)]
            self.assertEqual(gaps,[t-lo,hi-t])
            for i,c in enumerate((a,1-b)):
                d=sum(p*support_distance_sq(x,m,s)[i] for x,p in law)
                self.assertLessEqual(c*d/2,gaps[i])
        self.assertEqual(count,210)

    def test_all_between_endpoints(self):
        m,s=Q(1,2),Q(1,3);lo,hi=bounds(m,s);a,b=endpoint_laws(m,s)
        for i in range(11):
            w=Q(i,10);law=tuple((x,(1-w)*p) for x,p in a)+tuple((x,w*p) for x,p in b)
            self.assertEqual([moment(law,k) for k in (1,2,3)],[m,s,(1-w)*lo+w*hi])

    def test_no_float_or_out_of_domain(self):
        with self.assertRaises(TypeError):bounds(.5,Q(1,3))
        with self.assertRaises(ValueError):slack(Q(2),Q(1,2),Q(1,3))
        with self.assertRaises(ValueError):support_distance_sq(Q(0),Q(0),Q(0))
