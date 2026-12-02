"""Exact target, boundary and hierarchy checks; direct original laminate oracle."""
import copy
import random
import sys
import unittest
from fractions import Fraction as F
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import sympy as sp
import homogenize as old
import hierarchy as h


def pair(p='25/24', q='25/24', **kw):
    d = dict(mode='pair', phase_values=['1/4', '7/2'], fraction='6/13',
             primary=p, secondary=q, coupling_max='7/25')
    d.update(kw)
    return d


def threshold(p, q, **kw):
    return pair(p, q, mode='thresholds', **kw)


class HierarchyTests(unittest.TestCase):
    def valid(self, d):
        result = h.run(d)
        self.assertEqual(result['status'], 'EXACT_HIERARCHY_WITNESS')
        self.assertTrue(h.verify(d, result))
        return result

    def rejected(self, d, reason):
        result = h.run(d)
        self.assertEqual(result['status'], 'INFEASIBLE_TARGETS')
        self.assertIn(reason, result['violations'])
        self.assertTrue(h.verify(d, result))
        return result

    def test_recovered_boundary_witness(self):
        r = self.valid(pair())
        self.assertEqual(r['bounds'], {'harmonic':'1/2','arithmetic':'2','product':'1'})
        self.assertEqual(r['primary_tensor']['offdiag_squared'], '49/576')
        self.assertEqual(r['coupling_squared'], '49/625')
        self.assertEqual(r['blocked_response'], ['24/25','24/25'])
        self.assertEqual(r['hierarchy']['eigenvalue_gap_squared'], '49/144')
        # t = 23/36 + (1/3)*sqrt(49/144) = 5/6.
        t = r['hierarchy']['outer_fraction']
        self.assertEqual(sp.Rational(t['constant']) + sp.Rational(t['sqrt_coefficient'])*sp.sqrt(sp.Rational(t['radicand'])), sp.Rational(5,6))

    def test_joint_trace_obstruction(self):
        self.rejected(pair(2, 2, coupling_max=1), 'TRACE_BOUND')

    def test_product_obstruction(self):
        self.rejected(pair('1/2','1/2'), 'RECIPROCAL_PRODUCT')

    def test_coupling_obstruction(self):
        self.rejected(pair(coupling_max='1/4'), 'COUPLING_CAP')

    def test_threshold_minimum_coupling(self):
        r = self.valid(threshold('1','1/2',coupling_max=0))
        self.assertEqual(r['gradient_response'], ['1','1'])
        self.assertEqual(r['minimum_coupling_squared'], '0')
        r = self.valid(threshold('25/24','25/24'))
        self.assertEqual(r['minimum_coupling_squared'], '49/625')

    def test_all_transverse_boundary_contrasts(self):
        for a,b in [('gradient','blocked'),('blocked','gradient'),('blocked','blocked')]:
            self.rejected(threshold('25/24','25/24',primary_boundary=a,secondary_boundary=b), 'BLOCKED_JOINT_PRODUCT')
            r=self.valid(threshold('4/5','6/5',primary_boundary=a,secondary_boundary=b,coupling_max=0))
            self.assertEqual(r['minimum_coupling_squared'],'0')
            self.assertGreaterEqual(F(r['guaranteed_response'][0]),F(4,5))
            self.assertGreaterEqual(F(r['guaranteed_response'][1]),F(6,5))

    def test_robust_reciprocal_error(self):
        r=self.valid(threshold(1,'4/5',reciprocal_error='1/5',coupling_max=0))
        self.assertEqual(r['guaranteed_response'],['1','4/5'])
        self.rejected(threshold(1,1,reciprocal_error='1/5',coupling_max='2/5'), 'COUPLING_CAP')
        r=self.valid(threshold('4/5','4/5',reciprocal_error='1/5',secondary_boundary='blocked',coupling_max=0))
        self.assertGreaterEqual(F(r['guaranteed_response'][1]), F(4,5))

    def test_isotropic_and_pure_phase(self):
        r=self.valid(pair(1,1,coupling_max=0));self.assertEqual(r['hierarchy']['axis'],'FIXED_X')
        r=self.valid(pair(3,'1/3',phase_values=[3,3],fraction='1/2',coupling_max=0));self.assertEqual(r['hierarchy']['kind'],'UNIFORM')
        r=self.valid(pair(2,'1/2',phase_values=[2,9],fraction=1,coupling_max=0));self.assertEqual(r['hierarchy']['kind'],'UNIFORM')

    def test_individual_bounds_and_phase_permutation(self):
        self.rejected(pair(3,'1/2',coupling_max=1),'PRIMARY_ABOVE_ARITHMETIC')
        a=self.valid(pair()); b=self.valid(pair(phase_values=['7/2','1/4'],fraction='7/13'))
        for key in ('bounds','primary_tensor','reciprocal_tensor','coupling_squared','gradient_response'):
            self.assertEqual(a[key],b[key])

    def test_bad_inputs(self):
        for d in [pair(0,1), pair(1,1,phase_values=[0,2]),pair(1,1,fraction='6/5'),pair(1,1,coupling_max='-1/2'),pair(1,1,extra=1),pair(1.0,1),pair(1,1,reciprocal_error=0),threshold(1,1,primary_boundary='unknown'),threshold(1,1,reciprocal_error=1),pair(True,1)]:
            with self.assertRaises(ValueError):h.run(d)

    def test_certificate_tamper(self):
        d=pair();r=self.valid(d)
        for key in ('bounds','coupling_squared','blocked_response','hierarchy','reciprocal_tensor','guaranteed_response'):
            bad=copy.deepcopy(r);bad[key]='forged';self.assertFalse(h.verify(d,bad))
        bad=copy.deepcopy(r);bad['gradient_response'][0]='2';self.assertFalse(h.verify(d,bad))
        d=pair(2,2,coupling_max=1);r=self.rejected(d,'TRACE_BOUND');r['violations']=['COUPLING_CAP'];self.assertFalse(h.verify(d,r))
        self.assertFalse(h.verify(pair(1,1), self.valid(pair())))

    def test_direct_two_level_laminates(self):
        # Direct original laminate operator, independently construct both
        # physical scalar fields on the SAME geometry with rational rotations.
        rng=random.Random(904); normals=[[1,0],[0,1],['3/5','4/5'],['5/13','12/13']]
        for i in range(64):
            k1,k2=map(F,[rng.randint(1,12),rng.randint(1,12)])
            f=F(rng.randint(1,9),10);t=F(rng.randint(1,9),10);n=normals[i%len(normals)]
            perp=[str(-F(n[1])),str(F(n[0]))]
            def lam(layers,normal):
                return old.run({'mode':'laminate','layers':layers,'normal':normal})['effective_tensor']
            def hierarchy(v1,v2):
                phase=[{'fraction':str(f),'tensor':[[str(v1),0],[0,str(v1)]]},{'fraction':str(1-f),'tensor':[[str(v2),0],[0,str(v2)]]}]
                a,b=lam(phase,perp),lam(phase,n)
                return lam([{'fraction':str(t),'tensor':a},{'fraction':str(1-t),'tensor':b}],n)
            a=hierarchy(k1,k2);b=hierarchy(1/k1,1/k2)
            p,q=F(a[0][0]),F(b[1][1]);c2=F(a[0][1])**2
            d=pair(str(p),str(q),phase_values=[str(k1),str(k2)],fraction=str(f),coupling_max=1)
            r=self.valid(d)
            self.assertEqual(F(r['primary_tensor']['offdiag_squared']),c2)
            self.assertEqual(F(r['primary_tensor']['diagonal'][1]),F(a[1][1]))
            self.assertEqual(F(r['reciprocal_tensor']['diagonal'][0]),F(b[0][0]))
            self.assertEqual(F(r['reciprocal_tensor']['offdiag_squared']),F(b[0][1])**2)
            self.assertEqual(F(r['reciprocal_tensor']['diagonal'][1]),q)
            # Preserve common geometry, derive worst-case reciprocal law by
            # an independent original-solver replay, and use four boundary
            # choices. The returned minimum coupling cannot exceed this
            # directly constructed feasible architecture's coupling.
            error=F(i%4,10); bw=hierarchy((1-error)/k1,(1-error)/k2)
            bnom=sp.Matrix([[sp.Rational(v) for v in row] for row in b]); bwmat=sp.Matrix([[sp.Rational(v) for v in row] for row in bw])
            self.assertEqual(bwmat,(1-sp.Rational(error))*bnom)
            A=sp.Matrix([[sp.Rational(v) for v in row] for row in a])
            primary={'gradient':F(A[0,0]),'blocked':F(A.det()/A[1,1])}
            secondary={'gradient':F(bwmat[1,1]),'blocked':F(bwmat.det()/bwmat[0,0])}
            for pb in primary:
                for sb in secondary:
                    td=threshold(str(primary[pb]),str(secondary[sb]),phase_values=[str(k1),str(k2)],fraction=str(f),coupling_max=1,primary_boundary=pb,secondary_boundary=sb,reciprocal_error=str(error))
                    tr=self.valid(td)
                    self.assertLessEqual(F(tr['minimum_coupling_squared']),c2/(F(A[0,0])*F(A[1,1])))

    def test_alternative_minimum_coupling_witness(self):
        # A threshold need not have a unique attaining design. Direct
        # verification must accept a different valid zero-coupling witness.
        d=threshold('1/2','1/2',coupling_max=0)
        a=self.valid(d);b=h.witness(h.model(d),F(1),F(1))
        self.assertNotEqual(a['gradient_response'],b['gradient_response'])
        self.assertTrue(h.verify(d,b))

    def test_irrational_construction(self):
        # Rational target, algebraic eigenframe. Check the projector and the
        # actual harmonic/arithmetic mixture with exact symbolic identities.
        r=self.valid(pair('6/5','1',coupling_max=1));d=sp.Rational(r['bounds']['product']);p,y=map(sp.Rational,r['primary_tensor']['diagonal']);c=sp.sqrt(sp.Rational(r['primary_tensor']['offdiag_squared']));K=sp.Matrix([[p,c],[c,y]])
        delta=sp.sqrt(sp.Rational(r['hierarchy']['eigenvalue_gap_squared']));lm=(p+y-delta)/2;lp=(p+y+delta)/2;P=(K-lm*sp.eye(2))/delta
        self.assertEqual(sp.simplify(P*P-P),sp.zeros(2));self.assertEqual(sp.simplify(lp*P+lm*(sp.eye(2)-P)-K),sp.zeros(2))
        V,H=sp.Rational(r['bounds']['arithmetic']),sp.Rational(r['bounds']['harmonic']);t=r['hierarchy']['outer_fraction'];t=sp.Rational(t['constant'])+sp.Rational(t['sqrt_coefficient'])*sp.sqrt(sp.Rational(t['radicand']))
        self.assertEqual(sp.simplify(t*H+(1-t)*V-lm),0)
        self.assertEqual(sp.simplify(1/(t/V+(1-t)/H)-lp),0)

    def test_verify_cli_mode(self):
        d=threshold(1,1);r=self.valid(d)
        self.assertEqual(h.run({'mode':'verify','request':d,'certificate':r})['status'],'VERIFIED_CERTIFICATE')
        r['minimum_coupling_squared']='1';self.assertEqual(h.run({'mode':'verify','request':d,'certificate':r})['status'],'INVALID_CERTIFICATE')


if __name__=='__main__': unittest.main()
