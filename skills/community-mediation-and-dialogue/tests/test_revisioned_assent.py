import copy,json,sys,unittest
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R/'scripts'))
from revisioned_assent import run
D=json.loads((R/'examples/revisioned-dialogue.json').read_text())
def accept(p='access-role',v='v2',actor=None,e='A7',scope='pilot',decision='accept'):return dict(op='response',party=p,actor=actor or p,revision=v,scope=scope,decision=decision,evidence=e)
class Assent(unittest.TestCase):
 def test_prior_dissent_not_erased(self):
  r=run(D);self.assertEqual(r['status'],'UNRESOLVED');self.assertEqual(r['responses']['access-role'],'unknown');self.assertEqual(r['prior_dissent'][0]['revision'],'v1')
 def test_fresh_unanimity(self):
  d=copy.deepcopy(D);d['records'].append(accept());self.assertEqual(run(d)['status'],'PROVISIONALLY_ELIGIBLE_IN_MODEL')
 def test_old_accept_does_not_carry(self):
  d=copy.deepcopy(D);d['records'].append(accept(v='v1'));self.assertEqual(run(d)['responses']['access-role'],'unknown')
 def test_scope_mismatch(self):
  d=copy.deepcopy(D);d['records'].append(accept(scope='permanent'));self.assertEqual(run(d)['responses']['access-role'],'unknown')
 def test_delegation_missing(self):
  d=copy.deepcopy(D);d['records'].append(accept(actor='delegate'));self.assertEqual(run(d)['responses']['access-role'],'unknown')
 def test_delegation_exact(self):
  d=copy.deepcopy(D);d['delegations']=[dict(party='access-role',actor='delegate',revision='v2',scope='pilot',evidence='G1')];d['records'].append(accept(actor='delegate'));self.assertEqual(run(d)['status'],'PROVISIONALLY_ELIGIBLE_IN_MODEL')
 def test_delegate_cannot_override_dissent(self):
  d=copy.deepcopy(D);d['delegations']=[dict(party='access-role',actor='delegate',revision='v2',scope='pilot',evidence='G1')];d['records'] += [accept(decision='reject'),accept(actor='delegate',e='A8')];self.assertEqual(run(d)['status'],'NO_UNANIMOUS_ASSENT')
 def test_withdrawal(self):
  d=copy.deepcopy(D);d['records'] += [accept(decision='withdraw'),accept(e='A8')];self.assertEqual(run(d)['status'],'NO_UNANIMOUS_ASSENT')
 def test_revoked_delegate(self):
  d=copy.deepcopy(D);d['delegations']=[dict(party='access-role',actor='delegate',revision='v2',scope='pilot',evidence='G1')];d['records'] += [accept(actor='delegate'),dict(op='revoke',party='access-role',actor='access-role',revision='v2',scope='pilot',evidence='A8')];self.assertEqual(run(d)['responses']['access-role'],'unknown')
 def test_pending_authority(self):
  d=copy.deepcopy(D);d['records']=d['records'][:-1]+[accept()];self.assertEqual(run(d)['status'],'ASSENT_AUTHORITY_PENDING')
 def test_guard_beats_assent(self):
  d=copy.deepcopy(D);d['records'].append(accept());d['versions'][1]['guards']['appeal']='fail';self.assertEqual(run(d)['status'],'REJECT_PROTECTED_CONDITION')
 def test_denied_authority(self):
  d=copy.deepcopy(D);d['records'][-1]['decision']='deny';d['records'].append(accept());self.assertEqual(run(d)['status'],'AUTHORITY_DENIED')
 def test_duplicate_evidence(self):
  d=copy.deepcopy(D);d['records'].append(accept(e='A6'));self.assertRaises(ValueError,run,d)
 def test_missing_guard(self):
  d=copy.deepcopy(D);del d['versions'][1]['guards']['appeal'];self.assertRaises(ValueError,run,d)
 def test_unknown_voluntary_participation(self):
  d=copy.deepcopy(D);d['records'].append(accept());d['participation']['access-role']='unknown';self.assertEqual(run(d)['status'],'UNRESOLVED')
 def test_prior_withdrawal(self):
  d=copy.deepcopy(D);d['records'].extend([accept(v='v1',decision='withdraw'),accept(e='A8')]);self.assertEqual(run(d)['status'],'NO_UNANIMOUS_ASSENT')
 def test_unqualified_authority(self):
  d=copy.deepcopy(D);d['records'][-1]['actor']='desk-role';d['records'].append(accept());self.assertEqual(run(d)['status'],'ASSENT_AUTHORITY_PENDING')
 def test_authority_history_retained(self):
  d=copy.deepcopy(D);d['records'].append(dict(op='authority',actor='sponsor',revision='v2',scope='pilot',decision='deny',evidence='A7'));r=run(d);self.assertEqual([e['decision'] for e in r['authority_history']],['approve','deny'])
 def test_revocation_history_retained(self):
  d=copy.deepcopy(D);d['delegations']=[dict(party='access-role',actor='delegate',revision='v2',scope='pilot',evidence='G1')];d['records'].append(dict(op='revoke',party='access-role',actor='access-role',revision='v2',scope='pilot',evidence='A7'));self.assertEqual(run(d)['revocations'][0]['evidence'],'A7')
