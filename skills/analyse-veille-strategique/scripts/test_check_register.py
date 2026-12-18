import copy
import json
from pathlib import Path
import unittest
from check_register import check

FIXTURE = Path(__file__).resolve().parents[1] / 'assets' / 'example_register.json'

class RegisterTests(unittest.TestCase):
    def setUp(self):
        self.doc = json.loads(FIXTURE.read_text())
    def errors(self):
        return check(self.doc)['errors']
    def test_valid(self):
        self.assertEqual(self.errors(), [])
    def test_wrong_priority(self):
        self.doc['signals'][0]['priority'] = 20
        self.assertTrue(any('priority' in e for e in self.errors()))
    def test_partial_and_bool_rating(self):
        self.doc['signals'][0]['impact'] = True
        self.assertTrue(self.errors())
        self.doc['signals'][0]['impact'] = None
        self.assertTrue(self.errors())
    def test_unscored(self):
        self.doc['signals'][0].update(impact=None, urgency=None, priority=None)
        self.assertFalse(self.errors())
    def test_unknown_source(self):
        self.doc['signals'][0]['sources'] = ['missing']
        self.assertTrue(self.errors())
    def test_unknown_signal(self):
        self.doc['decisions'][0]['signals'] = ['missing']
        self.assertTrue(self.errors())
    def test_duplicate(self):
        self.doc['sources'].append(copy.deepcopy(self.doc['sources'][0]))
        self.assertTrue(self.errors())
    def test_synthetic_not_observed(self):
        self.doc['signals'][0].update(status='observed', evidence='strong')
        self.assertTrue(self.errors())
    def test_weak_commit(self):
        self.doc['decisions'][0]['action'] = 'commit'
        self.assertTrue(self.errors())
    def test_override_not_authority(self):
        self.doc['decisions'][0].update(action='commit', override_reason='Decision-owner rationale', status='executed', execution_evidence='Record')
        self.assertTrue(self.errors())
    def test_executed_without_evidence(self):
        self.doc['decisions'][0].update(status='executed', authorization='not_required')
        self.assertTrue(self.errors())
    def test_verified_needs_check(self):
        self.doc['decisions'][0].update(status='verified', authorization='not_required', execution_evidence='Run log')
        self.assertTrue(self.errors())
        self.doc['decisions'][0]['verification_evidence'] = 'Observed check'
        self.assertFalse(self.errors())
    def test_dates(self):
        self.doc['sources'][0].update(published='2026-12-05', retrieved='2026-12-04')
        self.assertTrue(self.errors())
        self.doc['sources'][0]['published'] = '2026-02-30'
        self.assertTrue(self.errors())
    def test_shared_origin(self):
        s = copy.deepcopy(self.doc['sources'][0]); s['id'] = 'S2'
        self.doc['sources'].append(s); self.doc['signals'][0]['sources'].append('S2')
        result = check(self.doc)
        self.assertFalse(result['errors'])
        self.assertTrue(result['warnings'])
    def test_malformed(self):
        for data in ([], {'sources': 4, 'signals': ['bad'], 'decisions': []}):
            self.assertTrue(check(data)['errors'])
        self.doc['signals'][0]['sources'] = [{}]
        self.doc['signals'][0]['evidence'] = []
        self.assertTrue(self.errors())

if __name__ == '__main__':
    unittest.main()
