import itertools
from fractions import Fraction as Q
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from aggregate_target import analyze


def case(a, c, band, bounds=None, intercept=0):
    names=[str(i) for i in range(len(a))]
    return {'bounds':dict(zip(names,bounds or [[0,1] for _ in names])),
            'measurement':{'coeffs':dict(zip(names,a)),'interval':list(band)},
            'target':{'coeffs':dict(zip(names,c)),'intercept':intercept}}


def dot(c,x):
    return sum((Q(v)*Q(x.get(k,0)) for k,v in c.items()),Q(0))


def vertex_oracle(d):
    # Independent vertex enumeration: corners and intersections of each band
    # boundary with box edges. A box intersected with a slab has no other vertices.
    keys=list(d['bounds']); a=d['measurement']['coeffs']; c=d['target']['coeffs']
    l,u=map(Q,d['measurement']['interval']); vals=[]
    def add(x):
        if l<=dot(a,x)<=u and all(Q(d['bounds'][k][0])<=Q(x[k])<=Q(d['bounds'][k][1]) for k in keys):
            vals.append(Q(d['target']['intercept'])+dot(c,x))
    for corner in itertools.product(*(d['bounds'][k] for k in keys)):
        add(dict(zip(keys,corner)))
    for k in keys:
        if Q(a.get(k,0))==0: continue
        other=[j for j in keys if j!=k]
        for corner in itertools.product(*(d['bounds'][j] for j in other)):
            x=dict(zip(other,corner))
            for endpoint in (l,u):
                x[k]=(endpoint-dot(a,{j:x[j] for j in other}))/Q(a[k]);add(x)
    return [min(vals),max(vals)] if vals else None


class AggregateTests(unittest.TestCase):
    def check(self,d,expected):
        r=analyze(d)
        if expected is None:
            self.assertEqual(r['status'],'INCONSISTENT_DATA');self.assertNotIn('target_interval',r);return r
        self.assertEqual(list(map(Q,r['target_interval'])),list(map(Q,expected)))
        self.assertEqual(r['status'],'TARGET_IDENTIFIED' if Q(expected[0])==Q(expected[1]) else 'TARGET_BOUNDED')
        for label,s,v in [('lower',-1,expected[0]),('upper',1,expected[1])]:
            cert=r[label];x=cert['state'];lam=Q(cert['multiplier']);a=d['measurement']['coeffs'];c=d['target']['coeffs'];l,u=map(Q,d['measurement']['interval'])
            self.assertEqual(set(x),set(d['bounds']));self.assertTrue(all(Q(lo)<=Q(x[k])<=Q(hi) for k,(lo,hi) in d['bounds'].items()))
            measured=dot(a,x);self.assertLessEqual(l,measured);self.assertLessEqual(measured,u)
            self.assertEqual(Q(cert['measurement']),measured);self.assertEqual(Q(cert['target']),Q(v));self.assertEqual(Q(d['target']['intercept'])+dot(c,x),Q(v))
            dual=s*Q(d['target']['intercept'])+lam*(u if lam>=0 else l)
            for k,(lo,hi) in d['bounds'].items():
                residual=s*Q(c.get(k,0))-lam*Q(a.get(k,0));dual+=max(residual*Q(lo),residual*Q(hi))
            self.assertEqual(dual,s*Q(v));self.assertEqual(Q(cert['oriented_dual_bound']),dual)
        return r
    def test_saturation_identifies_target_not_state(self): self.check(case([1,1,0],[1,0,0],[0,0]),[0,0])
    def test_noisy_shared_balance(self): self.check(case([1,1,1],[1,1,0],['39/5','41/5'],[[0,4],[0,4],[0,1]]),['34/5',8])
    def test_shared_ranking(self): self.assertEqual(self.check(case([1,1],[1,1],['3/2',2],intercept=-1),['1/2',1])['sign'],'POSITIVE')
    def test_positive_slope_upper(self): self.check(case([1,2],[3,1],[0,1]),[0,3])
    def test_negative_slope_lower(self): self.check(case([1,1],[-3,-1],[1,2]),[-4,-1])
    def test_mixed_signs_slack_optimum(self): self.check(case([1,1],[2,-3],['1/2','3/2']),[-3,2])
    def test_negative_measurement_coefficients(self): self.check(case([-2,1],[1,3],[-1,-1]),['1/2',4])
    def test_zero_measurement_coordinate(self): self.check(case([1,0],[2,5],['1/2','1/2']),[1,6])
    def test_constant_measurement(self): self.check(case([0,0],[2,-1],[-1,1]),[-1,2])
    def test_inconsistent_zero_measurement(self): self.check(case([0,0],[1,1],[1,2]),None)
    def test_inconsistent_band(self): self.check(case([1,1],[1,0],[3,4]),None)
    def test_fixed_coordinate(self): self.check(case([1,-1],[1,1],[0,0],[[2,2],[0,3]]),[4,4])
    def test_fractional_negative_bounds(self):
        d=case(['-2/3','3/4'],['1/5','-2/7'],['-1/3','1/2'],[['-3/2','1/2'],['-1','2/3']],intercept='1/4');self.check(d,vertex_oracle(d))
    def test_band_wider_than_physical_range(self): self.check(case([1,-1],[2,3],[-100,100]),[0,5])
    def test_ties(self): self.check(case([1,2],[2,4],['3/2','3/2']),[3,3])
    def test_weak_preference_is_not_strict(self): self.assertEqual(self.check(case([1,1],[1,0],[0,2]),[0,1])['sign'],'NONNEGATIVE')
    def test_malformed(self):
        d=case([1],[1],[0,1]); bad=[{**d,'extra':0},case([1],[1],[1,0]),case([1],[1],[0,1],[[1,0]]),case([True],[1],[0,1]),case([1],[0.1],[0,1]),case([1],[1],['nan',1])]
        for item in bad:
            with self.subTest(item=item),self.assertRaises(ValueError): analyze(item)
    def test_unknown_variable(self):
        d=case([1],[1],[0,1]);d['target']['coeffs']['missing']=1
        with self.assertRaises(ValueError): analyze(d)
    def test_sparse_coefficients(self):
        d=case([1,1],[1,1],[1,1]);d['target']['coeffs']={'0':1};self.check(d,[0,1])
    def test_exact_noise_decision_boundary(self):
        for eps in [Q(0),Q(1,5),Q(499,1000),Q(1,2),Q(501,1000),Q(8),Q(10)]:
            d=case([1,1,1],[1,1,0],[str(8-eps),str(8+eps)],[[0,4],[0,4],[0,1]],intercept='-13/2')
            r=self.check(d,[max(Q(0),7-eps)-Q(13,2),Q(3,2)])
            self.assertEqual(r['sign']=='POSITIVE',eps<Q(1,2))
    def test_exhaustive_vertex_oracle(self):
        count=0
        for a in itertools.product((-1,0,1),repeat=3):
            for c in itertools.product((-1,0,1),repeat=3):
                for band in [(-3,-2),(-1,0),(0,0),('1/2','3/2'),(2,3),(-4,4)]:
                    d=case(a,c,band);self.check(d,vertex_oracle(d));count+=1
        self.assertEqual(count,4374)


if __name__=='__main__':unittest.main()
