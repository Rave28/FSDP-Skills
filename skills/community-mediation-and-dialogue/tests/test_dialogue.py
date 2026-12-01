import copy,json,sys,unittest
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R/'scripts'))
from dialogue import run
D=json.loads((R/'examples/shared-room.json').read_text())
class TestDialogue(unittest.TestCase):
 def test_outcomes(self): self.assertEqual([x['status'] for x in run(D)['options']],['REJECT_PROTECTED_CONDITION','NO_UNANIMOUS_ASSENT','EXPRESSED_ACCEPTABILITY_AUTHORITY_PENDING','PROVISIONALLY_ELIGIBLE_IN_DECLARED_MODEL'])
 def test_silence(self):
  d=copy.deepcopy(D);del d['options'][3]['responses'][D['parties'][0]];self.assertEqual(run(d)['options'][3]['status'],'UNRESOLVED')
 def test_withdrawal(self):
  d=copy.deepcopy(D);d['options'][3]['participation'][D['parties'][0]]='withdrawn';self.assertEqual(run(d)['options'][3]['status'],'NO_UNANIMOUS_ASSENT')
 def test_unknown_right(self):
  d=copy.deepcopy(D);d['options'][3]['guards'][D['protected_conditions'][0]]='unknown';self.assertEqual(run(d)['options'][3]['status'],'UNRESOLVED')
 def test_denied(self):
  d=copy.deepcopy(D);d['options'][3]['authority']='denied';self.assertEqual(run(d)['options'][3]['status'],'AUTHORITY_DENIED')
 def test_missing_exit(self):
  d=copy.deepcopy(D);d['options'][3]['exit']='';self.assertRaises(ValueError,run,d)
 def test_missing_guard(self):
  d=copy.deepcopy(D);del d['options'][3]['guards'][D['protected_conditions'][0]];self.assertRaises(ValueError,run,d)
