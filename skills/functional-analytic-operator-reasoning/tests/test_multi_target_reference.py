"""Local development tests; finite exact declared geometry only."""
import itertools
import sys
import unittest
from fractions import Fraction as Q
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from multi_target_reference import solve

REGIME = 'exact_finite_unit_targets_residual_euclidean_ball'

def problem(targets, **kw):
    d = dict(regime=REGIME, targets=targets, r_squared='16')
    d.update(kw)
    return d

def dot(a, b):
    return sum((x*y for x,y in zip(a,b)), Q(0))

def direct_planar_floor(targets):
    # Independent planar oracle: between equality directions the minimum is
    # a single smooth squared projection. Positive interior maxima occur at
    # parallel directions; breakpoints occur on signed pair bisectors.
    gs = [tuple(map(Q, g)) for g in targets]
    directions = list(gs)
    for a,b in itertools.combinations(gs, 2):
        for s in (-1,1):
            directions.append(tuple(x+s*y for x,y in zip(a,b)))
    return max(min(dot(g,a)**2/dot(a,a) for g in gs)
               for a in directions if dot(a,a))

def check_certificates(test, targets, result):
    gs = [tuple(map(Q,g)) for g in targets]
    expected_signs = {(1,) + x for x in itertools.product((-1,1),repeat=len(gs)-1)}
    seen = set()
    maxima = []
    for cert in result['sign_certificates']:
        signs = tuple(cert['signs']); seen.add(signs)
        weights = list(map(Q,cert['weights']))
        c = tuple(map(Q,cert['closest_point']))
        d2 = Q(cert['distance_squared'])
        test.assertEqual(len(weights),len(gs))
        test.assertTrue(all(w>=0 for w in weights))
        test.assertEqual(sum(weights),1)
        test.assertEqual(c,tuple(sum(w*s*g[j] for w,s,g in zip(weights,signs,gs)) for j in range(len(gs[0]))))
        test.assertEqual(dot(c,c),d2)
        test.assertTrue(all(s*dot(g,c)>=d2 for s,g in zip(signs,gs)))
        maxima.append(d2)
    test.assertEqual(seen,expected_signs)
    test.assertEqual(len(result['sign_certificates']),len(expected_signs))
    test.assertEqual(max(maxima), Q(result['projection_floor_squared']))
    a = tuple(map(Q,result['direction']))
    test.assertGreater(dot(a,a),0)
    test.assertEqual(min(dot(g,a)**2/dot(a,a) for g in gs),max(maxima))

class TestMultiTargetReference(unittest.TestCase):
    def test_original_two_target_reduction(self):
        r=solve(problem([[1,0],['3/5','4/5']]))
        self.assertEqual(r['projection_floor_squared'],'4/5')
        self.assertEqual(r['optimum_worst_squared'],'16/5')
    def test_three_orthonormal(self):
        r=solve(problem([[1,0,0],[0,1,0],[0,0,1]]))
        self.assertEqual(r['projection_floor_squared'],'1/3')
        self.assertEqual(r['optimum_worst_squared'],'32/3')
    def test_frustrated_three_targets(self):
        targets=[[1,0],['3/5','4/5'],['3/5','-4/5']]
        r=solve(problem(targets))
        self.assertEqual(r['projection_floor_squared'],'9/25')
        self.assertEqual(r['optimum_worst_squared'],'256/25')
        check_certificates(self,targets,r)
    def test_orthogonal_extra_target(self):
        r=solve(problem([[1,0],['3/5','4/5'],[0,1]],s_squared='4'))
        self.assertEqual(r['projection_floor_squared'],'1/2')
        self.assertEqual(r['optimum_worst_squared'],'8')
        self.assertEqual(r['conditional_worst_squared'],'6')
    def test_antipodal_and_duplicate(self):
        targets=[[1,0],[-1,0],[1,0]]
        r=solve(problem(targets))
        self.assertEqual(r['optimum_worst_squared'],'0')
        check_certificates(self,targets,r)
    def test_single_target_and_zero_residual(self):
        self.assertEqual(solve(problem([[1]],r_squared='0'))['conditional_worst_squared'],'0')
    def test_saturation(self):
        self.assertEqual(solve(problem([[1,0],[0,1]],s_squared='16'))['conditional_worst_squared'],'0')
    def test_bad_inputs(self):
        cases=[problem([]),problem([[1,1]]),problem([[1,0],[1]]),problem([[1.0,0]]),problem([[True,0]]),problem([[1]],r_squared='-1'),problem([[1]],s_squared='17'),problem([[1]],regime='noisy'),problem([[1]]*9),problem([[1]+[0]*16]),problem([[1]],s_squared='-1')]
        for d in cases:
            with self.subTest(d=d),self.assertRaises(ValueError):solve(d)
    def test_exhaustive_planar_oracle_and_certificates(self):
        pool=[[1,0],[0,1],[-1,0],['3/5','4/5'],['3/5','-4/5'],['5/13','12/13'],['-5/13','12/13'],['4/5','3/5']]
        for targets in itertools.combinations_with_replacement(pool,3):
            with self.subTest(targets=targets):
                r=solve(problem(targets))
                self.assertEqual(Q(r['projection_floor_squared']),direct_planar_floor(targets))
                check_certificates(self,targets,r)
    def test_sign_and_permutation_invariance(self):
        targets=[[1,0],['3/5','4/5'],['3/5','-4/5']]
        expected=solve(problem(targets))['projection_floor_squared']
        for ts in itertools.permutations(targets):
            for signs in itertools.product((-1,1),repeat=3):
                flipped=[[str(s*Q(x)) for x in g] for g,s in zip(ts,signs)]
                self.assertEqual(solve(problem(flipped))['projection_floor_squared'],expected)

if __name__=='__main__':unittest.main()
