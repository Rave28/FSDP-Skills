import copy,json,sys,unittest
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R/'scripts'))
from handoffs import run
D=json.loads((R/'examples/role-handoffs.json').read_text())
class Handoffs(unittest.TestCase):
 def prefix(self,n):
  d=copy.deepcopy(D);d['events']=d['events'][:n];return d
 def test_offer_not_transfer(self):self.assertEqual(run(self.prefix(1))['cases']['A']['owner'],'desk')
 def test_accept_transfers(self):self.assertEqual(run(self.prefix(2))['cases']['A']['owner'],'specialist')
 def test_capacity_retains_owner(self):
  r=run(self.prefix(4));self.assertEqual(r['trace'][-1]['status'],'WAIT_CAPACITY');self.assertEqual(r['cases']['B']['owner'],'desk')
 def test_decline_retains_owner(self):self.assertEqual(run(self.prefix(5))['cases']['B']['owner'],'desk')
 def test_alternative_channel(self):self.assertEqual(run(self.prefix(7))['cases']['B']['channel'],'desk')
 def test_complete(self):self.assertTrue(all(c['status']=='COMPLETED_IN_MODEL' for c in run(D)['cases'].values()))
 def test_forbidden_fields(self):
  d=self.prefix(1);d['events'][0]['fields'].append('access');self.assertEqual(run(d)['trace'][-1]['status'],'NOT_ADMITTED_FIELDS')
 def test_missing_required(self):
  d=self.prefix(1);d['events'][0]['fields']=['need'];self.assertEqual(run(d)['trace'][-1]['status'],'WAIT_CONTEXT')
 def test_inaccessible_channel(self):
  d=self.prefix(1);d['cases'][0]['channels']=['desk'];d['cases'][0]['channel']='desk';self.assertEqual(run(d)['trace'][-1]['status'],'CHANNEL_UNAVAILABLE')
 def test_stale_revision(self):
  d=self.prefix(2);d['events'].insert(1,dict(op='revise',actor='desk',case='A',revision='r2',fields=['need','reference']));r=run(d);self.assertEqual(r['trace'][-1]['status'],'STALE_TRANSFER');self.assertEqual(r['cases']['A']['owner'],'desk')
 def test_wrong_receiver(self):
  d=self.prefix(2);d['events'][1]['actor']='appeal';self.assertEqual(run(d)['trace'][-1]['status'],'NOT_ADMITTED_ACTOR')
 def test_false_outcome(self):
  d=self.prefix(2);d['events'].append(dict(op='verify',actor='observer',case='A',owner='specialist',revision='r1',epoch=1,target_met=False,evidence='E9'));self.assertEqual(run(d)['cases']['A']['status'],'OPEN')
 def test_wrong_outcome_owner(self):
  d=self.prefix(2);d['events'].append(dict(op='verify',actor='observer',case='A',owner='desk',revision='r1',epoch=1,target_met=True,evidence='E9'));self.assertEqual(run(d)['cases']['A']['status'],'OPEN')
 def test_duplicate_event(self):
  d=self.prefix(2);d['events'].append(d['events'][-1]);self.assertEqual(run(d)['trace'][-1]['status'],'DUPLICATE_EVIDENCE')
 def test_invalid_capacity(self):
  d=self.prefix(0);d['roles']['desk']['capacity']=1;self.assertRaises(ValueError,run,d)
 def test_case_permission_separate(self):
  d=self.prefix(1);d['cases'][0]['disclosure']['specialist']=['need'];self.assertEqual(run(d)['trace'][-1]['status'],'NOT_ADMITTED_FIELDS')
 def test_stale_assignment(self):
  d=self.prefix(2);d['events'].append(dict(op='verify',actor='observer',case='A',owner='specialist',revision='r1',epoch=0,target_met=True,evidence='E9'));self.assertEqual(run(d)['cases']['A']['status'],'OPEN')
 def test_revision_reuse(self):
  d=self.prefix(1);d['events'].extend([dict(op='revise',actor='desk',case='A',revision='r2',fields=['need']),dict(op='revise',actor='desk',case='A',revision='r1',fields=['need'])]);self.assertRaises(ValueError,run,d)
 def test_owner_cannot_verify(self):
  d=self.prefix(0);d['cases'][0]['verifier']='desk';self.assertRaises(ValueError,run,d)
 def test_receiver_cannot_forward_unseen_field(self):
  d=self.prefix(2);d['roles']['appeal']['allowed'].append('access');d['cases'][0]['disclosure']['appeal'].append('access')
  d['events'].append(dict(op='offer',actor='specialist',case='A',transfer='T9',receiver='appeal',revision='r1',channel='desk',fields=['need','access']))
  self.assertEqual(run(d)['trace'][-1]['status'],'NOT_ADMITTED_FIELDS')
