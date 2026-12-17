import copy
import json
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from regrade_local_pairs import assess,digest
BASE=Path(__file__).resolve().parents[1]
def seal(row):row['receipt_sha256']=digest({k:v for k,v in row.items() if k!='receipt_sha256'});return row
def fixture():
    c={'schema_version':1,'regime':'LOCAL_DEVELOPMENT','arms':{'direct':'a'*64,'candidate':'b'*64},'cases':[{'id':'one','family':'family','input_sha256':'1'*64,'opportunity':'same','grade':'REFERENCE_SET','expected':['x','y'],'protected':True},{'id':'two','family':'other','input_sha256':'2'*64,'opportunity':'same','grade':'EXACT_JSON','expected':True,'protected':False}]}
    rows=[seal({'case':x['id'],'arm':a,'input_sha256':x['input_sha256'],'revision':rev,'opportunity':x['opportunity'],'regime':c['regime'],'output':copy.deepcopy(x['expected']),'declared_grade':1}) for x in c['cases'] for a,rev in c['arms'].items()]
    return c,rows
class Regrade(unittest.TestCase):
    def test_bundled_synthetic_regrade(self):
        example = BASE / 'examples'
        contract = json.loads((example / 'synthetic-regrade-contract.json').read_text())
        rows = json.loads((example / 'synthetic-regrade-rows.json').read_text())
        pin = (example / 'synthetic-regrade-pin.txt').read_text().strip()
        result = assess(contract, rows, pin)
        self.assertEqual(
            (result['status'], result['complete_pairs'], result['direct_total_complete'], result['candidate_total_complete']),
            ('NO_OBSERVED_GAIN', 2, 2, 2),
        )
        self.assertFalse(result['causal_claim'])
    def test_equal(self):
        c,r=fixture();self.assertEqual(assess(c,r,digest(c))['status'],'NO_OBSERVED_GAIN')
    def test_rehashed_forged_grade(self):
        c,r=fixture();r[1]['output']=[];seal(r[1]);out=assess(c,r,digest(c));self.assertEqual(out['issues'][0]['status'],'INVALID_GRADE');self.assertEqual(out['complete_pairs'],1)
    def test_protected_regression_hidden_by_gain(self):
        c,r=fixture();r[1]['output']=[];r[1]['declared_grade']=0;seal(r[1]);r[2]['output']=False;r[2]['declared_grade']=0;seal(r[2]);out=assess(c,r,digest(c));self.assertEqual(out['status'],'PROTECTED_REGRESSION');self.assertEqual(out['direct_total_complete'],out['candidate_total_complete']);self.assertFalse(out['native_admission'])
    def test_missing_pair(self):
        c,r=fixture();out=assess(c,r[1:],digest(c));self.assertEqual(out['status'],'INCOMPLETE_OR_INVALID');self.assertIn('one',out['missing_pairs'])
    def test_context_and_opportunity(self):
        c,r=fixture();r[1]['input_sha256']='3'*64;r[3]['opportunity']='extra';seal(r[1]);seal(r[3]);self.assertEqual([x['status'] for x in assess(c,r,digest(c))['issues']],['INCOMPARABLE_RECEIPT']*2)
    def test_nonconfirmation(self):
        c,r=fixture();c['regime']='CONFIRMATION'
        with self.assertRaises(ValueError):assess(c,r,digest(c))
    def test_bad_pin_and_duplicate(self):
        c,r=fixture()
        with self.assertRaises(ValueError):assess(c,r,'0'*64)
        with self.assertRaises(ValueError):assess(c,[r[0],r[0]],digest(c))
    def test_exact_json_distinguishes_boolean_number(self):
        c,r=fixture();r[3]['output']=1;r[3]['declared_grade']=0;seal(r[3]);self.assertEqual(assess(c,r,digest(c))['status'],'LOCAL_REGRESSION')
    def test_order_independent_set_not_duplicate(self):
        c,r=fixture();r[1]['output']=['y','x'];seal(r[1]);self.assertEqual(assess(c,r,digest(c))['status'],'NO_OBSERVED_GAIN');r[1]['output']=['y','x','x'];seal(r[1]);self.assertEqual(assess(c,r,digest(c))['issues'][0]['status'],'INVALID_GRADE')
if __name__=='__main__':unittest.main()
