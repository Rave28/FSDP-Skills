import unittest
from fractions import Fraction as F
from itertools import product
from centered_sensor_design import certify, compare

class CenteredDesignTests(unittest.TestCase):
    def check_certificate(self, radii, a, delta, c, h, eta, expected=None):
        result=certify(radii,a,delta,c,h,eta)
        R=result['radius']; d=result['witness']; lam,mu=result['multipliers']
        dot=lambda v,w: sum(F(x)*y for x,y in zip(v,w))
        self.assertTrue(all(abs(x)<=F(r) for x,r in zip(d,radii)))
        self.assertLessEqual(abs(dot(a,d)),F(delta))
        self.assertLessEqual(abs(dot(h,d)),F(eta))
        self.assertEqual(dot(c,d),R)
        self.assertEqual(F(delta)*abs(lam)+F(eta)*abs(mu)+sum(F(r)*abs(F(t)-lam*F(u)-mu*F(v)) for r,t,u,v in zip(radii,c,a,h)),R)
        self.assertEqual(result['common_record_errors'],(-dot(h,d),dot(h,d)))
        if expected is not None: self.assertEqual(R,F(expected))
        return result
    def test_exact_conservation(self):
        self.check_certificate([1]*3,[1]*3,0,[1,0,0],[0,1,1],'1/4','1/4')
    def test_perfect_component_uninformative(self):
        self.check_certificate([1]*3,[1]*3,0,[1,0,0],[0,1,0],0,1)
    def test_perfect_contrast_partial(self):
        self.check_certificate([1]*3,[1]*3,0,[1,0,0],[1,-1,0],0,'1/2')
    def test_prior_uncertain(self):
        self.check_certificate([1]*3,[1]*3,'1/8',[1,0,0],[0,1,1],'1/4','3/8')
    def test_prior_already_identifies(self):
        self.check_certificate([1,1],[1,1],0,[1,1],[0,1],0,0)
    def test_no_prior_or_sensor(self):
        self.check_certificate([2,3],[0,0],0,[-1,2],[0,0],0,8)
    def test_zero_radii(self):
        self.check_certificate([0,0],[1,2],0,[3,4],[0,0],0,0)
        self.check_certificate([0,3],[1,2],2,[3,4],[1,0],0,4)
    def test_dependent_constraints(self):
        self.check_certificate([2,3],[1,-2],1,[1,-2],[2,-4],'1/2','1/4')
    def test_negative_rational_coefficients(self):
        self.check_certificate(['1/2',2],['-2','1/3'],'1/4',['-1/7','3/2'],['1/3','-4'],'1/3')
    def test_compare_ties_and_baseline(self):
        result=compare([1]*3,[1]*3,0,[1,0,0],{'exact component':([0,1,0],0),'noisy complement':([0,1,1],'1/4'),'negative complement':([0,-1,-1],'1/4')})
        self.assertEqual(result['baseline']['radius'],1)
        self.assertEqual(result['best'],('negative complement','noisy complement'))
        self.assertEqual(result['candidates']['noisy complement']['radius'],F(1,4))
    def test_measurement_optional(self):
        r=compare([1,1],[1,1],0,[1,1],{'h':([1,0],0)})
        self.assertEqual(r['baseline']['radius'],0);self.assertFalse(r['strict_improvement'])
    def test_error_monotone(self):
        vals=[certify([1]*3,[1]*3,'1/8',[1,0,0],[0,1,1],F(i,8))['radius'] for i in range(10)]
        self.assertEqual(vals,sorted(vals));self.assertEqual(vals[-1],1)
    def test_validation(self):
        for args in [([],[],0,[],[],0),([1],[0],0,[1,2],[1],0),([-1],[0],0,[1],[1],0),([1],[0],-1,[1],[1],0),([1],[0],0,[1],[1],-1),([1.0],[0],0,[1],[1],0),([True],[0],0,[1],[1],0),([1]*9,[0]*9,0,[1]*9,[1]*9,0)]:
            with self.subTest(args=args),self.assertRaises(ValueError): certify(*args)
        with self.assertRaises(ValueError): compare([1],[0],0,[1],{})
    def test_design_switch(self):
        # Independent analytic formula on conservation/complement family.
        for delta,eta in product((F(0),F(1,8),F(1,2),F(1)),(F(0),F(1,8),F(1,4),F(1,2),F(1))):
            r=compare([1]*3,[1]*3,delta,[1,0,0],{'component':([0,1,0],0),'contrast':([1,-1,0],0),'complement':([0,1,1],eta)})
            expected={'component':F(1),'contrast':min(F(1),(1+delta)/2),'complement':min(F(1),delta+eta)}
            self.assertEqual({k:v['radius'] for k,v in r['candidates'].items()},expected)
            self.assertEqual(r['best'],tuple(sorted(k for k,v in expected.items() if v==min(expected.values()))))
    def test_3d_grid_oracle(self):
        grid=list(product([F(i,2) for i in range(-2,3)],repeat=3))
        for h,delta,eta in product(product((-1,0,1),repeat=3),(0,1),(0,1)):
            c=(1,-1,1);a=(1,1,1)
            expected=max(sum(t*x for t,x in zip(c,d)) for d in grid if abs(sum(d))<=delta and abs(sum(t*x for t,x in zip(h,d)))<=eta)
            self.check_certificate([1]*3,a,delta,c,h,eta,expected)
    def test_exhaustive_grid_oracle(self):
        # Independent 2D half-integer grid: with signed unit normals and integer
        # slab widths, every vertex lies on this grid (determinant 1 or 2).
        grid=list(product([F(i,2) for i in range(-2,3)],repeat=2))
        vectors=list(product((-1,0,1),repeat=2)); count=0
        for a,h,c,delta,eta in product(vectors,vectors,vectors,(0,1),(0,1)):
            expected=max(sum(t*x for t,x in zip(c,d)) for d in grid if abs(sum(t*x for t,x in zip(a,d)))<=delta and abs(sum(t*x for t,x in zip(h,d)))<=eta)
            with self.subTest(a=a,h=h,c=c,delta=delta,eta=eta): self.check_certificate([1,1],a,delta,c,h,eta,expected)
            count+=1
        self.assertEqual(count,2916)

if __name__=='__main__': unittest.main()
