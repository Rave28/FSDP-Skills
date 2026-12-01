"""Exact development contrasts across W03C; no LLM or external execution."""
import json,sys,unittest
from fractions import Fraction as F
from itertools import product,permutations
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
CGO=ROOT/'skills/certified-generative-observer'
GAP=ROOT/'skills/gap-to-innovation'
sys.path[:0]=[str(CGO/'scripts'),str(GAP/'scripts')]
from weighted_path import analyze
from theory_explore import explore
from functional_split import solve

class Composition(unittest.TestCase):
    def test_affine_induction_shared_auxiliary_and_original_counterexample(self):
        a=explore(json.loads((CGO/'examples/shared-lemma.json').read_text()))
        b=explore(json.loads((CGO/'examples/failed-induction.json').read_text()))
        self.assertEqual((a['status'],a['target_rank'],a['closure_rank']),('ALL_TARGETS_PROVED',2,3))
        self.assertEqual(b['status'],'TARGET_REFUTED')
        self.assertTrue(all(F(x['value'])!=0 for x in b['counterexamples']))
    def test_coupled_coverage_preserves_marginals_not_joint_law(self):
        n,r=4,2;ind=list(product(range(n),repeat=r));coord=list(permutations(range(n),r))
        for j in range(n):
            for i in range(r):
                self.assertEqual(F(sum(p[i]==j for p in coord),len(coord)),F(1,n))
            self.assertEqual(F(sum(j in p for p in ind),len(ind)),F(7,16))
            self.assertEqual(F(sum(j in p for p in coord),len(coord)),F(1,2))
        self.assertTrue(all(set(range(n))-set(p) for p in coord)) # adaptive adversary defeats fixed-location guarantee
    def test_retained_function_transfer_requires_same_background(self):
        for x,b in product(range(-3,4),repeat=2):
            yp,ym=x+b,-x+b
            self.assertEqual(F(yp-ym,2),x)
            self.assertNotEqual(F(yp-(ym+1),2),x)
    def test_temporal_separation_and_continuous_nontrigger(self):
        def ex(n):return solve(json.loads((GAP/'examples'/f'{n}.json').read_text()))
        a=ex('sampled-readiness');b=ex('expensive-start');c=ex('continuous-readiness');d=ex('limited-peak')
        self.assertEqual(a['variable']['total_input'],F(93,64))
        self.assertEqual(a['fixed']['total_input'],F(16,5))
        self.assertEqual((a['modes']['best']['starts'],a['modes']['best']['slots']),(2,2))
        self.assertEqual((b['modes']['best']['starts'],b['modes']['best']['slots']),(1,5))
        self.assertEqual(c['variable']['total_input'],c['fixed']['total_input'])
        self.assertEqual(d['variable']['inputs'],[F(1,2),F(1,2)])
    def test_gap_missing_evidence_not_infeasibility(self):
        # Per-class feasibility booleans agree in feasible and infeasible joint systems.
        one={('r1',)};two={('r1',),('r2',)}
        self.assertTrue(one and two)
        self.assertFalse(any(a!=b for a,b in product(one,one)))
        self.assertTrue(any(a!=b for a,b in product(one,two)))
    def test_frontier_answer_conditioned_common_capability(self):
        # Source contrast: nuisance label is independent of r, coarse balance sufficient
        # for structural claim, exact r required for signed/magnitude query.
        W=list(product(range(-2,3),range(8)))
        def fibers(key,target):
            blocks={}
            for r,label in W:blocks.setdefault(key(r,label),set()).add(target(r,label))
            return all(len(s)==1 for s in blocks.values())
        self.assertFalse(fibers(lambda r,l:l,lambda r,l:r==0))
        self.assertTrue(fibers(lambda r,l:r==0,lambda r,l:r==0))
        self.assertFalse(fibers(lambda r,l:r==0,lambda r,l:F(r,24)))
        self.assertTrue(fibers(lambda r,l:r,lambda r,l:F(r,24)))
    def test_weighted_ratio_requires_positive_denominator(self):
        # A common payoff identity permits changing mass, not assuming normalization.
        m={'initial':[1],'features':['num','den'],'terminal':[[1,2],[2,4]],'stages':[[{'a':{'p':[1,0],'m':[1,1]},'b':{'p':[0,1],'m':[1,1]}}]],'queries':{'relation':[2,-1],'den':[0,1]}}
        a=analyze(m);self.assertEqual(a['queries']['relation']['range'],['0','0']);self.assertEqual(a['queries']['den']['range'],['2','4'])
        m['stages'][0][0]['a']['m'][0]=0;b=analyze(m);self.assertEqual(b['queries']['relation']['range'],['0','0']);self.assertEqual(b['queries']['den']['range'],['0','4'])
    def test_recovered_normalization_terminal_factor(self):
        # Exact reference example: the h endpoint is essential for normalization.
        p=[F(3,4),F(1,4)];z=F(10,3);h=[F(1),F(3,2)];lam=F(2)
        wrong=sum(p[j]*z**j/lam for j in (0,1));right=sum(p[j]*z**j*h[j]/(lam*h[0]) for j in (0,1))
        # The unweighted wrong mass here is 19/24; the inverse-likelihood
        # omission in the archived reference is under the *tilted* law.
        self.assertEqual(right,1);self.assertNotEqual(wrong,1)
        q=[p[j]*z**j*h[j]/(lam*h[0]) for j in (0,1)]
        self.assertEqual(sum(q[j]*lam*z**(-j) for j in (0,1)),F(9,8))
        self.assertEqual(sum(q[j]*lam*z**(-j)*h[0]/h[j] for j in (0,1)),1)

if __name__=='__main__':unittest.main()
