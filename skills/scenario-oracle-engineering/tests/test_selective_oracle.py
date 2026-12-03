import copy, json, sys, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from selective_oracle import analyze
EX=json.loads((Path(__file__).resolve().parents[1]/'examples/joint-verdict.json').read_text())
class SelectiveOracle(unittest.TestCase):
    def test_joint_decoder(self):
        r=analyze(EX);self.assertEqual(r['status'],'OPTIMAL_IN_MODEL');self.assertEqual(r['selected'],['x','y']);self.assertEqual(r['certified_weight'],{'ACCEPT':2,'FAULT':2})
    def test_individual_failure_not_rejection(self):
        r=analyze(EX);self.assertIn({'pattern':['FAIL','FAIL'],'label':'ACCEPT'},r['decoder'])
    def test_ambiguity_witness(self):
        x=copy.deepcopy(EX);x['worlds'][3]['outcomes']={'x':'PASS','y':'PASS'};r=analyze(x);self.assertEqual(r['status'],'UNATTAINABLE_QUOTAS');self.assertTrue(r['ambiguities']);self.assertEqual(r['certified_weight']['ACCEPT'],1)
    def test_partial_certification(self):
        x=copy.deepcopy(EX);x['worlds'][3]['outcomes']={'x':'PASS','y':'PASS'};x['quotas']={'ACCEPT':1,'FAULT':1};r=analyze(x);self.assertEqual(r['status'],'OPTIMAL_IN_MODEL');self.assertEqual(r['selected'],['x','y']);self.assertTrue(r['ambiguities'])
    def test_empty_set_optimal(self):
        x=copy.deepcopy(EX);x['quotas']=dict.fromkeys(x['quotas'],0);self.assertEqual(analyze(x)['selected'],[])
    def test_missing_field_not_implicitly_unknown(self):
        x=copy.deepcopy(EX);del x['worlds'][0]['outcomes']['y'];self.assertRaises(ValueError,analyze,x)
