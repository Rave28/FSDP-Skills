import copy
import itertools
import json
import math
from fractions import Fraction as F
from pathlib import Path
import subprocess
import sys
import unittest
import numpy as np
from scipy.linalg import expm

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from protocol_reversal import solve, TOL


def fixed(s1,s2,t=0.2,u=0.14):
    return solve({'mode':'fixed','spectra':[s1,s2],'durations':[t,u]})


def L(r):
    x,y,z=r
    return np.array([[x+y,-x,-y],[-x,x+z,-z],[-y,-z,y+z]])


def eval_case(x,y):
    return {'mode':'evaluate','laplacians':[L(x).tolist(),L(y).tolist()],'durations':[0.3,0.4]}


class ProtocolTests(unittest.TestCase):
    def check_witness(self,r):
        for s,w in zip(r['spectra'],r['witnesses']):
            a,b=s; x,y,z=w['edge_rates']
            self.assertGreaterEqual(min(x,y,z),0)
            self.assertAlmostEqual(2*(x+y+z),a+b,places=10)
            self.assertAlmostEqual(3*(x*y+x*z+y*z),a*b,places=9)
            self.assertEqual(w['connected'],a>0)
        P,Q=[expm(-t*L(w['edge_rates'])) for t,w in zip(r['durations'],r['witnesses'])]
        M=P@Q
        self.assertTrue(np.allclose(M,r['forward'],atol=1e-12,rtol=0))
        C=(M-M.T)/3
        self.assertTrue(np.allclose(C,r['endpoint_current'],atol=1e-12,rtol=0))
        self.assertAlmostEqual(abs(C[0,1]),r['sharp_bound_numerical'],places=12)
        self.assertTrue(np.allclose(Q@P,M.T,atol=1e-12,rtol=0))

    def test_fresh_restricted_pair(self):
        r=fixed([1,12],[2,15]); self.check_witness(r)
        self.assertFalse(r['ideal_angle_attainable'])
        self.assertLess(r['sharp_bound_numerical'],r['unrestricted_rotation_bound'])
        self.assertGreater(r['same_protocol_endpoint_kl']['value'],0)

    def test_fresh_unrestricted_pair(self):
        r=fixed([3,10],[5,16]); self.check_witness(r)
        self.assertTrue(r['ideal_angle_attainable'])
        self.assertEqual(r['angular_factor'],1)

    def test_threshold_both_sides(self):
        q=3+2*math.sqrt(2)
        for ratio in (q-1e-4,q+1e-4):
            r=fixed([1,ratio],[1,ratio]);self.check_witness(r)
            self.assertEqual(r['ideal_angle_attainable'],ratio<q)
        self.assertGreater(fixed([1,q+1e-4],[1,q+1e-4])['angular_factor'],.9999999)

    def test_mixed_disconnected(self):
        # One zero-width stage cannot compensate for a restricted second stage.
        r=fixed([0,5],[2,9]);self.check_witness(r)
        self.assertEqual(sum(x>0 for x in r['witnesses'][0]['edge_rates']),1)
        self.assertFalse(r['ideal_angle_attainable'])
        s=fixed([0,5],[2,5]);self.check_witness(s)
        self.assertTrue(s['ideal_angle_attainable'])

    def test_both_disconnected(self):
        r=fixed([0,5],[0,8]);self.check_witness(r)
        self.assertAlmostEqual(r['sharp_bound_numerical'],(-math.expm1(-1))*(-math.expm1(-1.12))/12)
        self.assertEqual(r['same_protocol_endpoint_kl']['status'],'INFINITE_EXACT_SUPPORT')

    def test_isotropic_zero(self):
        for s in ([0,0],[2,2]):
            r=fixed(s,[2,11]);self.check_witness(r)
            self.assertEqual(r['sharp_bound_numerical'],0)
            self.assertLess(abs(r['observed_abs_C12']),1e-15)

    def test_commuting_nonisotropic(self):
        r=solve(eval_case((2,0,0),(4,0,0)))
        self.assertLess(np.max(np.abs(r['endpoint_current'])),1e-15)
        self.assertEqual(r['same_protocol_endpoint_kl']['status'],'FINITE_NUMERICAL')

    def test_protocol_order_reversal(self):
        d=eval_case((1,2,3),(4,1,0)); r=solve(d)
        d['laplacians'].reverse();d['durations'].reverse();s=solve(d)
        self.assertTrue(np.allclose(r['forward'],np.array(s['forward']).T,atol=1e-14))
        self.assertTrue(np.allclose(r['endpoint_current'],-np.array(s['endpoint_current']),atol=1e-14))
        self.assertEqual(r['reversed_protocol_endpoint_kl']['value'],0)

    def test_exact_source_control(self):
        r=solve({'mode':'one_edge','exchange_probabilities':['1/4','1/4']})
        self.assertEqual(r['C13_exact'],'1/48');self.assertEqual(r['forward_exact'][2][0],'0')
        self.assertEqual(r['forward_exact'][0][2],'1/16')
        self.assertEqual(r['same_protocol_endpoint_kl']['status'],'INFINITE_EXACT_SUPPORT')

    def test_exact_fresh_control(self):
        r=solve({'mode':'one_edge','exchange_probabilities':['1/5','1/3']})
        self.assertEqual(r['C13_exact'],'1/45')
        self.assertEqual(r['forward_exact'][0][2],'1/15')
        self.assertEqual(r['reversed_protocol_exact'],[list(x) for x in zip(*r['forward_exact'])])
        self.assertEqual(r['model_microscopic_jump_entropy_production'],0)
        self.assertEqual(r['apparatus_work_or_dissipation'],'NOT_INFERRED')

    def test_support_not_probability_threshold(self):
        # A connected stage with a genuinely positive very weak edge.
        L1=[["1/10000000000000000","-1/10000000000000000",0],
            ["-1/10000000000000000","10000000000000001/10000000000000000",-1],[0,-1,1]]
        r=solve({'mode':'evaluate','laplacians':[L1,L((0,0,1)).tolist()],'durations':[.2,.4]})
        self.assertTrue(np.array(r['support']).all())
        self.assertNotEqual(r['same_protocol_endpoint_kl']['status'],'INFINITE_EXACT_SUPPORT')

    def test_free_cycle_positive(self):
        s=[[2,7],[1,11]];r=solve({'mode':'free_cycle','spectra':s})
        self.assertTrue(r['finite_attainment']);self.check_witness(r)
        for (a,b),t in zip(s,r['durations']):
            self.assertAlmostEqual(-a*math.exp(-a*t)+b*math.exp(-b*t),0,places=12)
        self.assertEqual(r['per_time_optimality'],'NOT_CLAIMED')
        for f,g in ((.8,1),(1,1.2),(.8,1.2)):
            self.assertLess(fixed(*s,r['durations'][0]*f,r['durations'][1]*g)['sharp_bound_numerical'],r['sharp_supremum'])

    def test_free_cycle_disconnected_limit(self):
        r=solve({'mode':'free_cycle','spectra':[[0,2],[0,7]]})
        self.assertFalse(r['finite_attainment']);self.assertEqual(r['duration_limits'],[None,None])
        self.assertAlmostEqual(r['sharp_supremum'],1/12)
        self.assertLess(fixed([0,2],[0,7],1,1)['sharp_bound_numerical'],r['sharp_supremum'])

    def test_free_cycle_isotropic(self):
        r=solve({'mode':'free_cycle','spectra':[[0,7],[1,1]]})
        self.assertEqual(r['sharp_supremum'],0);self.assertTrue(r['finite_attainment'])

    def test_fixed_total_equal(self):
        r=solve({'mode':'fixed_total','spectra':[[0,6],[0,6]],'total_duration':.9})
        self.assertEqual(r['durations'],[.45,.45]);self.check_witness(r)

    def test_fixed_total_unequal(self):
        s=[[2,7],[1,11]];r=solve({'mode':'fixed_total','spectra':s,'total_duration':.6})
        self.check_witness(r)
        t,u=r['durations'];self.assertAlmostEqual(t+u,.6)
        derivatives=[-a+(b-a)/math.expm1((b-a)*z) for (a,b),z in zip(s,[t,u])]
        self.assertAlmostEqual(*derivatives,places=10)
        self.assertLess(fixed(*s,.3,.3)['sharp_bound_numerical'],r['sharp_bound_numerical'])
        # Free-cycle and per-time are genuinely different objectives.
        f=solve({'mode':'free_cycle','spectra':s});t,u=f['durations']
        self.assertGreater(fixed(*s,t*.9,u*.9)['per_time_at_this_witness'],f['per_time_at_this_witness'])

    def test_bad_spectra(self):
        for s in ([-1,3],[3,2],[1,2,3],[True,3],['nan',3],[1,'inf']):
            with self.subTest(s=s),self.assertRaises(ValueError):fixed(s,[1,3])

    def test_bad_durations(self):
        for t in (0,-1,True,'nan'):
            with self.subTest(t=t),self.assertRaises(ValueError):fixed([1,3],[1,3],t,.2)

    def test_bad_laplacians(self):
        d=eval_case((1,2,3),(3,2,1))
        for bad in ([[1,-1,0],[0,0,0],[0,0,0]],
                    [[-1,1,0],[1,-1,0],[0,0,0]],
                    [[1,-1,0],[-1,2,0],[0,0,0]], [[1,-1],[-1,1]]):
            c=copy.deepcopy(d);c['laplacians'][0]=bad
            with self.subTest(bad=bad),self.assertRaises(ValueError):solve(c)

    def test_changed_model_or_target(self):
        d={'mode':'fixed','spectra':[[1,3],[1,3]],'durations':[.2,.2]}
        for key,val in [('stationary',[.5,.25,.25]),('apparatus_dissipation',0),('objective','per_time')]:
            with self.subTest(key=key),self.assertRaises(ValueError):solve(dict(d,**{key:val}))
        with self.assertRaises(ValueError):solve(dict(d,mode='per_time'))

    def test_invalid_exchange(self):
        for h in (0,'1/2','3/4',-1):
            with self.assertRaises(ValueError):solve({'mode':'one_edge','exchange_probabilities':[h,'1/4']})

    def test_numerical_scope_fail_closed(self):
        with self.assertRaises(ValueError):fixed([1,2],[1,2],1e8,.2)
        with self.assertRaises(ValueError):fixed(['1/10000000000000',1],[1,2])
        r=fixed([1,3],[1,3],1e-7,1e-7)
        self.assertEqual(r['numerical_checks']['resolution'],'BELOW_ABSOLUTE_CHECK_TOLERANCE')

    def test_independent_edge_circle_sample(self):
        # Independent rate-space parameterization: sum rates=(a+b)/2,
        # pair product sum=ab/3. No eigenvector-angle or delta implementation.
        def transitions(a,b,t):
            out=[]
            for phi in np.linspace(0,2*math.pi,721):
                rates=(a+b)/6+(b-a)/3*np.cos(phi+np.arange(3)*2*math.pi/3)
                if min(rates)>=-1e-12:out.append(expm(-t*L(np.maximum(rates,0))))
            return np.array(out)
        for s1,s2 in (([1,12],[2,15]),([3,10],[5,16]),([1,4],[1,9])):
            P,Q=transitions(*s1,.2),transitions(*s2,.14)
            M=P[:,None,:,:]@Q[None,:,:,:]
            sample=float(np.max(np.abs(M[:,:,0,1]-M[:,:,1,0]))/3)
            bound=fixed(s1,s2)['sharp_bound_numerical']
            self.assertLessEqual(sample,bound+1e-12)
            self.assertGreater(sample,bound-0.001)

    def test_cli_examples(self):
        for name in ('protocol_spectral_design.json','protocol_one_edge.json','protocol_fixed_total.json'):
            p=subprocess.run([sys.executable,'-B',str(ROOT/'scripts/protocol_reversal.py'),str(ROOT/'examples'/name)],capture_output=True,text=True)
            self.assertEqual(p.returncode,0,p.stderr);self.assertIn('model',json.loads(p.stdout))
        p=subprocess.run([sys.executable,'-B',str(ROOT/'scripts/protocol_reversal.py')],input='{"mode":"per_time"}',capture_output=True,text=True)
        self.assertEqual(p.returncode,2)

if __name__=='__main__': unittest.main()
