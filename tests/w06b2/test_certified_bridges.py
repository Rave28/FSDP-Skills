"""Exact cross-owner checks with independent small witnesses; no scaling claim."""
import importlib.util
import itertools
import sys
import unittest
from fractions import Fraction as Q
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2] / 'skills'


def load(owner, script, operation='solve'):
    folder = ROOT / owner / 'scripts'
    sys.path.insert(0, str(folder))
    try:
        spec = importlib.util.spec_from_file_location(script, folder / (script + '.py'))
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        return getattr(m, operation)
    finally:
        sys.path.pop(0)


alg = load('algorithmic-design-and-complexity', 'algorithmic')
lin = load('certified-numerical-linear-algebra', 'linear_certificate', 'run')
lp = load('optimization-duality-certificates', 'exact_lp')
num = load('computational-numerical-discovery', 'validated_numerics')
scan = load('computational-numerical-discovery', 'numerical_discovery', 'scan')
refine = load('computational-numerical-discovery', 'numerical_discovery', 'refine')
dim = load('computational-numerical-discovery', 'dimensional_discovery')


class CertifiedBridges(unittest.TestCase):
    def checked_lp(self, model, expected):
        r = lp(model)
        self.assertEqual(r['status'], 'OPTIMAL_CERTIFIED')
        self.assertEqual(Q(r['value']), Q(expected))
        self.assertEqual(lp(dict(model, mode='verify', certificate=r['certificate']))['status'], 'CERTIFICATE_VALID')
        # Independent rational replay, including signed objective and box rows.
        n = len(model['bounds']); rows = []; rhs = []
        for i, (a, b) in enumerate(model['bounds']):
            e = [int(j == i) for j in range(n)]
            rows += [e, [-v for v in e]]; rhs += [Q(b), -Q(a)]
        for constraint in model.get('constraints', []):
            rows.append(list(map(Q, constraint['a']))); rhs.append(Q(constraint['b']))
        x = list(map(Q, r['certificate']['x'])); y = list(map(Q, r['certificate']['multipliers']))
        c = [Q(v) * (-1 if model.get('sense') == 'min' else 1) for v in model['objective']]
        self.assertTrue(all(sum(a*b for a, b in zip(row, x)) <= v for row, v in zip(rows, rhs)))
        self.assertTrue(all(v >= 0 for v in y))
        self.assertEqual([sum(y[i]*rows[i][j] for i in range(len(y))) for j in range(n)], c)
        self.assertEqual(sum(a*b for a,b in zip(c,x)), sum(a*b for a,b in zip(rhs,y)))
        return r

    def test_frontier_lp_gap_and_valid_clique_cut(self):
        edges = [[0,1],[1,2],[0,2]]
        d = {'mode':'frontier','n':3,'edges':edges,'order':[0,1,2]}
        r = alg(d); self.assertEqual(r['optimum'],1)
        self.assertEqual(alg(dict(d,state_cap=1))['status'],'STATE_LIMIT')
        rows = [{'a':[int(i in e) for i in range(3)],'b':1} for e in edges]
        model = {'bounds':[[0,1]]*3,'objective':[1]*3,'constraints':rows}
        self.checked_lp(model,'3/2')
        self.checked_lp(dict(model,constraints=rows+[{'a':[1,1,1],'b':1}]),1)
        # All 8 binary vectors independently establish cut validity in this instance.
        feasible = [x for x in itertools.product((0,1),repeat=3) if all(x[a]+x[b]<=1 for a,b in edges)]
        self.assertEqual(max(map(sum,feasible)),1)

    def test_near_singular_system_target_bound_is_sharp(self):
        d = {'A':[[1,1],[1,'1001/1000']],'b':[2,2],'x':[2,0],'b_radius':['1/100','1/100'],'target':[1,1]}
        r = lin(d); self.assertEqual(r['status'],'CERTIFIED_UNIQUE_ALL_BOX_MATRICES')
        self.assertEqual(r['component_error_bound'],['2001/100','20'])
        self.assertEqual(r['target']['intersection'],['199/100','201/100'])
        rows = []
        for row in d['A']:
            rows.extend([{'a':row,'b':'201/100'},{'a':[str(-Q(v)) for v in row],'b':'-199/100'}])
        model = {'bounds':r['solution_intervals'],'objective':[1,1],'constraints':rows}
        self.checked_lp(model,'201/100'); self.checked_lp(dict(model,sense='min'),'199/100')
        # Both endpoints attained by x=(b1,0), b2=b1; no independence probabilities needed.
        for b in [Q(199,100),Q(201,100)]:
            x = [b, Q(0)]
            self.assertEqual([sum(Q(a)*v for a,v in zip(row,x)) for row in d['A']], [b,b])
            self.assertEqual(sum(x),b)

    def test_exact_linear_root_and_range_cross_certificate(self):
        d = {'mode':'root','box':[[0,2],[0,2]],'polynomials':[[{'c':1,'powers':[1,0]},{'c':1,'powers':[0,1]},{'c':-2,'powers':[0,0]}],[{'c':1,'powers':[1,0]},{'c':'1001/1000','powers':[0,1]},{'c':'-2001/1000','powers':[0,0]}]]}
        r = num(d); self.assertEqual(r['status'],'UNIQUE_ROOT_CERTIFIED')
        self.assertEqual(r['root_box'],[(Q(1),Q(1)),(Q(1),Q(1))])
        a = lin({'A':[[1,1],[1,'1001/1000']],'b':[2,'2001/1000'],'x':[0,0],'target':[1,1]})
        self.assertEqual(a['target']['intersection'],['2','2'])
        p = num({'mode':'range','box':[[1,1],[1,1]],'polynomial':[{'c':1,'powers':[1,0]},{'c':1,'powers':[0,1]}]})
        self.assertEqual(p['outer_range'],(Q(2),Q(2))); self.assertTrue(p['exact_extrema'])

    def test_samples_do_not_exclude_hidden_zero(self):
        r = scan({'lipschitz':4,'samples':[{'x':0,'lo':1,'hi':1},{'x':1,'lo':1,'hi':1}]})
        cell = r['cells'][0]; self.assertEqual((cell['lo'],cell['hi']),('-1','3'))
        self.assertEqual(cell['classification'],'ZERO_POSSIBLE_NOT_ESTABLISHED')
        # Constant 1 and f(t)=1-4 min(t,1-t) have the same endpoints and satisfy L=4.
        self.assertEqual([1-4*min(t,1-t) for t in [Q(0),Q(1,4),Q(1,2),Q(3,4),Q(1)]],[1,0,-1,0,1])

    def test_finite_refinement_does_not_prove_future_tail(self):
        levels = [[1,2],['1/2','5/4'],['1/4','17/16']]
        a = refine({'levels':levels,'order':2}); self.assertEqual(a['richardson_estimate'],'1')
        self.assertIsNone(a['conditional_limit_interval'])
        b = refine({'levels':levels,'order':2,'future_contraction':'1/4'})
        self.assertEqual(b['conditional_limit_interval'],['1','9/8'])
        self.assertGreater(Q(10),Q(b['conditional_limit_interval'][1]))
        # A continuation equal to 10 from the next level is compatible with the finite prefix alone.

    def test_dimensionally_compatible_laws_can_disagree_on_target(self):
        # y has units of x; z is dimensionless. Two lawful monomials y=x, y=x*z.
        d = {'mode':'monomial','variables':['x','z'],'dimensions':[[1,0]],'target':[1],
             'queries':[[0,1]],'offered':[[1,0],[0,1]]}
        r = dim(d); self.assertEqual(r['queries'][0]['status'],'AMBIGUOUS')
        self.assertEqual(r['plan']['selected_indices'],[1])
        self.assertEqual(dim(dict(d,observations=[{'change':[0,1],'response':1}]))['queries'][0]['response'],'1')


if __name__ == '__main__':
    unittest.main()
