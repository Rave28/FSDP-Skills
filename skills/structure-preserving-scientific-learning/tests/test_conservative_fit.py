import unittest,sys,json,random
from pathlib import Path
from fractions import Fraction as F
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from conservative_fit import run
from exact_io import serial,q,unique

def ex(n):return json.loads((ROOT/'examples'/f'{n}.json').read_text())
def cert(d,r):return {'mode':'verify','inputs':d['inputs'],'outputs':d['outputs'],'matrix':serial(r['matrix']),'column_multipliers':serial(r['column_multipliers'])}
class TestLearning(unittest.TestCase):
    def test_known_boundary_fit(self):
        d=ex('noisy-fit');r=run(d);self.assertEqual(r['matrix'],[[1,F(17,40)],[0,F(23,40)]]);self.assertEqual(r['training_sse']['constrained'],F(39,400));self.assertEqual(r['holdout_sse']['constrained'],F(1,80));self.assertFalse(r['unconstrained_admissible']);self.assertFalse(r['equality_only_admissible']);self.assertEqual(run(cert(d,r))['status'],'CERTIFICATE_VALID')
    def test_misspecified_law(self):
        d=ex('noisy-fit');d['holdout_inputs']=[[2,3],[4,1]];d['holdout_outputs']=[['18/5','19/10'],['26/5','3/10']];r=run(d);self.assertGreater(r['holdout_sse']['constrained'],r['holdout_sse']['unconstrained']);self.assertEqual(r['holdout_sse']['unconstrained'],0)
    def test_rank_deficient(self):self.assertEqual(run(ex('rank-deficient'))['status'],'DESIGN_RANK_DEFICIENT')
    def test_exact_map(self):
        d={'mode':'fit','inputs':[[1,0],[0,1],[3,2]],'outputs':[['1/2','1/2'],['1/4','3/4'],[2,3]]};r=run(d);self.assertEqual(r['matrix'],[[F(1,2),F(1,4)],[F(1,2),F(3,4)]]);self.assertEqual(r['training_sse']['constrained'],0);self.assertEqual(r['active_sets_tried'],0)
    def test_3state(self):
        d={'mode':'fit','inputs':[[1,0,0],[0,1,0],[0,0,1]],'outputs':[['6/5','-1/10','-1/10'],['1/2','1/2',0],[0,0,1]]};r=run(d);self.assertEqual(r['matrix'],[[1,F(1,2),0],[0,F(1,2),0],[0,0,1]]);self.assertEqual(run(cert(d,r))['status'],'CERTIFICATE_VALID')
    def test_certificate_tamper(self):
        d=ex('noisy-fit');r=run(d);c=cert(d,r);c['column_multipliers'][0]='0';self.assertEqual(run(c)['status'],'CERTIFICATE_INVALID')
    def test_rank_deficient_certificate(self):
        d={'mode':'verify','inputs':[[1,1]],'outputs':[[1,1]],'matrix':[[1,0],[0,1]],'column_multipliers':[0,0]};r=run(d);self.assertEqual(r['status'],'CERTIFICATE_VALID');self.assertFalse(r['unique_if_valid'])
    def test_rollout(self):
        r=run(ex('rollout'));self.assertEqual(r['induced_l1_operator_gap'],F(1,5));self.assertEqual(r['history'][-1]['l1_error'],F(72529,80000));self.assertEqual(r['history'][-1]['l1_upper_bound'],F(16,5));self.assertTrue(all(sum(h['prediction'])==4 for h in r['history']))
    def test_rollout_reject(self):
        d=ex('rollout');d['matrix'][0][0]=1;self.assertRaises(ValueError,run,d)
    def test_bad_data(self):
        d=ex('noisy-fit');d['inputs'][0][0]=-1;self.assertRaises(ValueError,run,d);d=ex('noisy-fit');del d['holdout_inputs'];self.assertRaises(ValueError,run,d)
    def test_generated_grid_baseline(self):
        rng=random.Random(44004)
        for _ in range(24):
            X=[[1,0],[0,1],[rng.randrange(1,5),rng.randrange(1,5)]];Y=[[str(F(rng.randrange(-2,15),10)) for _ in range(2)] for _ in X]
            d={'mode':'fit','inputs':X,'outputs':Y};r=run(d);self.assertEqual(run(cert(d,r))['status'],'CERTIFICATE_VALID')
            y=[[F(v) for v in row] for row in Y]
            # Independently enumerate a coarse feasible grid, whose optimum cannot beat exact global fit.
            best=min(sum((p*a+q*b-u)**2+((1-p)*a+(1-q)*b-v)**2 for (a,b),(u,v) in zip(X,y)) for p in [F(i,10) for i in range(11)] for q in [F(j,10) for j in range(11)])
            self.assertLessEqual(r['training_sse']['constrained'],best)
    def test_nonmixing(self):
        d={'mode':'compare','matrix':[[1,0],[0,1]],'reference':[[0,1],[1,0]],'initial':[1,0],'steps':3};r=run(d);self.assertEqual(r['history'][1]['l1_upper_bound'],2);self.assertEqual(r['history'][1]['l1_error'],2);self.assertEqual(r['history'][2]['l1_error'],0)
    def test_grammar(self):
        for x in [True,1.5,'1/0','x*y']:self.assertRaises(ValueError,q,x)
        self.assertRaises(ValueError,unique,[('a',0),('a',1)])
if __name__=='__main__':unittest.main()
