"""Independent rational half-plane clipping and finite-composition reference tests."""
import itertools
import json
import random
import subprocess
import sys
import unittest
from fractions import Fraction as F
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from coupled_formulation import solve
from formulation import solve as box_solve


def example():
    return json.loads((ROOT / 'examples/coupled-paint-proxies.json').read_text())


def clip(poly, a, b):
    """Independent two-dimensional exact polygon intersection (not active-set solving)."""
    if not poly:
        return []
    out = []
    def slack(p):
        return b - sum(x*y for x, y in zip(a, p))
    for p, q in zip(poly, poly[1:] + poly[:1]):
        sp, sq = slack(p), slack(q)
        if sp >= 0:
            out.append(p)
        if (sp < 0 < sq) or (sq < 0 < sp):
            t = sp / (sp - sq)
            out.append(tuple(x+t*(y-x) for x, y in zip(p, q)))
    return list(dict.fromkeys(out))


def reference(d):
    bounds = [tuple(map(F, p['bounds'])) for p in d['primitives']]
    (l, u), (a, b) = bounds
    poly = [(l,a), (u,a), (u,b), (l,b)]
    for obs in d['observations']:
        w = tuple(map(F, obs['weights'])); lo, hi = map(F, obs['interval']); c = F(obs['offset'])
        poly = clip(poly, w, hi-c)
        poly = clip(poly, tuple(-x for x in w), c-lo)
    if not poly:
        return 'INCONSISTENT_EVIDENCE', 0, None
    n = len(d['components']); den = d['denominator']; best = None; count = 0
    for v in itertools.product(range(den+1), repeat=n):
        if sum(v) != den:
            continue
        x = [F(t, den) for t in v]
        if not all(F(l) <= t <= F(u) for t,(l,u) in zip(x,d.get('fraction_bounds', [[0,1]]*n))):
            continue
        margins = []
        for p in d['properties']:
            vals = []
            for z in poly:
                def val(c):
                    return F(c[0]) + sum(F(t)*s for t,s in zip(c[1:],z))
                vals.append(sum(val(c)*t for c,t in zip(p['pure'],x)) + sum(val(c)*x[i]*x[j] for c,(i,j) in zip(p['pair'],itertools.combinations(range(n),2))))
            if 'lower' in p:
                margins.append((min(vals)-F(p['lower']))/F(p['scale']))
            if 'upper' in p:
                margins.append((F(p['upper'])-max(vals))/F(p['scale']))
        margin = min(margins)
        count += margin >= 0
        if best is None or margin > best:
            best = margin
    return ('NO_ADMISSIBLE_LATTICE_POINT' if best is None else 'ROBUST_FEASIBLE' if count else 'NO_ROBUST_FEASIBLE_LATTICE_POINT'), count, best


class CoupledFormulationTests(unittest.TestCase):
    def test_correlation_recovers_joint_witness(self):
        d = example(); r = solve(d)
        self.assertEqual((r['status'],r['robust_feasible_count'],r['best_margin']), ('ROBUST_FEASIBLE',1,F(1,8)))
        self.assertEqual(r['best']['fractions'], {'craft_base_A':F(1,2),'craft_base_B':F(1,2)})
        self.assertEqual(r['best']['response_intervals'], {'coverage_proxy':[F(55,8),F(57,8)],'flexibility_proxy':[F(35,8),F(37,8)]})
        self.assertEqual(len(r['uncertainty_vertices']),6)
        independent = dict(mode='design',scope=d['scope'],components=d['components'],denominator=4,properties=[dict(id='coverage_proxy',pure=[[3,5],[7,9]],pair=[[4,4]],goal='max',threshold='27/4'),dict(id='flexibility_proxy',pure=[[7,9],[1,3]],pair=[[-2,-2]],goal='max',threshold='17/4')])
        self.assertEqual(box_solve(independent)['robust_feasible_count'],0)

    def test_no_measurement_no_robust_solution(self):
        d=example();d['observations']=[];r=solve(d)
        self.assertEqual(r['status'],'NO_ROBUST_FEASIBLE_LATTICE_POINT')
        self.assertEqual(r['best_margin'],F(-3,4))
        self.assertEqual(len(r['uncertainty_vertices']),4)

    def test_inconsistent_evidence_not_vacuous_success(self):
        d=example();d['observations'][0]['interval']=[3,4];r=solve(d)
        self.assertEqual(r['status'],'INCONSISTENT_EVIDENCE')
        self.assertNotIn('best',r)

    def test_lower_dimensional_equalities(self):
        d=example();d['observations'][0]['interval']=[0,0];r=solve(d)
        self.assertEqual(r['uncertainty_vertices'],[{'u':F(-1),'v':F(1)},{'u':F(1),'v':F(-1)}])
        self.assertEqual(r['best_margin'],F(1,4))
        d['observations'].append(dict(id='fixed_u',offset=0,weights=[1,0],interval=['1/3','1/3']))
        self.assertEqual(solve(d)['uncertainty_vertices'],[{'u':F(1,3),'v':F(-1,3)}])

    def test_three_primitive_slice(self):
        d=example();d['primitives'].append(dict(id='w',bounds=[-1,1]));d['observations']=[dict(id='sum',offset=0,weights=[1,1,1],interval=[0,0])]
        for p in d['properties']:
            for c in p['pure']+p['pair']:
                c.append(0)
        r=solve(d);self.assertEqual(len(r['uncertainty_vertices']),6)
        self.assertEqual({tuple(v[k] for k in ('u','v','w')) for v in r['uncertainty_vertices']},set(itertools.permutations((-1,0,1))))

    def test_two_sided_bound_and_witnesses(self):
        d=example();d['properties'][0]['upper']='57/8';r=solve(d)
        self.assertEqual(r['best_margin'],0)
        w=r['best']['bound_witnesses']['coverage_proxy']['upper'];self.assertEqual(sum(w.values()),F(1,4))
        d['properties'][0]['upper']=7;self.assertEqual(solve(d)['status'],'NO_ROBUST_FEASIBLE_LATTICE_POINT')

    def test_empty_lattice_not_inconsistent_evidence(self):
        d=example();d['fraction_bounds']=[['1/3','1/3'],[0,1]]
        self.assertEqual(solve(d)['status'],'NO_ADMISSIBLE_LATTICE_POINT')

    def test_invalid_contract(self):
        changes=[('scope','reactive'),('denominator',0),('primitives',[dict(id='u',bounds=[1,-1])]),('observations',[dict(id='bad',weights=[1],offset=0,interval=[0,1])])]
        for k,v in changes:
            d=example();d[k]=v
            with self.subTest(k=k),self.assertRaises((ValueError,KeyError,TypeError)):
                solve(d)
        for k,v in [('scale',0),('lower',8.0),('upper',0),('pure',[[1,2]])]:
            d=example();d['properties'][0][k]=v
            with self.subTest(k=k),self.assertRaises((ValueError,KeyError,TypeError)):
                solve(d)

    def test_one_primitive_and_constant_observation(self):
        d=example();d['primitives']=d['primitives'][:1];d['observations']=[dict(id='const',offset=2,weights=[0],interval=[2,2]),dict(id='band',offset=0,weights=[1],interval=['-1/4','1/4'])]
        for p in d['properties']:
            for c in p['pure']+p['pair']:
                c.pop()
        r=solve(d);self.assertEqual(r['uncertainty_vertices'],[{'u':F(-1,4)},{'u':F(1,4)}])
        d['observations'][0]['interval']=[0,1];self.assertEqual(solve(d)['status'],'INCONSISTENT_EVIDENCE')

    def test_generated_independent_polygon_oracle(self):
        rng=random.Random(603)
        for index in range(60):
            n=rng.choice([2,3]);den=rng.randint(2,5)
            d=dict(mode='coupled_design',scope='benign_nonreactive_model',components=list('ABC'[:n]),denominator=den,primitives=[dict(id='u',bounds=[-2,2]),dict(id='v',bounds=[-2,2])],observations=[],properties=[])
            for j in range(rng.randint(0,3)):
                a=[rng.randint(-2,2) for _ in range(2)];lo=rng.randint(-5,3);hi=lo+rng.randint(1,5)
                d['observations'].append(dict(id=f'o{j}',weights=a,offset=rng.randint(-1,1),interval=[lo,hi]))
            for j in range(rng.randint(1,3)):
                cs=[[rng.randint(-3,6),rng.randint(-2,2),rng.randint(-2,2)] for _ in range(n+n*(n-1)//2)]
                p=dict(id=f'p{j}',pure=cs[:n],pair=cs[n:],scale=rng.randint(1,3))
                mode=rng.choice(['lower','upper','both'])
                if mode!='upper':p['lower']=rng.randint(-3,3)
                if mode!='lower':p['upper']=rng.randint(p.get('lower',-3),7)
                d['properties'].append(p)
            with self.subTest(index=index):
                expected=reference(d);r=solve(d)
                self.assertEqual((r['status'],r.get('robust_feasible_count',0),r.get('best_margin')),expected)
                if 'best' in r:
                    for prop in d['properties']:
                        x=[r['best']['fractions'][n] for n in d['components']]
                        for side,k in [('lower',0),('upper',1)]:
                            z=r['best']['bound_witnesses'][prop['id']][side]
                            self.assertTrue(all(F(p['bounds'][0])<=z[p['id']]<=F(p['bounds'][1]) for p in d['primitives']))
                            for o in d['observations']:
                                y=F(o['offset'])+sum(F(w)*z[p['id']] for w,p in zip(o['weights'],d['primitives']))
                                self.assertTrue(F(o['interval'][0])<=y<=F(o['interval'][1]))
                            c=prop['pure']+prop['pair'];v=x+[x[i]*x[j] for i,j in itertools.combinations(range(len(x)),2)]
                            y=sum(t*(F(row[0])+sum(F(w)*z[p['id']] for w,p in zip(row[1:],d['primitives']))) for t,row in zip(v,c))
                            self.assertEqual(y,r['best']['response_intervals'][prop['id']][k])

    def test_work_limit_does_not_claim_infeasibility(self):
        d = example()
        d['components'] = list('ABCDE'); d['denominator'] = 30
        d['observations'] = []
        for p in d['properties']:
            p['pure'] = [[1,0,0]]*5; p['pair'] = [[0,0,0]]*10
        r = solve(d)
        self.assertEqual(r['status'],'SEARCH_LIMIT')
        self.assertGreater(r['work_estimate'], r['work_limit'])
        self.assertNotIn('best',r)
        self.assertNotIn('robust_feasible_count',r)

    def test_cli_contract(self):
        p=subprocess.run([sys.executable,'-B',str(ROOT/'scripts/coupled_formulation.py'),str(ROOT/'examples/coupled-paint-proxies.json')],check=True,capture_output=True,text=True)
        r=json.loads(p.stdout);self.assertEqual(r['best_margin'],'1/8')


if __name__=='__main__':
    unittest.main()
