import unittest,sys,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from case_routes import evaluate
class TestRoutes(unittest.TestCase):
 def setUp(self):self.c=json.loads((ROOT/'examples/training-reimbursement.json').read_text())
 def test_missing_receipt(self):self.assertEqual(evaluate(self.c)['status'],'EVIDENCE_INCOMPLETE')
 def test_valid_alternative(self):self.c['evidence']['attestation']='SUPPORTED';self.assertEqual(evaluate(self.c)['status'],'DOSSIER_EVIDENCE_READY')
 def test_valid_and(self):self.c['evidence']['receipt']='SUPPORTED';self.assertTrue(evaluate(self.c)['groups'][-1]['ready'])
 def test_missing_identity(self):self.c['evidence']['identity']='MISSING';self.c['evidence']['receipt']='SUPPORTED';self.assertEqual(evaluate(self.c)['status'],'EVIDENCE_INCOMPLETE')
 def test_conflict(self):self.c['evidence']['receipt']='CONFLICTING';self.assertEqual(evaluate(self.c)['status'],'EVIDENCE_INCOMPLETE')
 def test_unknown(self):del self.c['evidence']['receipt'];self.assertEqual(evaluate(self.c)['groups'][-1]['alternatives'][0]['unresolved'][0]['status'],'UNVERIFIED')
 def test_not_applicable_not_ready(self):self.c['evidence']['receipt']='NOT_APPLICABLE';self.assertEqual(evaluate(self.c)['status'],'EVIDENCE_INCOMPLETE')
 def test_no_submission(self):self.c['evidence']['receipt']='SUPPORTED';self.assertEqual(evaluate(self.c)['submission'],'NOT_PERFORMED')
 def test_empty_routes_invalid(self):self.c['requirements'][0]['alternatives']=[[]];self.assertRaises(ValueError,evaluate,self.c)
 def test_bad_label(self):self.c['evidence']['receipt']='GOOD';self.assertRaises(ValueError,evaluate,self.c)
