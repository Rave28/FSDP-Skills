import hashlib,json,sys,tempfile,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from attempt_recovery import Journal, sha, observe_file

CONTRACT=sha(b'independent acceptance contract')
RAW=b'{"minimum":4}'
class AttemptTests(unittest.TestCase):
 def setUp(self):
  self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
  self.path=Path(self.temp.name);self.db=self.path/'journal.db';self.j=Journal(self.db);self.addCleanup(self.j.close)
  self.req={'slot':'report','revision':'r1','producer':'solver-v1','input_sha256':sha(b'input1'),'contract_sha256':CONTRACT,'pure_replay_safe':True}
  self.j.admit(self.req)
 def claim(self): return self.j.claim('report','r1')
 def capture(self,a=1,data=RAW):return self.j.capture('report','r1',a,data)
 def pub(self,a=1,contract=CONTRACT,validator=lambda raw:raw==RAW):return self.j.publish('report','r1',a,contract,validator)
 def test_duplicate_admission(self):self.assertEqual(self.j.admit(self.req),'DUPLICATE');self.assertEqual(self.claim(),1)
 def test_same_revision_conflict(self):
  with self.assertRaises(ValueError):self.j.admit(dict(self.req,input_sha256=sha(b'changed')))
 def test_input_type(self):
  with self.assertRaises(ValueError): self.j.admit(dict(self.req,revision='r2',pure_replay_safe=1),previous='r1')
 def test_duplicate_claim_not_dispatch(self):
  self.claim()
  with self.assertRaises(ValueError): self.claim()
 def test_unknown_attempt_capture(self):
  with self.assertRaises(ValueError): self.capture()
 def test_capture_duplicate_and_conflict(self):
  self.claim();self.assertEqual(self.capture(),'CAPTURED_CURRENT');self.assertEqual(self.capture(),'DUPLICATE')
  with self.assertRaises(ValueError): self.capture(data=b'other')
 def test_reopen_after_capture(self):
  self.claim();self.capture(); self.j.close(); self.j=Journal(self.db);self.addCleanup(self.j.close)
  self.assertIsNone(self.j.result('report','r1'));self.assertEqual(self.pub(),'PUBLISHED');self.assertEqual(self.j.result('report','r1'),RAW);self.assertEqual(len(self.j.snapshot()['attempts']),1)
 def test_capture_not_effect(self):
  self.claim();self.capture();self.pub();self.assertEqual(observe_file(self.path/'report.txt',sha(RAW),True)['status'],'ABSENT_QUIESCENT')
 def test_wrong_contract(self):
  self.claim();self.capture()
  with self.assertRaises(ValueError):self.pub(contract=sha(b'other contract'))
  self.assertIsNone(self.j.result('report','r1'))
 def test_semantic_reject(self):
  self.claim();self.capture();self.assertEqual(self.pub(validator=lambda _:False),'REJECTED_RESULT');self.assertIsNone(self.j.result('report','r1'))
 def test_validator_truthy_not_boolean(self):
  self.claim();self.capture();self.assertEqual(self.pub(validator=lambda _:1),'REJECTED_RESULT')
 def test_validator_exception_preserves_capture(self):
  self.claim();self.capture()
  def fail(_):raise RuntimeError('validation interrupted')
  with self.assertRaises(RuntimeError):self.pub(validator=fail)
  self.assertEqual(self.pub(),'PUBLISHED')
 def test_missing_raw_not_result(self):
  self.claim()
  with self.assertRaises(ValueError): self.pub()
 def test_unknown_retry_blocked(self):
  self.claim()
  with self.assertRaises(ValueError):self.j.retry_pure('report','r1',old_stopped=False,current_safe=True)
 def test_current_policy_change_blocks_retry(self):
  self.claim()
  with self.assertRaises(ValueError):self.j.retry_pure('report','r1',old_stopped=True,current_safe=False)
 def test_original_policy_blocks_retry(self):
  self.j.admit(dict(self.req,slot='not-safe',pure_replay_safe=False));self.j.claim('not-safe','r1')
  with self.assertRaises(ValueError):self.j.retry_pure('not-safe','r1',old_stopped=True,current_safe=True)
 def test_capture_prevents_retry(self):
  self.claim();self.capture()
  with self.assertRaises(ValueError):self.j.retry_pure('report','r1',old_stopped=True,current_safe=True)
 def test_late_attempt_is_evidence_only(self):
  self.claim();self.j.retry_pure('report','r1',old_stopped=True,current_safe=True);self.assertEqual(self.claim(),2)
  self.assertEqual(self.capture(),'CAPTURED_HISTORICAL')
  with self.assertRaises(ValueError): self.pub()
  self.capture(2);self.assertEqual(self.pub(2),'PUBLISHED');self.assertEqual(len(self.j.snapshot()['attempts']),2)
 def test_cancel_fences_late_capture(self):
  self.claim();self.j.cancel('report','r1');self.assertEqual(self.capture(),'CAPTURED_HISTORICAL')
  with self.assertRaises(ValueError):self.pub()
  with self.assertRaises(ValueError):self.j.retry_pure('report','r1',old_stopped=True,current_safe=True)
 def test_supersede_old_receipt_and_duplicate(self):
  self.claim();r2=dict(self.req,revision='r2',input_sha256=sha(b'changed'))
  self.j.admit(r2,previous='r1');self.assertEqual(self.j.admit(self.req),'DUPLICATE');self.assertEqual(self.capture(),'CAPTURED_HISTORICAL')
  with self.assertRaises(ValueError):self.pub()
  self.assertEqual(self.j.claim('report','r2'),1)
 def test_supersede_requires_expected_previous(self):
  with self.assertRaises(ValueError):self.j.admit(dict(self.req,revision='r2'))
 def test_historical_result_not_current(self):
  self.claim();self.capture();self.pub();self.j.admit(dict(self.req,revision='r2'),previous='r1')
  self.assertIsNone(self.j.result('report','r1'));self.assertEqual(self.j.result('report','r1',historical=True),RAW)
 def test_cancel_published_retains_history(self):
  self.claim();self.capture();self.pub();self.j.cancel('report','r1');self.assertIsNone(self.j.result('report','r1'));self.assertEqual(self.j.result('report','r1',historical=True),RAW)
 def test_validation_race(self):
  self.claim();self.capture()
  def cancel(_):
   with Journal(self.db) as j:j.cancel('report','r1')
   return True
  with self.assertRaises(ValueError):self.pub(validator=cancel)
 def test_repeat_publish_is_read_only(self):
  self.claim();self.capture();self.pub();self.assertEqual(self.pub(),'ALREADY_PUBLISHED')
 def test_absence_not_quiescence(self):self.assertEqual(observe_file(self.path/'missing',sha(RAW),False)['status'],'ABSENT_UNKNOWN')
 def test_wrong_report(self):
  p=self.path/'wrong';p.write_bytes(b'Saved.');self.assertEqual(observe_file(p,sha(RAW),True)['status'],'CONFLICT')
 def test_correct_report(self):
  p=self.path/'right';p.write_bytes(RAW);self.assertEqual(observe_file(p,sha(RAW),True)['status'],'MATCH')
 def test_invalid_pin(self):
  with self.assertRaises(ValueError):observe_file(self.path/'no','not-a-digest',True)
 def test_symlink_refused(self):
  p=self.path/'data';p.write_bytes(RAW);q=self.path/'link';q.symlink_to(p);self.assertEqual(observe_file(q,sha(RAW),True)['status'],'UNRESOLVED')
if __name__=='__main__':unittest.main()
