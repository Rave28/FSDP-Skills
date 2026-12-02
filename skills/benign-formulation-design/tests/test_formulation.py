import unittest,json,sys,itertools,random
from fractions import Fraction as F
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R/'scripts'))
from formulation import solve

def load(n):return json.loads((R/'examples'/f'{n}.json').read_text())
class TestFormulation(unittest.TestCase):
    def test_joint_goal(self):
        r=solve(load('paint-proxies'));self.assertEqual(r['robust_feasible_count'],1);self.assertEqual(r['guarantee_frontier'][0]['fractions'],{'craft_base_A':F(1,2),'craft_base_B':F(1,2)})
    def test_midpoint(self):self.assertEqual(solve(load('midpoint-contrast'))['beta_interval'],[F(26,5),F(34,5)])
    def test_offset_cancellation(self):
        d=load('midpoint-contrast');a=solve(d);d.update(pure_a=104,pure_b=108,midpoint='215/2');self.assertEqual(a,solve(d))
    def test_min_goal(self):
        d=load('paint-proxies');d['properties']=[dict(id='upper',pure=[[1,1],[5,5]],pair=[[0,0]],goal='min',threshold=2)];r=solve(d);self.assertEqual(r['robust_feasible_count'],2);self.assertEqual(r['guarantee_frontier'][0]['fractions']['craft_base_A'],1)
    def test_empty(self):
        d=load('paint-proxies');d['properties'][0]['threshold']=100;self.assertEqual(solve(d)['status'],'NO_FEASIBLE_LATTICE_POINT')
    def test_safety_scope(self):
        d=load('paint-proxies');d['scope']='reactive';self.assertRaises(ValueError,solve,d)
    def test_corner_oracle(self):
        rng=random.Random(1801)
        for _ in range(45):
            specs=[]
            for k in range(2):
                c=[sorted([rng.randint(-2,6),rng.randint(-2,6)]) for _ in range(6)]
                specs.append(dict(id=str(k),pure=c[:3],pair=c[3:],goal='max' if k==0 else 'min',threshold=-1 if k==0 else 4))
            d=dict(mode='design',scope='benign_nonreactive_model',components=['A','B','C'],denominator=4,properties=specs)
            expected=[]
            for a,b,c in itertools.product(range(5),repeat=3):
                if a+b+c!=4:continue
                x=[F(a,4),F(b,4),F(c,4)];w=x+[x[0]*x[1],x[0]*x[2],x[1]*x[2]];v=[]
                for p in specs:
                    vals=[sum(z*h for z,h in zip(corner,w)) for corner in itertools.product(*(p['pure']+p['pair']))]
                    v.append(min(vals) if p['goal']=='max' else -max(vals))
                if v[0]>=-1 and v[1]>=-4:expected.append(tuple(v))
            r=solve(d);self.assertEqual(r['robust_feasible_count'],len(expected))
            front={v for v in expected if not any(u!=v and all(a>=b for a,b in zip(u,v)) for u in expected)}
            self.assertEqual({r['guarantee_vector'] for r in r['guarantee_frontier']},front)
if __name__=='__main__':unittest.main()
