import itertools, random, sys, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from algorithmic import solve, load

class AlgorithmicTests(unittest.TestCase):
    def run_graph(self,n,edges,order=None,weights=None,**kw):
        d=dict(mode='frontier',n=n,edges=edges,order=list(range(n)) if order is None else order,**kw)
        if weights is not None:d['weights']=weights
        return solve(d)
    def brute(self,n,edges,w):
        return max(sum(w[i] for i in range(n) if mask>>i&1) for mask in range(1<<n) if all(not(mask>>a&1 and mask>>b&1) for a,b in edges))
    def test_empty(self): self.assertEqual(self.run_graph(0,[])['optimum'],0)
    def test_negative(self): self.assertEqual(self.run_graph(3,[[0,1]],weights=[-2,-1,-3])['optimum'],0)
    def test_order_width(self):
        edges=[[i,i+1] for i in range(11)]
        a=self.run_graph(12,edges); b=self.run_graph(12,edges,order=list(range(0,12,2))+list(range(1,12,2)))
        self.assertEqual(a['optimum'],b['optimum']); self.assertEqual(a['frontier_width'],1); self.assertEqual(b['frontier_width'],6); self.assertEqual(b['max_states'],64)
    def test_brute_random(self):
        rng=random.Random(5102)
        for _ in range(100):
            n=rng.randrange(1,10); edges=[[a,b] for a,b in itertools.combinations(range(n),2) if rng.random()<.35]; w=[rng.randrange(-4,10) for _ in range(n)]; order=list(range(n));rng.shuffle(order)
            r=self.run_graph(n,edges,order,w); self.assertEqual(r['optimum'],self.brute(n,edges,w)); self.assertEqual(sum(w[i] for i in r['witness']),r['optimum']); self.assertLessEqual(r['max_states'],2**r['frontier_width'])
    def test_cap(self):
        r=self.run_graph(4,[[0,2],[1,3]],state_cap=1);self.assertEqual(r['status'],'STATE_LIMIT');self.assertFalse(r['optimality_certified']);self.assertNotIn('optimum',r)
    def test_edges_and_order(self):
        for e in ([[0,0]],[[0,1],[1,0]],[[0,3]],[[True,1]]):
            with self.assertRaises(ValueError):self.run_graph(3,e)
        with self.assertRaises(ValueError):self.run_graph(3,[],[0,0,2])
    def test_cnf_two_way(self):
        rng=random.Random(221)
        for _ in range(60):
            clauses=[[rng.choice([-2,-1,1,2]) for _ in range(rng.randrange(3))] for _ in range(rng.randrange(5))]
            d=dict(mode='cnf_reduction',nvars=2,clauses=clauses)
            r=solve(d);g=r['graph'];m=solve(dict(mode='frontier',**g));sat=[list(a) for a in itertools.product((False,True),repeat=2) if all(any(a[abs(l)-1]==(l>0) for l in c) for c in clauses)]
            self.assertEqual(m['optimum']==len(clauses),bool(sat))
            if sat:
                enc=solve(dict(d,assignment=sat[0])); dec=solve(dict(d,independent_set=enc['encoded_independent_set']));self.assertEqual(dec['witness_status'],'DECODED_SATISFYING_ASSIGNMENT');self.assertIn(dec['decoded_assignment'],sat)
    def test_cnf_invalid_witness(self):
        d=dict(mode='cnf_reduction',nvars=1,clauses=[[1],[-1]],independent_set=[0,1]); self.assertEqual(solve(d)['witness_status'],'NOT_TARGET_WITNESS')
    def test_duplicate_literal_tautology(self):
        d=dict(mode='cnf_reduction',nvars=1,clauses=[[1,1,-1]],assignment=[False],independent_set=[2]); self.assertEqual(solve(d)['decoded_assignment'],[False])
    def test_comparison(self):
        self.assertEqual(solve(dict(mode='comparison',task='sort_distinct',n=10))['worst_case_comparisons_at_least'],22)
        self.assertEqual(solve(dict(mode='comparison',task='sort_distinct',n=1))['worst_case_comparisons_at_least'],0)
        self.assertEqual(solve(dict(mode='comparison',task='maximum',n=12))['worst_case_comparisons'],11)
    def test_validation(self):
        for s in ('{"mode":"frontier","mode":"comparison"}','{"n":NaN}'):
            with self.assertRaises(ValueError):load(s)
        with self.assertRaises(ValueError):solve(dict(mode='cnf_reduction',nvars=2,clauses=[[0]]))
        with self.assertRaises(ValueError):solve(dict(mode='comparison',n=True,task='maximum'))

if __name__=='__main__':unittest.main()
