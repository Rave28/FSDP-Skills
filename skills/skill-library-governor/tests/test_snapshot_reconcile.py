import unittest,json,sys,copy
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R/'scripts'))
from snapshot_reconcile import evaluate
class TestSnapshot(unittest.TestCase):
 def setUp(self):self.c=json.loads((R/'assets/example_snapshot.json').read_text())
 def test_partial_unknown(self):self.assertEqual(evaluate(self.c)['status'],'UNKNOWN')
 def test_complete_match(self):self.c['coverage']='complete';self.assertEqual(evaluate(self.c)['status'],'MATCH')
 def test_qualified_partial(self):self.c['expected'][0]['require_unique_name']=False;self.assertEqual(evaluate(self.c)['status'],'MATCH')
 def test_missing(self):self.c['observed']=[];self.assertEqual(evaluate(self.c)['status'],'UNKNOWN');self.c['coverage']='complete';self.assertEqual(evaluate(self.c)['status'],'MISMATCH')
 def test_collision(self):x=copy.deepcopy(self.c['observed'][0]);x['origin']='other';self.c['observed'].append(x);self.assertEqual(evaluate(self.c)['status'],'MISMATCH')
 def test_hash_mismatch_partial(self):self.c['observed'][0]['manifest'][0]['sha256']='0'*64;self.c['observed'][0]['manifest_complete']=False;self.assertEqual(evaluate(self.c)['status'],'MISMATCH')
 def test_incomplete_missing(self):self.c['observed'][0]['manifest']=[];self.c['observed'][0]['manifest_complete']=False;self.assertEqual(evaluate(self.c)['status'],'UNKNOWN')
 def test_duplicate_record(self):self.c['observed'].append(copy.deepcopy(self.c['observed'][0]));self.assertRaises(ValueError,evaluate,self.c)
 def test_invalid_path(self):self.c['expected'][0]['manifest'][0]['path']='../SKILL.md';self.assertRaises(ValueError,evaluate,self.c)
