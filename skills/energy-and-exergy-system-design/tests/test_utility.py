"""Independent finite-menu tests; integer-unit oracle does not use transport construction."""
import copy
import random
import sys
import unittest
from fractions import Fraction as F
from functools import lru_cache
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
try:
    from utility import solve
except ModuleNotFoundError:
    def solve(_):
        raise AssertionError('finite utility operation not implemented')


def sample():
    return dict(hot=[[500,40],[350,60]], cold=[[400,70],[300,30]],
                heaters=[[420,30],[600,30]], coolers=[[330,30],[280,30]],
                ambient=300, minimum_approach=20)


class UtilityTests(unittest.TestCase):
    def test_grade_choice(self):
        r=solve(sample())
        self.assertEqual(r['status'], 'OPTIMAL_DIRECT_UTILITY_PLAN')
        self.assertEqual(r['external_heating_required'], 30)
        self.assertEqual(r['external_cooling_required'], 30)
        self.assertEqual(r['recovered_heat'], 70)
        self.assertEqual(r['heater_used'], [30,0])
        self.assertEqual(r['cooler_used'], [30,0])
        self.assertEqual(r['transfer_entropy_generation'], F(1,50)+F(1,70)+F(1,280)+F(2,385))

    def test_wrong_grade(self):
        d=sample();d['heaters']=[[380,30]]
        r=solve(d)
        self.assertEqual(r['status'],'INFEASIBLE_UTILITY_MENU')
        self.assertEqual(r['cut_deficit'],30)
        self.assertNotIn('internal_plan',r)

    def test_cooler_grade(self):
        d=sample();d['coolers']=[[340,60]]
        r=solve(d);self.assertEqual(r['status'],'INFEASIBLE_UTILITY_MENU')
        self.assertGreater(r['cut_deficit'],0)

    def test_reroute_with_internal_cap(self):
        d=dict(hot=[[500,1],[450,1]],cold=[[400,1],[350,1]],heaters=[],coolers=[],ambient=300,minimum_approach=20,internal_caps=[[None,0],[None,None]])
        r=solve(d);self.assertEqual(r['internal_plan'],[[1,0],[0,1]])
        self.assertEqual(r['external_heating_required'],0)

    def test_rational_duties_and_approach(self):
        d=dict(hot=[[400,'3/2']],cold=[[399,'1/2']],heaters=[[500,1]],coolers=[[300,2]],ambient=300,minimum_approach=1,internal_caps=[['1/3']])
        r=solve(d);self.assertEqual(r['recovered_heat'],F(1,3))
        self.assertEqual(r['external_heating_required'],F(1,6));self.assertEqual(r['external_cooling_required'],F(7,6))

    def test_zero_duties(self):
        d=dict(hot=[[400,0]],cold=[[300,0]],heaters=[],coolers=[],ambient=300,minimum_approach=0)
        r=solve(d);self.assertEqual(r['external_heating_required'],0);self.assertEqual(r['transfer_entropy_generation'],0)

    def test_zero_approach(self):
        d=dict(hot=[[400,1]],cold=[[400,1]],heaters=[],coolers=[],ambient=300,minimum_approach=0)
        self.assertEqual(solve(d)['transfer_exergy_destruction'],0)

    def test_certificate_roundtrip_and_forgery(self):
        d=sample();r=solve(d);d['certificate']=r['certificate'];self.assertEqual(solve(d),r)
        bad=copy.deepcopy(d);bad['certificate']['flow'][0]='9999'
        with self.assertRaises(ValueError):solve(bad)
        bad=copy.deepcopy(d);bad['certificate']['potentials'][0]=['9999','0']
        with self.assertRaises(ValueError):solve(bad)

    def test_infeasible_certificate_roundtrip_and_forgery(self):
        d=sample();d['heaters']=[[380,30]];r=solve(d);d['certificate']=r['certificate'];self.assertEqual(solve(d),r)
        d['certificate']['reachable']=[]
        with self.assertRaises(ValueError):solve(d)

    def test_no_unmodeled_utility_to_utility_transfer(self):
        d=dict(hot=[[400,0]],cold=[[300,0]],heaters=[[600,5]],coolers=[[280,5]],ambient=300,minimum_approach=0)
        r=solve(d);self.assertEqual(r['heater_used'],[0]);self.assertEqual(r['cooler_used'],[0]);self.assertEqual(r['transfer_entropy_generation'],0)

    def test_invalid_inputs(self):
        for patch in [dict(ambient=0),dict(minimum_approach=-1),dict(heaters=[[400,-1]]),dict(coolers=[[0,1]]),dict(internal_caps=[[1]]),dict(unmodeled_heat_pump=True),dict(hot=[[500,1.5]])]:
            with self.subTest(patch=patch),self.assertRaises(ValueError):solve(dict(sample(),**patch))

    def test_independent_unit_oracle_100(self):
        rng=random.Random(20261202)
        for k in range(100):
            h=[[rng.randrange(3,6)*100,rng.randrange(3)] for _ in range(2)]
            c=[[rng.randrange(3,6)*100,rng.randrange(3)] for _ in range(2)]
            a=[[rng.randrange(3,7)*100,rng.randrange(3)] for _ in range(2)]
            b=[[rng.randrange(2,6)*100,rng.randrange(3)] for _ in range(2)]
            delta=rng.choice([0,50,100]);caps=[[rng.randrange(3) for j in c] for i in h]
            # Enumerate every real physical flow by hot units, then remaining cold units.
            hu=[i for i,(_,Q) in enumerate(h) for _ in range(Q)]
            @lru_cache(None)
            def finish(remaining,heatcap):
                if not any(remaining):return (0,F(0))
                j=next(j for j,x in enumerate(remaining) if x); rr=list(remaining);rr[j]-=1;best=None
                for m,(T,_) in enumerate(a):
                    if heatcap[m] and T>=c[j][0]+delta:
                        cc=list(heatcap);cc[m]-=1;sub=finish(tuple(rr),tuple(cc))
                        if sub is not None:
                            z=(sub[0]+1,sub[1]+F(1,c[j][0])-F(1,T));best=z if best is None else min(best,z)
                return best
            @lru_cache(None)
            def brute(i,remaining,coolcap,icaps):
                if i==len(hu):return finish(remaining,tuple(Q for _,Q in a))
                t=hu[i];T=h[t][0];out=[]
                for j,(U,_) in enumerate(c):
                    if remaining[j] and icaps[2*t+j] and T>=U+delta:
                        rr=list(remaining);rr[j]-=1;cc=list(icaps);cc[2*t+j]-=1;z=brute(i+1,tuple(rr),coolcap,tuple(cc))
                        if z is not None:out.append((z[0],z[1]+F(1,U)-F(1,T)))
                for j,(U,_) in enumerate(b):
                    if coolcap[j] and T>=U+delta:
                        cc=list(coolcap);cc[j]-=1;z=brute(i+1,remaining,tuple(cc),icaps)
                        if z is not None:out.append((z[0],z[1]+F(1,U)-F(1,T)))
                return min(out) if out else None
            expected=brute(0,tuple(Q for _,Q in c),tuple(Q for _,Q in b),tuple(x for row in caps for x in row))
            r=solve(dict(hot=h,cold=c,heaters=a,coolers=b,ambient=300,minimum_approach=delta,internal_caps=caps))
            with self.subTest(case=k):
                if expected is None:self.assertEqual(r['status'],'INFEASIBLE_UTILITY_MENU')
                else:self.assertEqual((r['external_heating_required'],r['transfer_entropy_generation']),expected)

if __name__=='__main__':unittest.main()
