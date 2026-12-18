import itertools
import random
import unittest
from invariant_readout import analyze,atom,dot

def determinant(A):
    n=len(A)
    if n==0:return 1
    return sum((-1)**j*A[0][j]*determinant([r[:j]+r[j+1:] for r in A[1:]]) for j in range(n))

def rank(A,n):
    for k in range(min(len(A),n),0,-1):
        for rs in itertools.combinations(A,k):
            for cs in itertools.combinations(range(n),k):
                if determinant([[r[j] for j in cs] for r in rs]):
                    return k
    return 0

def world(i,t,v):
    return dict(id=str(i),target=t,primitive_values=v)

def direct(worlds):
    n=len(worlds[0]['primitive_values'])
    pairs=list(itertools.combinations(worlds,2))
    def d(a,b):return [x-y for x,y in zip(a['primitive_values'],b['primitive_values'])]
    same=[d(a,b) for a,b in pairs if atom(a['target'])==atom(b['target'])]
    r=rank(same,n)
    return all(rank(same+[d(a,b)],n)>r for a,b in pairs if atom(a['target'])!=atom(b['target'])),r

class InvariantTests(unittest.TestCase):
    def check(self,W):
        a=analyze({'worlds':W});possible,r=direct(W)
        self.assertEqual(a['within_class_rank'],r)
        self.assertEqual(a['status'] in ('CONSTRUCTED','TARGET_ALREADY_IDENTIFIED'),possible)
        pairs=list(itertools.combinations(W,2))
        B=a['kernel_basis']
        self.assertEqual(len(B),len(W[0]['primitive_values'])-r)
        for x,y in pairs:
            if atom(x['target'])==atom(y['target']):
                for v in B:
                    self.assertEqual(dot(v,x['primitive_values']),dot(v,y['primitive_values']))
        if possible:
            k=a['coefficients']
            for w in W:self.assertEqual(a['readings'][w['id']],dot(k,w['primitive_values']))
            for x,y in pairs:self.assertEqual(a['readings'][x['id']]==a['readings'][y['id']],atom(x['target'])==atom(y['target']))
            if a['status']=='CONSTRUCTED':
                self.assertEqual(a['minimum_class_gap'],min(abs(a['readings'][x['id']]-a['readings'][y['id']]) for x,y in pairs if atom(x['target'])!=atom(y['target'])))
        else:
            x,y=[next(w for w in W if w['id']==i) for i in a['obstruction_pair']]
            self.assertNotEqual(atom(x['target']),atom(y['target']))
            for v in B:self.assertEqual(dot(v,x['primitive_values']),dot(v,y['primitive_values']))

    def test_nuisance_cancellation(self):
        W=[world(i,str(t),[t+b,b]) for i,(t,b) in enumerate(itertools.product(range(3),range(2)))]
        self.check(W);self.assertEqual(analyze({'worlds':W})['coefficients'],[1,-1])

    def test_xor_linear_failure_nonlinear_success(self):
        W=[world(i,x^y,[x,y]) for i,(x,y) in enumerate(itertools.product(range(2),repeat=2))]
        self.check(W);a=analyze({'worlds':W})
        self.assertEqual(a['obstruction'],'WITHIN_CLASS_SPAN')
        self.assertEqual(len({tuple(w['primitive_values']) for w in W}),4)

    def test_raw_alias(self):
        W=[world(0,True,[1,2]),world(1,1,[1,2])]
        self.check(W);self.assertEqual(analyze({'worlds':W})['obstruction'],'RAW_ALIAS')

    def test_generic_combination_not_basis_alone(self):
        W=[world(i,i,list(v)) for i,v in enumerate(itertools.product(range(2),repeat=2))]
        self.check(W);a=analyze({'worlds':W})
        self.assertTrue(all(len(set(dot(v,w['primitive_values']) for w in W))<4 for v in a['kernel_basis']))
        self.assertEqual(len(set(a['readings'].values())),4)

    def test_random_rank_oracle(self):
        rng=random.Random(1010)
        for _ in range(256):
            n=rng.randrange(1,5);m=rng.randrange(1,7)
            W=[world(i,rng.choice([True,1,0,'a']),[rng.randrange(-2,3) for _ in range(n)]) for i in range(m)]
            self.check(W)

    def test_invalid_and_limits(self):
        self.assertEqual(analyze({'worlds':[]})['status'],'INCONSISTENT_DATA')
        self.assertRaises(ValueError,analyze,{'worlds':[world(0,0,[True])]})
        self.assertRaises(ValueError,analyze,{'worlds':[world(0,0,[0]),world(0,1,[1])]})
        self.assertEqual(analyze({'worlds':[world(0,1,[0]*13)]})['status'],'SEARCH_LIMIT')
