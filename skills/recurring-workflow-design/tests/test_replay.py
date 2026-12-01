import unittest,sys,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from replay import replay

def event(kind,rev='r1',key='w',**kw):return dict(key=key,revision=rev,event=kind,**kw)
def go(*events):return replay({'events':list(events)})
class TestReplay(unittest.TestCase):
 def test_example(self):
  r=replay(json.loads((ROOT/'examples/weekly-report.json').read_text()));self.assertEqual([x['disposition'] for x in r['events']],['ACCEPTED','ACCEPTED','ACCEPTED','REFUSED','ACCEPTED','ACCEPTED','ACCEPTED','REFUSED']);self.assertEqual(r['final']['weekly-report:2026-11-27']['attempts'],2)
 def test_duplicate_preparation(self):
  p=event('prepare',payload='a');r=go(p,p);self.assertEqual(r['events'][-1]['disposition'],'DUPLICATE')
 def test_changed_payload_not_duplicate(self):self.assertEqual(go(event('prepare',payload='a'),event('prepare',payload='b'))['events'][-1]['disposition'],'REFUSED')
 def test_unsafe_retry(self):self.assertEqual(go(event('prepare',payload='a'),event('attempt'),event('timeout'),event('attempt'))['final']['w']['state'],'UNCERTAIN')
 def test_declared_idempotency(self):self.assertEqual(go(event('prepare',payload='a',idempotency_verified=True),event('attempt'),event('timeout'),event('attempt'))['final']['w']['attempts'],2)
 def test_stale_receipt(self):
  r=go(event('prepare',payload='a'),event('revise','r2',payload='b'),event('observed_applied'));self.assertEqual(r['events'][-1]['disposition'],'REFUSED');self.assertEqual(r['final']['w']['revision'],'r2')
 def test_revision_after_timeout(self):self.assertEqual(go(event('prepare',payload='a'),event('attempt'),event('timeout'),event('revise','r2',payload='b'))['events'][-1]['disposition'],'REFUSED')
 def test_revision_after_absent(self):self.assertEqual(go(event('prepare',payload='a'),event('attempt'),event('observed_absent',quiescent=True),event('revise','r2',payload='b'))['final']['w']['revision'],'r2')
 def test_applied_immutable(self):self.assertEqual(go(event('prepare',payload='a'),event('attempt'),event('observed_applied'),event('revise','r2',payload='b'))['events'][-1]['disposition'],'REFUSED')
 def test_conflicting_receipt(self):self.assertEqual(go(event('prepare',payload='a'),event('attempt'),event('observed_applied'),event('observed_absent'))['final']['w']['state'],'APPLIED')
 def test_no_aba_revision(self):self.assertEqual(go(event('prepare',payload='a'),event('revise','r2',payload='b'),event('revise','r1',payload='a'))['events'][-1]['disposition'],'REFUSED')
 def test_absence_without_quiescence(self):
  r=go(event('prepare',payload='a'),event('attempt'),event('timeout'),event('observed_absent'),event('attempt'));self.assertEqual(r['final']['w']['state'],'UNCERTAIN');self.assertEqual(r['final']['w']['attempts'],1)
 def test_absence_after_settled(self):
  r=go(event('prepare',payload='a'),event('attempt'),event('timeout'),event('observed_absent',quiescent=True),event('attempt'));self.assertEqual(r['final']['w']['attempts'],2)
 def test_separate_keys(self):self.assertEqual(len(go(event('prepare',payload='a'),event('prepare',key='w2',payload='b'))['final']),2)
