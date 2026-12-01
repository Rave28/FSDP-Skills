import json
import tempfile
import unittest
from pathlib import Path

from frontier_audit import select_candidates, score_forecasts, ValidationError


class FrontierAuditTests(unittest.TestCase):
    def candidates(self):
        return [
            {'id': 'a1', 'topic': 'Acoustic map', 'domain': 'physics', 'track': 'anomaly', 'status': 'eligible'},
            {'id': 'a2', 'topic': 'Biological oscillators', 'domain': 'biology', 'track': 'random', 'status': 'eligible'},
            {'id': 'a3', 'topic': 'Topological archives', 'domain': 'math', 'track': 'bridge', 'status': 'eligible'},
            {'id': 'a4', 'topic': 'Reverse measurement', 'domain': 'engineering', 'track': 'inversion', 'status': 'eligible'},
            {'id': 'a5', 'topic': 'Dormant market', 'domain': 'business', 'track': 'random', 'status': 'eligible'},
            {'id': 'a6', 'topic': 'Unsafe evidence', 'domain': 'physics', 'track': 'anomaly', 'status': 'blocked'},
        ]

    def test_selection_seed_and_coverage(self):
        x = select_candidates(self.candidates(), seed=2026, limit=4)
        y = select_candidates(self.candidates(), seed=2026, limit=4)
        self.assertEqual(x, y)
        self.assertEqual(set(t['track'] for t in x), {'anomaly', 'random', 'bridge', 'inversion'})
        self.assertNotIn('a6', [t['id'] for t in x])

    def test_selection_no_repeat_and_eligible_only(self):
        records = self.candidates() + [
            {'id': 'a7', 'topic': 'Acoustic map', 'domain': 'physics', 'track': 'random', 'status': 'eligible'}
        ]
        x = select_candidates(records, seed=11, limit=5)
        self.assertEqual(len(set(t['topic'] for t in x)), len(x))
        self.assertTrue(all(t['status'] == 'eligible' for t in x))

    def test_selection_rejects_duplicate_ids_and_bad_track(self):
        with self.assertRaises(ValidationError):
            select_candidates(self.candidates() + [self.candidates()[0]], seed=1, limit=3)
        r = self.candidates()
        r[0]['track'] = 'imaginary'
        with self.assertRaises(ValidationError):
            select_candidates(r, seed=1, limit=3)

    def test_probability_scoring_resolved_and_open(self):
        f = [
            {'id':'f1','status':'resolved','issued_at':'2026-10-01','resolution_date':'2026-10-20','p':0.8,'baseline_p':0.5,'outcome':1,'criterion':'event occurs'},
            {'id':'f2','status':'resolved','issued_at':'2026-10-01','resolution_date':'2026-10-20','p':0.2,'baseline_p':0.5,'outcome':0,'criterion':'second event'},
            {'id':'f3','status':'open','issued_at':'2026-10-01','resolution_date':'2027-01-01','p':0.4,'baseline_p':0.5,'outcome':None,'criterion':'future event'},
        ]
        result = score_forecasts(f)
        self.assertEqual(result['resolved'], 2)
        self.assertEqual(result['open'], 1)
        self.assertAlmostEqual(result['brier_model'], 0.04)
        self.assertAlmostEqual(result['brier_baseline'], 0.25)
        self.assertAlmostEqual(result['delta_brier_vs_baseline'], -0.21)
        self.assertFalse(result['superiority_established'])

    def test_forecasts_reject_hindsight_and_fake_resolution(self):
        template={'id':'x','status':'resolved','issued_at':'2026-10-31','resolution_date':'2026-10-01','p':0.8,'baseline_p':0.5,'outcome':1,'criterion':'foo'}
        with self.assertRaises(ValidationError):
            score_forecasts([template])
        template['issued_at']='2026-09-01'
        template['status']='open'
        with self.assertRaises(ValidationError):
            score_forecasts([template])

    def test_forecasts_reject_invalid_probabilities_and_duplicate_ids(self):
        template={'id':'x','status':'resolved','issued_at':'2026-09-01','resolution_date':'2026-10-01','p':1.2,'baseline_p':0.5,'outcome':1,'criterion':'foo'}
        with self.assertRaises(ValidationError):
            score_forecasts([template])
        template['p']=0.8
        with self.assertRaises(ValidationError):
            score_forecasts([template, template])

    def test_future_resolutions_and_futuristic_issuance_are_rejected(self):
        from datetime import date
        f={'id':'x','status':'resolved','issued_at':'2026-10-20','resolution_date':'2027-02-01','p':0.7,'baseline_p':0.5,'outcome':1,'criterion':'future event'}
        with self.assertRaises(ValidationError):
            score_forecasts([f], as_of=date(2026,10,28))
        f.update({'issued_at':'2026-10-29','status':'open','outcome':None})
        with self.assertRaises(ValidationError):
            score_forecasts([f], as_of=date(2026,10,28))

    def test_open_only_is_unassessable(self):
        f={'id':'x','status':'open','issued_at':'2026-10-01','resolution_date':'2027-01-01','p':0.4,'baseline_p':0.5,'outcome':None,'criterion':'future event'}
        x=score_forecasts([f])
        self.assertIsNone(x['brier_model'])
        self.assertEqual(x['resolved'], 0)
        self.assertFalse(x['superiority_established'])


if __name__ == '__main__':
    unittest.main()
