"""Synthetic regression cases for resumed-action observations."""
import unittest
from test_action_binding import sample, evaluate, digest

class AttemptBindingTests(unittest.TestCase):
    def fresh(self):
        x = sample()
        x['attempt_id'] = 'resume-2'
        x['observation_binding'] = {'attempt_id': 'resume-2', 'current_digest': digest(x['current'])}
        return x
    def test_fresh(self):
        self.assertEqual(evaluate(self.fresh())['status'], 'READY_FOR_HOST_PREFLIGHT')
    def test_prior_attempt(self):
        x=self.fresh(); x['observation_binding']['attempt_id']='resume-1'
        self.assertIn('REFRESH_CURRENT_OBSERVATIONS', evaluate(x)['all_blockers'])
    def test_missing_binding(self):
        x=self.fresh(); del x['observation_binding']
        self.assertIn('REFRESH_CURRENT_OBSERVATIONS', evaluate(x)['all_blockers'])
    def test_wrong_action(self):
        x=self.fresh(); x['observation_binding']['current_digest']='0'*64
        self.assertIn('REFRESH_CURRENT_OBSERVATIONS', evaluate(x)['all_blockers'])
    def test_historical_effect_preserved(self):
        x=self.fresh(); x['observation_binding']['attempt_id']='resume-1'; x['effect_state']='applied'
        r=evaluate(x); self.assertEqual(r['status'],'ALREADY_APPLIED'); self.assertIn('REFRESH_CURRENT_OBSERVATIONS',r['all_blockers'])
    def test_uncertain_effect_preserved(self):
        x=self.fresh(); x['effect_state']='uncertain'
        self.assertEqual(evaluate(x)['status'],'RECONCILE_EFFECT')
    def test_revoked_approval(self):
        x=self.fresh(); x['approval']['status']='revoked'
        self.assertEqual(evaluate(x)['status'],'SPECIFIC_APPROVAL_REQUIRED')
    def test_binding_without_expected_attempt_rejected(self):
        x=self.fresh(); del x['attempt_id']
        with self.assertRaises(ValueError): evaluate(x)
    def test_invalid_attempt(self):
        x=self.fresh(); x['attempt_id']=' '
        with self.assertRaises(ValueError): evaluate(x)
    def test_no_execution_claim(self):
        self.assertEqual(evaluate(self.fresh())['execution'],'NOT_EXECUTED')
