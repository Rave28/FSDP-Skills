import itertools, random, sys, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from aggregate_evidence import integer_sum_min, uniform_sum_max, minimum_shared_certificate

def direct(q,lo,hi,total):
    return [(sum((a-b)**2 for a,b in zip(q,x)),x) for x in itertools.product(*(range(a,b+1) for a,b in zip(lo,hi))) if sum(x)==total]

class AggregateEvidence(unittest.TestCase):
    def test_nonuniform_signed_box_minimum(self):
        rng=random.Random(2402)
        for _ in range(150):
            lo=[rng.randrange(-3,2) for _ in range(4)];hi=[a+rng.randrange(4) for a in lo];q=[rng.randrange(-5,6) for _ in lo];s=rng.randint(sum(lo),sum(hi))
            v,x=integer_sum_min(q,lo,hi,s);self.assertEqual(v,min(direct(q,lo,hi,s))[0]);self.assertEqual(sum(x),s);self.assertTrue(all(a<=t<=b for a,t,b in zip(lo,x,hi)))
    def test_uniform_maximum(self):
        rng=random.Random(2403)
        for _ in range(100):
            l=rng.randint(-3,1);h=l+rng.randint(0,4);q=[rng.randint(-4,5) for _ in range(4)];s=rng.randint(4*l,4*h)
            v,x=uniform_sum_max(q,l,h,s);self.assertEqual(v,max(direct(q,[l]*4,[h]*4,s))[0]);self.assertEqual(sum(x),s)
    def test_invalid_inputs(self):
        for args in [([0],[0],[1],2),([0],[1],[0],0),([0.1],[0],[1],0),([0],[0],[1],True),([],[],[],0)]:
            with self.assertRaises(ValueError):integer_sum_min(*args)
        with self.assertRaises(ValueError):uniform_sum_max([0.1],0,1,0)
    def test_joint_certificate_and_direct_global_search(self):
        # Two engineering query conditions, three candidate equipment records; two blocks each.
        lower=[[[0,0],[0,0],[0,0]],[[0,0],[0,0],[0,0]]]
        exact=[[[1,2],[5,3],[3,6]],[[6,5],[1,2],[5,4]]]
        ids=['A','B','C'];got=minimum_shared_certificate(ids,lower,exact)
        wins=[min((sum(row),p) for p,row in zip(ids,q)) for q in exact]
        mandatory={p for _,p in wins};blocks=list(itertools.product(range(3),range(2)))
        def cert(s):
            if any((p,g) not in s for p,id in enumerate(ids) if id in mandatory for g in range(2)):return False
            return all((sum(exact[i][p][g] if (p,g) in s else lower[i][p][g] for g in range(2)),id)>=wins[i] for i in range(2) for p,id in enumerate(ids))
        best=next(s for k in range(7) for s in itertools.combinations(blocks,k) if cert(set(s)))
        self.assertEqual(got['count'],len(best));self.assertTrue(cert({(ids.index(p),g) for p,g in got['blocks']}))
    def test_tie_requires_strict_earlier_challenger(self):
        r=minimum_shared_certificate(['a','b'],[[[0,0],[1,1]]],[[[2,2],[1,1]]]);self.assertEqual(r['winners'],[(2,'b')]);self.assertEqual(r['count'],4)
    def test_no_cert_on_invalid_bound(self):
        with self.assertRaises(ValueError):minimum_shared_certificate(['p'],[[[2]]],[[[1]]])

if __name__=='__main__':unittest.main()
