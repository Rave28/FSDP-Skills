import unittest,sys,json,copy,random
from pathlib import Path
from fractions import Fraction as F
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from demography import run,growth,closure
from exact_io import q,unique

def ex(n):return json.loads((ROOT/'examples'/f'{n}.json').read_text())
class TestDemography(unittest.TestCase):
    def test_ambiguity(self):
        r=run(ex('cohort-ambiguity'));self.assertEqual(r['target_interval'],[0,18]);self.assertEqual(r['rowspace_sufficient_menu'],['cohort-adult']);self.assertFalse(r['target_identified']);self.assertIn('ABOVE_ONE',r['spectral_threshold_vertex_witnesses']);self.assertIn('BELOW_ONE',r['spectral_threshold_vertex_witnesses'])
        for x in [r['target_min_witness'],r['target_max_witness']]:
            a,f,m,s=x;self.assertEqual(10*(a+f),13);self.assertEqual(10*(m+s),9);self.assertLessEqual(a+m,1);self.assertLessEqual(s,1)
    def test_resolved(self):
        r=run(ex('cohort-resolved'));self.assertEqual(r['target_interval'],[2,2]);self.assertEqual(r['target_min_witness'],(F(1,5),F(11,10),F(1,10),F(4,5)));self.assertTrue(r['target_identified'])
    def test_inconsistent(self):
        d=ex('cohort-resolved');d['observations'].append({'initial':[10,10],'channel':'total','value':99});self.assertEqual(run(d)['status'],'INCONSISTENT_CENSUS_EQUALITIES')
    def test_infeasible_rates(self):
        d=ex('cohort-resolved');d['fertility_max']=1;self.assertEqual(run(d)['status'],'NO_ADMISSIBLE_VITAL_RATES')
    def test_boundary_identification(self):
        d={'mode':'census','fertility_max':0,'observations':[],'target':[0,1,0,0],'menu':[{'id':'total','initial':[0,1],'channel':'juvenile'}]};r=run(d);self.assertTrue(r['target_identified']);self.assertEqual(r['target_interval'],[0,0]);self.assertEqual(r['rowspace_sufficient_menu'],['total'])
    def test_total_closure(self):
        self.assertTrue(closure([[F(1,2),F(1,4)],[F(1,4),F(1,2)]]));self.assertFalse(closure([[0,1],[0,1]]))
    def test_ordered_projection(self):
        d=ex('seasonal');r=run(d);self.assertEqual(r['period_map'],[[F(21,100),F(32,25)],[F(11,100),F(39,50)]]);self.assertEqual(r['cycle_totals'][1],F(119,5));self.assertEqual(r['period_perron_vs_one'],'BELOW_ONE');self.assertGreater(r['cycle_totals'][1],r['cycle_totals'][0]);d['vital_rates'].reverse();self.assertNotEqual(run(d)['cycle_states'][1],r['cycle_states'][1])
    def test_reducible(self):
        self.assertEqual(growth([[0,2],[0,1]]),'EQUAL_ONE');self.assertEqual(growth([[0,2],[2,0]]),'ABOVE_ONE');self.assertEqual(growth([[2,0],[0,2]]),'ABOVE_ONE');self.assertEqual(growth([[F(1,2),0],[1,F(1,3)]]),'BELOW_ONE')
    def test_vital_budget(self):
        d=ex('seasonal');d['vital_rates'][0]=['3/4',2,'1/2','3/4'];self.assertRaises(ValueError,run,d)
    def test_coexistence(self):
        r=run(ex('plant-competition'));self.assertEqual(r['positive_coexistence'],[F(2,3)]*2);self.assertEqual(r['jacobian_determinant'],F(4,3));self.assertEqual(r['local_coexistence_stability'],'LOCALLY_ASYMPTOTICALLY_STABLE')
    def test_saddle(self):
        r=run({'mode':'competition','intrinsic':[2,2],'competition':[[1,2],[2,1]]});self.assertEqual(r['positive_coexistence'],[F(2,3)]*2);self.assertEqual(r['local_coexistence_stability'],'SADDLE')
    def test_degenerate(self):
        r=run({'mode':'competition','intrinsic':[1,1],'competition':[[1,1],[1,1]]});self.assertIsNone(r['positive_coexistence']);self.assertEqual(r['degenerate_equilibrium_lines'],'CONSISTENT');self.assertEqual(r['boundary_threshold'],'DEGENERATE_ZERO_LINEAR_GROWTH')
    def test_generated_full_rank_censuses(self):
        rng=random.Random(42004)
        for _ in range(60):
            a=rng.randrange(11);m=rng.randrange(11-a);f=rng.randrange(21);s=rng.randrange(11)
            d={'mode':'census','fertility_max':2,'target':[1,2,3,4],'observations':[{'initial':[10,0],'channel':'juvenile','value':a},{'initial':[10,0],'channel':'adult','value':m},{'initial':[0,10],'channel':'juvenile','value':f},{'initial':[0,10],'channel':'adult','value':s}]}
            r=run(d);v=tuple(F(z,10) for z in [a,f,m,s]);self.assertEqual(r['target_min_witness'],v);self.assertEqual(r['target_max_witness'],v)
    def test_strict_grammar(self):
        for x in [True,1.0,'1+2','1/0']:
            self.assertRaises(ValueError,q,x)
        self.assertRaises(ValueError,unique,[('a',1),('a',2)])
if __name__=='__main__':unittest.main()
