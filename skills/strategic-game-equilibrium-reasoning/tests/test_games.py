import unittest,sys,random,json,subprocess,itertools
from fractions import Fraction as F
from pathlib import Path
P=Path(__file__).resolve().parents[1];sys.path.insert(0,str(P/'scripts'))
from games import run,vertices,audit,nash,ce_audit,correlated,rat,obj
A=[[-2,4],[0,2]];B=[[-2,0],[4,2]]
def game(a,b,mode='nash',**kw):return run(dict(mode=mode,row=a,column=b,**kw))
class Tests(unittest.TestCase):
    def test_chicken(self):
        r=game(A,B);self.assertEqual(set(r['pure_equilibria']),{(0,1),(1,0)});self.assertEqual(len(r['support_components']),3)
        v=next(c for c in r['support_components'] if len(c['row_support'])==2);self.assertEqual(v['row_witness'],(F(1,2),)*2);self.assertEqual(v['witness_audit']['expected_payoffs'],(1,1))
    def test_constant_sum(self):
        r=game([[1,-1],[-1,1]],[[-1,1],[1,-1]]);self.assertFalse(r['pure_equilibria']);self.assertEqual(r['constant_sum_certificate']['row_value'],0);self.assertEqual(r['constant_sum_certificate']['row_security_strategy'],(F(1,2),)*2)
    def test_shifted_constant_sum(self):
        r=game([[2,0],[0,2]],[[3,5],[5,3]]);self.assertEqual(r['constant_sum_certificate']['constant_sum'],5);self.assertEqual(r['constant_sum_certificate']['row_value'],1)
    def test_rock_paper_scissors(self):
        a=[[0,-1,1],[1,0,-1],[-1,1,0]];r=game(a,[[-v for v in row] for row in a]);self.assertEqual(len(r['support_components']),1);self.assertEqual(r['support_components'][0]['row_witness'],(F(1,3),)*3)
    def test_full_degeneracy(self):
        r=game([[0,0],[0,0]],[[1,1],[1,1]]);self.assertEqual(len(r['support_components']),9);c=r['support_components'][-1];self.assertEqual(len(c['row_polytope_vertices']),2);self.assertEqual(len(c['column_polytope_vertices']),2)
    def test_singular_support_partial(self):
        r=game([[1,1],[0,0]],[[0,0],[0,0]]);self.assertEqual(len(r['support_components']),3);self.assertTrue(all(c['row_support']==(0,) for c in r['support_components']))
    def test_rectangular(self):
        r=game([[0,1,3]],[[2,2,1]]);self.assertEqual(len(r['support_components']),3);self.assertEqual(r['pure_equilibria'],[(0,0),(0,1)])
    def test_audit(self):
        r=game(A,B,'audit_nash',p=[1,0],q=[1,0]);self.assertEqual(r['unilateral_regret'],(2,2));self.assertFalse(r['is_nash'])
    def test_egalitarian(self):
        r=game(A,B,'correlated',objective='egalitarian',weights=None);self.assertEqual(r['optimum'],2);self.assertEqual(r['audit']['expected_payoffs'],[2,2]);self.assertTrue(r['audit']['is_correlated_equilibrium'])
    def test_weighted(self):
        r=game(A,B,'correlated',objective='weighted',weights=[1,0]);self.assertEqual(r['optimum'],4)
    def test_disclosure(self):
        a=[[6,2],[7,0]];b=[[6,7],[2,0]];r=game(a,b,'audit_correlated',distribution=[['1/3','1/3'],['1/3',0]]);self.assertTrue(r['is_correlated_equilibrium']);self.assertFalse(game(a,b,'audit_nash',p=[1,0],q=[1,0])['is_nash'])
    def test_bad_correlated(self):
        r=game(A,B,'audit_correlated',distribution=[[1,0],[0,0]]);self.assertFalse(r['is_correlated_equilibrium'])
    def test_grid_completeness(self):
        rng=random.Random(1231);grid=[(F(i,6),1-F(i,6)) for i in range(7)]
        for _ in range(60):
            a=[[F(rng.randrange(-2,3)) for j in range(2)] for i in range(2)];b=[[F(rng.randrange(-2,3)) for j in range(2)] for i in range(2)];r=nash(a,b)
            for p,q in itertools.product(grid,grid):
                if audit(a,b,p,q)['is_nash']:
                    s=tuple(i for i,x in enumerate(p) if x);t=tuple(i for i,x in enumerate(q) if x);self.assertTrue(any(c['row_support']==s and c['column_support']==t for c in r['support_components']))
    def test_polytope_lower_dim(self):
        self.assertEqual(vertices([((1,1),1),((2,2),2)],[((-1,0),0),((0,-1),0)],2),[(0,1),(1,0)])
        self.assertEqual(vertices([((1,1),1),((1,1),2)],[],2),[])
    def test_invalid(self):
        for fn in [lambda:game([[1,2]],[[1]]),lambda:game(A,B,'audit_nash',p=[1,1],q=[1,0]),lambda:game(A,B,'correlated',objective='weighted',weights=[-1,1]),lambda:game(A,B,'correlated',objective='egalitarian',weights=[1,1]),lambda:rat(0.25),lambda:rat('1e9'),lambda:rat(True),lambda:obj([('x',1),('x',2)])]:
            with self.assertRaises(ValueError):fn()
    def test_cli(self):
        p=subprocess.run([sys.executable,'-B',str(P/'scripts'/'games.py'),str(P/'examples'/'matching-pennies.json')],capture_output=True,text=True);self.assertEqual(p.returncode,0,p.stderr);self.assertEqual(json.loads(p.stdout)['constant_sum_certificate']['row_value'],'0')
if __name__=='__main__':unittest.main()
