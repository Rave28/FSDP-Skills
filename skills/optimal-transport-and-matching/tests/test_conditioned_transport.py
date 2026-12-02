import json,sys,unittest,random,itertools,copy
from pathlib import Path
from fractions import Fraction as F
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from conditioned_transport import solve

def fixture():return json.loads((ROOT/'examples/moment-conditioned.json').read_text())
class TestConditioned(unittest.TestCase):
    def test_exact_range(self):
        r=solve(fixture());self.assertEqual(r['range'],[F(1,2),F(3,2)]);self.assertEqual(r['status'],'SHARP_CONDITIONED_RANGE')
    def test_point_band(self):
        d=fixture();d['band']=['1/3','1/3'];self.assertEqual(solve(d)['range'],[F(2,3)]*2)
    def test_inconsistent(self):
        d=fixture();d['band']=[2,3];r=solve(d);self.assertEqual(r['status'],'INCONSISTENT_MOMENT_BAND');self.assertEqual(r['moment_range'],[F(0),F(1)])
    def test_forbidden(self):
        d=fixture();d['target']=[[None,None],[0,1]];d['moment']=[[None,None],[0,0]];self.assertEqual(solve(d)['status'],'INFEASIBLE_MARGINALS')
    def test_zero_rows(self):
        d=fixture();d['supply']=[0,2];d['band']=[0,0];self.assertEqual(solve(d)['range'],[F(1),F(1)])
    def test_limit(self):
        d=fixture();d['max_supports']=1;self.assertEqual(solve(d)['status'],'SEARCH_LIMIT')
    def test_rational_2_by_2_oracle(self):
        rng=random.Random(29)
        for _ in range(60):
            a,b,c,e=[rng.randrange(-3,4) for k in range(4)];lo=F(rng.randrange(5),4);hi=F(rng.randrange(5),4);lo,hi=sorted([lo,hi]);d=fixture();d['target']=[[a,b],[c,e]];d['band']=[str(lo),str(hi)];r=solve(d);vals=[(a+e-b-c)*x+b+c for x in [lo,hi]];self.assertEqual(r['range'],sorted(vals));
            for k in ['minimum','maximum']:
                w=r[k]['plan'];self.assertEqual([sum(row) for row in w],[1,1]);self.assertEqual([sum(row[j] for row in w) for j in range(2)],[1,1]);self.assertTrue(lo<=w[0][0]<=hi)

    def test_three_by_three_permutation_mixture_oracle(self):
        rng=random.Random(103)
        for _ in range(24):
            c=[[rng.randrange(-3,5) for j in range(3)] for i in range(3)];h=[[rng.randrange(-2,3) for j in range(3)] for i in range(3)]
            pts=[(sum(h[i][j] for i,j in enumerate(p)),sum(c[i][j] for i,j in enumerate(p))) for p in itertools.permutations(range(3))]
            a,b=sorted([F(rng.randrange(-8,9),2),F(rng.randrange(-8,9),2)]);vals=[v for x,v in pts if a<=x<=b]
            for (x,v),(y,w) in itertools.combinations(pts,2):
                if x==y:continue
                for z in [a,b]:
                    if min(x,y)<=z<=max(x,y):
                        u=F(z-x,y-x);vals.append(v+u*(w-v))
            r=solve({'supply':[1]*3,'demand':[1]*3,'target':c,'moment':h,'band':[str(a),str(b)]})
            if vals:self.assertEqual(r['range'],[min(vals),max(vals)])
            else:self.assertEqual(r['status'],'INCONSISTENT_MOMENT_BAND')
