import unittest
from fractions import Fraction as F
from dynamic_contrast import conv, add, derivative, integral, sup_bound, cert_moments, construct, certify

class Tests(unittest.TestCase):
    def test_convolution(self):
        self.assertEqual(conv([F(0),F(1)],[F(0),F(1)],F(2)),[0,0,0,F(1,3)])
    def test_constant_step(self):
        self.assertEqual(conv([F(1)],[F(1)],F(3)),[0,3])
    def test_derivative(self):
        self.assertEqual(derivative([F(0),F(1),F(2)]),[1,4])
    def test_integral(self):
        self.assertEqual(integral([F(0),F(1)],F(1,2),F(1)),F(3,8))
    def test_sup_bound(self):
        self.assertEqual(sup_bound([F(1),F(-2)]),1)
    def test_noiseless_weak(self):
        # X=t^6, physical T=2; y=2X+3X'/T+4X''/T^2.
        x=[F(0)]*6+[F(1)]; y=add(add([2*z for z in x],[F(3,2)*z for z in derivative(x)]),derivative(derivative(x)))
        windows=[(F(0),F(1,3)),(F(1,3),F(2,3)),(F(2,3),F(1))]
        A,b,E,e=cert_moments(x,y,F(0),F(0),F(2),windows)
        out=certify(A,b,E,e,[F(1)]*3)
        self.assertEqual(out['estimate'],[2,3,4]);self.assertEqual(out['radii'],[0,0,0])
    def test_uncertainty_enclosure(self):
        A=[[F(1),F(0),F(0)],[F(0),F(1),F(0)],[F(0),F(0),F(1)]]
        E=[[F(1,100)]*3 for _ in range(3)];b=[F(2),F(-3),F(1)];e=[F(1,10)]*3
        out=certify(A,b,E,e,[F(1)]*3)
        self.assertTrue(all(r>=F(1,10) for r in out['radii']))
    def test_weak_refusal(self):
        A=[[F(int(i==j)) for j in range(3)] for i in range(3)]
        self.assertEqual(certify(A,[F(0)]*3,[[F(1)]*3 for _ in range(3)],[F(0)]*3,[F(1)]*3)['status'],'UNRESOLVED_PERTURBATION')
    def test_singular_refusal(self):
        self.assertEqual(certify([[F(1)]*3 for _ in range(3)],[F(0)]*3,[[F(0)]*3 for _ in range(3)],[F(0)]*3,[F(1)]*3)['status'],'UNRESOLVED_RANK')
    def test_zero_cofactor(self):
        a=([F(0),F(1)],F(0));d={k:a for k in ['w1','w2','v01','v02','v1q','h01q','h02q','h11q','h12q']};d['force']=([F(1)],F(0))
        x,y,ex,ey=construct(d,F(1));self.assertTrue(all(v==0 for v in x+y));self.assertEqual((ex,ey),(0,0))
    def test_large_exact_output_encloses(self):
        import json
        from dynamic_contrast import compact_result,encode
        v=F(1,3)+F(1,10**4500);r=F(1,7)
        result={'status':'CONDITIONAL_OUTER','estimate':[v],'radii':[r],'intervals':[[v-r,v+r]],'rho':v}
        c=compact_result(result);json.dumps(c,default=encode)
        self.assertLessEqual(c['intervals'][0][0],v-r);self.assertGreaterEqual(c['intervals'][0][1],v+r)
        self.assertGreaterEqual(c['rho'],v);self.assertEqual(c['intervals'][0],[c['estimate'][0]-c['radii'][0],c['estimate'][0]+c['radii'][0]])
    def test_invalid_windows(self):
        with self.assertRaises(ValueError):cert_moments([F(1)],[F(1)],F(0),F(0),F(1),[(F(1),F(0))]*3)
if __name__=='__main__':unittest.main()
