import unittest
from fractions import Fraction as F
from itertools import product
from random import Random
from shared_quadratic import quadratic_range, balanced_reference_gap


def qvalue(x,y,a,b,c):
    return y*y+a*x+b*y+c


def boundary_oracle(vertices,a,b,c):
    # Separate monotone-chain hull calculation. Test only actual hull edges.
    points=sorted(set((x/z,y/z) for x,y,z in vertices))
    def cross(o,p,q):
        return (p[0]-o[0])*(q[1]-o[1])-(p[1]-o[1])*(q[0]-o[0])
    def chain(seq):
        out=[]
        for p in seq:
            while len(out)>1 and cross(out[-2],out[-1],p)<=0:out.pop()
            out.append(p)
        return out
    hull=chain(points)[:-1]+chain(reversed(points))[:-1] if len(points)>1 else points
    vals=[qvalue(x,y,a,b,c) for x,y in hull]
    # Use the stationary y on each nonhorizontal edge (not segment parameter).
    for (x,y),(X,Y) in zip(hull,hull[1:]+hull[:1]):
        if y==Y:continue
        slope=(X-x)/(Y-y)
        yy=-(a*slope+b)/2
        if min(y,Y)<yy<max(y,Y):
            vals.append(qvalue(x+slope*(yy-y),yy,a,b,c))
    return min(vals),max(vals)


class SharedQuadraticTests(unittest.TestCase):
    def verify_witness(self,vs,out,a=-4,b=0,c=0):
        for which,idx in [('minimum',0),('maximum',1)]:
            w=out[which+'_witness'];weights=w['weights'];ids=w['indices']
            self.assertEqual(sum(weights),1)
            self.assertTrue(all(x>=0 for x in weights))
            actual=tuple(sum(vs[i][j]*w for i,w in zip(ids,weights)) for j in range(3))
            self.assertEqual(actual,w['triple'])
            self.assertEqual(qvalue(actual[0]/actual[2],actual[1]/actual[2],a,b,c),out['range'][idx])
    def test_fresh_application(self):
        vs=[(F(1,2),F(-3),F(1)),(F(5),F(-10),F(2)),(F(9,2),F(-27,2),F(3))]
        out=quadratic_range(vs)
        self.assertEqual(out['range'],(7,15));self.assertEqual(out['separate_axis_range'],(-1,23))
        self.verify_witness(vs,out)
    def test_singleton(self):
        vs=[(F(3),F(4),F(2))]
        out=quadratic_range(vs);self.assertEqual(out['range'],(-2,-2));self.verify_witness(vs,out)
    def test_source_interior_minimum(self):
        out=balanced_reference_gap([(1,1),(0,'9/2'),(9,9)],1)
        self.assertEqual(out['range'],(F(-9,4),28));self.assertEqual(out['nonnegative_range'],(0,28))
        self.assertEqual(balanced_reference_gap([(1,1),(1,1),(9,9)],1)['range'],(0,0))
    def test_source_decisive_witness(self):
        out=balanced_reference_gap([('31/250','63/500'),('187/500','47/125'),('749/1000','751/1000')],1)
        self.assertEqual(out['nonnegative_range'],(F(4657,16641),F(26657,14641)))
    def test_interior_and_negative_denominator(self):
        vs=[(F(0),F(1),F(1)),(F(4),F(6),F(2))]
        out=quadratic_range(vs);self.assertEqual(out['range'],(0,1));self.verify_witness(vs,out)
        neg=[tuple(-x for x in v) for v in vs]
        out2=quadratic_range(neg);self.assertEqual(out2['range'],out['range']);self.verify_witness(neg,out2)
    def test_linear_horizontal_and_zero_alpha(self):
        vs=[(F(0),F(1),F(1)),(F(2),F(1),F(1))]
        self.assertEqual(quadratic_range(vs)['range'],(-7,1))
        out=quadratic_range([(0,-1,1),(1,2,1)],alpha=0,beta=-2,gamma=1)
        self.assertEqual(out['range'],(0,4))
    def test_touch_and_cross(self):
        for vs in [[(0,1,0),(1,1,2)],[(0,1,-1),(1,1,2)],[(0,0,0)]]:
            out=quadratic_range(vs);self.assertEqual(out['status'],'UNRESOLVED_DENOMINATOR');self.assertNotIn('range',out)
    def test_incompatible_models(self):
        self.assertEqual(balanced_reference_gap([(1,1)]*3,1)['status'],'INCOMPATIBLE_POSITIVE_CURVATURE')
        self.assertEqual(balanced_reference_gap([(0,1)]*3,1)['status'],'UNRESOLVED_DENOMINATOR')
        self.assertEqual(balanced_reference_gap([(1,1),(2,2),(5,5)],1)['status'],'INCONSISTENT_NONNEGATIVE_TARGET')
    def test_bad_inputs(self):
        for vs in [[],[(1,2)],[(1,2,True)],[(1,2,0.2)],[(1,2,'0/0')],[(1,2,'1e999999999999')],[(1,2,1)]*129]:
            with self.assertRaises(ValueError):quadratic_range(vs)
        for r,k in [([(0,1)]*2,1), ([(1,0)]*3,1), ([(0,1)]*3,0), ([(0,1)]*3,True)]:
            with self.assertRaises(ValueError):balanced_reference_gap(r,k)
    def test_exact_reference_adapter(self):
        for b,c,k,Q in product((-2,-1,0,1,2),(-2,0,2),(1,2),(5,17)):
            r=[F((b-t*k)*(c-t*k),Q) for t in range(3)]
            self.assertEqual(balanced_reference_gap([(v,v) for v in r],k)['nonnegative_range'],((b-c)**2,)*2)
    def test_hull_oracle_and_witnesses(self):
        rng=Random(20261129)
        for _ in range(200):
            sign=rng.choice((-1,1))
            vs=[(F(rng.randint(-8,8)),F(rng.randint(-8,8)),F(sign*rng.randint(1,7))) for _ in range(rng.randint(1,10))]
            a,b,c=[F(rng.randint(-4,4),rng.randint(1,3)) for _ in range(3)]
            out=quadratic_range(vs,a,b,c);lo,hi=out['range'];L,U=out['separate_axis_range']
            self.assertEqual((lo,hi),boundary_oracle(vs,a,b,c));self.assertTrue(L<=lo<=hi<=U)
            self.verify_witness(vs,out,a,b,c)

if __name__=='__main__':unittest.main()
