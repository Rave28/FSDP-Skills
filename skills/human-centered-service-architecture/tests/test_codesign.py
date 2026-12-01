import json,sys,unittest
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R/'scripts'))
from service import run
D=json.loads((R/'examples/codesign-shared.json').read_text())
class TestCodesign(unittest.TestCase):
 def test_independent_ledgers_overcommit(self):
  a=run({'stock':1,'slots':[1],'events':[D['events'][0]]}); b=run({'stock':1,'slots':[1],'events':[D['events'][2]]});self.assertEqual(a['final']['used_slots'][0]+b['final']['used_slots'][0],2)
 def test_shared_handoff(self):
  r=run(D);self.assertEqual([x['reply']['status'] for x in r['trace']],['HELD','HELD','WAITING','CANCELLED','HELD','COLLECTED']); self.assertTrue(all(x['after']['used_slots'][0]<=1 for x in r['trace']))
 def test_retry_same_identity(self): self.assertEqual(len(run(D)['trace'][1]['after']['records']),1)
