import sys,unittest,itertools,random
from fractions import Fraction as F
from pathlib import Path
import sympy as s
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from mass_robust import solve
from spectral import lap

def check(L,m,g):
    n=len(m);Q=s.Matrix(n,n-1,lambda i,j:int(i==j) if i<n-1 else -s.Rational(m[j])/s.Rational(m[-1]));A=Q.T*(s.Matrix(L)-g*s.diag(*m))*Q
    return all(A.extract(I,I).det()>=0 for k in range(1,n) for I in itertools.combinations(range(n-1),k))

def oracle(d):
    n=d['n'];inc=d['increments'];g=F(d['threshold']);edges=d['edges']
    for k in range(len(inc)+1):
        winners=[]
        for ids in itertools.combinations(range(len(inc)),k):
            L=lap(n,[(a,b,F(c)) for a,b,c in edges+[inc[i] for i in ids]])
            if all(check(L,m,g) for m in d['masses']):winners.append(list(ids))
        if winners:return winners
    return []

class MassRobust(unittest.TestCase):
    def test_mass_changes_design(self):
        d={'n':2,'edges':[[0,1,1]],'masses':[[1,1],[2,2]],'threshold':2,'increments':[[0,1,1]]};r=solve(d)
        self.assertEqual(r['designs'],[[0]]);self.assertEqual(r['minimum_cardinality'],1)
        self.assertEqual(r['rejected'][0]['rayleigh'],1)
    def test_mass_weighted_eigenvector(self):
        d={'n':2,'edges':[[0,1,2]],'masses':[[1,2]],'threshold':3,'increments':[]};r=solve(d)
        self.assertEqual(r['designs'],[[]]);w=r['baseline'][0]['eigenvector'];self.assertEqual(w[0]+2*w[1],0)
    def test_disconnected(self):
        self.assertEqual(solve({'n':2,'edges':[],'masses':[[1,1]],'threshold':1,'increments':[]})['status'],'NO_ROBUST_DESIGN')
    def test_invalid(self):
        with self.assertRaises(ValueError):solve({'n':2,'edges':[],'masses':[[1,0]],'threshold':1,'increments':[]})
    def test_zero_threshold(self):
        self.assertEqual(solve({'n':3,'edges':[],'masses':[[1,2,3]],'threshold':0,'increments':[]})['designs'],[[]])
    def test_generated_oracle(self):
        rng=random.Random(10604)
        for _ in range(70):
            n=rng.randrange(2,5);d={'n':n,'edges':[[i,i+1,rng.randrange(1,4)] for i in range(n-1) if rng.random()<.8],'increments':[[i,i+1,1] for i in range(n-1)],'threshold':rng.randrange(1,4),'masses':[[rng.randrange(1,4) for _ in range(n)] for _ in range(2)]}
            r=solve(d);self.assertEqual(r['designs'],oracle(d))
            for reject in r['rejected']:
                x=reject['weighted_mean_zero_witness'];m=d['masses'][reject['scenario']]
                es=d['edges']+[d['increments'][i] for i in reject['selected']]
                self.assertEqual(sum(a*b for a,b in zip(x,m)),0)
                ray=sum(F(w)*(x[a]-x[b])**2 for a,b,w in es)/sum(a*b*b for a,b in zip(m,x))
                self.assertEqual(ray,reject['rayleigh']);self.assertLess(ray,d['threshold'])
