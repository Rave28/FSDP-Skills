import unittest,sys,json,copy,random
from pathlib import Path
from fractions import Fraction as F
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from compartment_transport import run,trace,model,dot
from exact_io import q,unique

def ex(n):return json.loads((ROOT/'examples'/f'{n}.json').read_text())
class TestTransport(unittest.TestCase):
    def test_ledger(self):
        r=run(ex('compartment-ledger'));self.assertEqual(r['water']['exports'],[0,5,F(7,4)]);self.assertEqual(r['material']['exports'],[0,1,F(1,2)]);self.assertEqual(r['flow_weighted_export_concentration'],F(2,9));self.assertEqual(r['export_concentrations'],[None,F(1,5),F(2,7)]);self.assertNotEqual(r['flow_weighted_export_concentration'],F(17,70));self.assertEqual(r['water']['conservation_residuals'],[0]*3)
    def test_alias(self):
        r=run(ex('compartment-ambiguity'));self.assertEqual(r['status'],'NONIDENTIFIED_WITH_NONNEGATIVE_WITNESSES');self.assertEqual(sorted(r['rival_targets']),[F(1,2),F(3,2)]);self.assertEqual(r['observation_values'],[4])
        for x,t in zip(r['rival_sources'],r['rival_targets']):self.assertEqual(dot(r['response_rows'][0],x),4);self.assertEqual(dot(r['target_row'],x),t);self.assertTrue(all(v>=0 for v in x))
    def test_decoder(self):
        r=run(ex('compartment-resolved'));self.assertEqual(r['decoder'],[1,F(-3,2)]);self.assertEqual(r['target_value'],1)
    def test_unknown_initial(self):
        d=ex('compartment-resolved');d['sources'][0]['step']=-1;self.assertEqual(run(d)['status'],'IDENTIFIED_LINEAR_TARGET')
    def test_no_observations(self):
        d=ex('compartment-ambiguity');d['observations']=[];self.assertEqual(run(d)['status'],'NONIDENTIFIED_WITH_NONNEGATIVE_WITNESSES');d['target']={'kind':'loss','step':0};r=run(d);self.assertEqual(r['target_value'],0);self.assertEqual(r['decoder'],[])
    def test_redundant_observations(self):
        d=ex('compartment-resolved');d['observations'].append(d['observations'][0]);self.assertEqual(run(d)['target_value'],1)
    def test_mismatched_observed(self):
        d=ex('compartment-resolved');d['observed']=[4,1];self.assertRaises(ValueError,run,d);d['observed']=[4,2];self.assertEqual(run(d)['observation_status'],'SUPPLIED_EXACT_VALUES')
    def test_bad_balance(self):
        d=ex('compartment-ledger');d['export']=[0,1];self.assertRaises(ValueError,run,d)
    def test_dry_material(self):
        d=ex('compartment-ledger');d['initial_material']=[1,0];self.assertRaises(ValueError,run,d)
    def test_zero_outlet(self):
        d=ex('compartment-ledger');d['retention']=[[1,0],[0,1]];d['export']=[0,0];r=run(d);self.assertEqual(r['export_concentrations'],[None]*3);self.assertIsNone(r['flow_weighted_export_concentration'])
    def test_boundary_nominal_rejected(self):
        d=ex('compartment-ambiguity');d['nominal']=[4,0];self.assertRaises(ValueError,run,d)
    def test_duplicate_pulses(self):
        d=ex('compartment-ambiguity');d['sources'][1]=d['sources'][0];self.assertRaises(ValueError,run,d)
    def test_generated_mass_balance(self):
        rng=random.Random(41004)
        for _ in range(100):
            columns=[]
            for j in range(3):
                c=[rng.randrange(1,12) for _ in range(5)];columns.append([F(v,sum(c)) for v in c])
            R=[[str(columns[j][i]) for j in range(3)] for i in range(3)]
            e=[str(c[3]) for c in columns];l=[str(c[4]) for c in columns]
            w0=[rng.randrange(1,10) for _ in range(3)];u=[[rng.randrange(5) for _ in range(3)] for _ in range(5)]
            d={'mode':'ledger','retention':R,'export':e,'loss':l,'initial_water':w0,'initial_material':w0,'water_inputs':u,'material_inputs':u};r=run(d)
            for key in ['water','material']:self.assertEqual(r[key]['conservation_residuals'],[0]*5);self.assertTrue(all(z>=0 for x in r[key]['stocks'] for z in x))
            self.assertEqual(r['flow_weighted_export_concentration'],1)
    def test_grammar(self):
        for x in [True,1.5,'1/0','x*y']:self.assertRaises(ValueError,q,x)
        self.assertRaises(ValueError,unique,[('a',0),('a',1)])
if __name__=='__main__':unittest.main()
