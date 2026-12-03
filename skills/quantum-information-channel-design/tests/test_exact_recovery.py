import sys,unittest,random,json
from pathlib import Path
import sympy as s
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from exact_recovery import solve
from quantum import matrix,simp

def raw(M):
    return [[str(s.re(x)) if s.im(x)==0 else [str(s.re(x)),str(s.im(x))] for x in row] for row in M.tolist()]

def verify(d,r):
    V=matrix(d['encoding']);Es=[matrix(e) for e in d['kraus']];Rs=r['recovery_kraus'];n=Es[0].rows;k=V.cols
    assert simp(sum((R.H*R for R in Rs),s.zeros(n)))==s.eye(n)
    for a in range(k):
        for b in range(k):
            X=s.zeros(k);X[a,b]=1
            Y=sum((R*E*V*X*V.H*E.H*R.H for R in Rs for E in Es),s.zeros(k))
            assert simp(Y)==X

class Recovery(unittest.TestCase):
    def test_orthogonal_syndromes(self):
        d=json.loads((Path(__file__).parents[1]/'examples/exact-recovery.json').read_text());r=solve(d)
        self.assertEqual(r['status'],'EXACT_RECOVERY');self.assertEqual(r['syndrome_rank'],2);verify(d,r)
    def test_identity_subspace(self):
        d={'encoding':[[1,0],[0,1],[0,0]],'kraus':[raw(s.eye(3))]};r=solve(d);verify(d,r)
        self.assertEqual(r['syndrome_rank'],1)
    def test_dephasing_fails(self):
        d={'encoding':raw(s.eye(2)),'kraus':[raw(s.Rational(3,5)*s.eye(2)),raw(s.diag(s.Rational(4,5),-s.Rational(4,5)))]}
        r=solve(d);self.assertEqual(r['status'],'NOT_EXACTLY_CORRECTABLE');self.assertIn('witness',r)
    def test_dependent_error_images(self):
        d={'encoding':raw(s.eye(2)),'kraus':[raw(s.Rational(3,5)*s.eye(2)),raw(s.I*s.Rational(4,5)*s.eye(2))]}
        r=solve(d);self.assertEqual(r['syndrome_rank'],1);verify(d,r)
    def test_rectangular(self):
        d={'encoding':raw(s.eye(2)),'kraus':[[[1,0],[0,1],[0,0]]]};r=solve(d);verify(d,r)
    def test_invalid(self):
        for d in [{'encoding':[[1,1]],'kraus':[[[1]]]},{'encoding':[[1],[0]],'kraus':[[[1,0],[0,0]]]},{'encoding':[[1]],'kraus':[]}]:
            with self.assertRaises(ValueError):solve(d)
    def test_generated_codes(self):
        rng=random.Random(10602)
        for a,b,c in [(3,4,5),(5,12,13),(8,15,17)]:
            for _ in range(8):
                inds=list(range(4));rng.shuffle(inds);V=s.eye(4)[:,inds[:2]];U=s.zeros(4)
                for i,j in zip(inds[:2],inds[2:]):U[i,j]=U[j,i]=rng.choice([1,-1])
                d={'encoding':raw(V),'kraus':[raw(s.Rational(a,c)*s.eye(4)),raw(s.I*s.Rational(b,c)*U)]};r=solve(d);verify(d,r)
