"""The same consumer assertions discriminate the fixture's bad and good builds."""
import unittest
from range_fixture import RangeService, replay


class FailureContract(unittest.TestCase):
    # The normal regression suite exercises the corrected version.
    faulty = False

    def service(self):
        return RangeService(faulty=self.faulty)

    def test_rejected_patch_preserves_state_and_follow_on(self):
        s = self.service()
        self.assertEqual(s.call('patch', {'upper': 5})[0], 200)
        before = s.call('read')
        self.assertEqual(s.call('patch', {'lower': 7}), (422, {'error': 'INVALID_RANGE'}))
        self.assertEqual(s.call('read'), before, 'REJECTION_MUTATED_STATE')
        self.assertEqual(s.call('patch', {'upper': 6}),
                         (200, {'lower': 0, 'upper': 6, 'label': 'draft'}))

    def test_status_only_is_an_inadequate_oracle(self):
        s = self.service()
        self.assertEqual(s.call('patch', {'upper': 5})[0], 200)
        self.assertEqual(s.call('patch', {'lower': 7}), (422, {'error': 'INVALID_RANGE'}))

    def test_valid_patch_keeps_unspecified_fields_and_zero(self):
        s = self.service()
        self.assertEqual(s.call('patch', {'lower': 0, 'label': ''}),
                         (200, {'lower': 0, 'upper': 10, 'label': ''}))
        self.assertEqual(s.call('patch', {'upper': 3}),
                         (200, {'lower': 0, 'upper': 3, 'label': ''}))

    def test_null_unknown_and_boolean_are_not_silent_updates(self):
        s = self.service(); before = s.call('read')
        for patch, code in [({'lower': None}, 422), ({'lower': True}, 422), ({'extra': 1}, 400)]:
            with self.subTest(patch=patch):
                self.assertEqual(s.call('patch', patch)[0], code)
                self.assertEqual(s.call('read'), before)

    def test_response_snapshot_is_not_mutable_state_alias(self):
        s = self.service(); response = s.call('read'); response[1]['upper'] = -1
        self.assertEqual(s.call('read')[1]['upper'], 10)

    def test_equal_bounds_are_valid(self):
        s = self.service()
        self.assertEqual(s.call('patch', {'lower': 5, 'upper': 5})[0], 200)
        self.assertEqual(s.call('read')[1], {'lower': 5, 'upper': 5, 'label': 'draft'})

class ContrastTests(unittest.TestCase):
    def test_frozen_rejection_assertion_fails_on_known_bad_version(self):
        bad = FailureContract('test_rejected_patch_preserves_state_and_follow_on')
        bad.faulty = True
        with self.assertRaisesRegex(AssertionError, 'REJECTION_MUTATED_STATE'):
            bad.test_rejected_patch_preserves_state_and_follow_on()
        good = FailureContract('test_rejected_patch_preserves_state_and_follow_on')
        good.faulty = False
        good.test_rejected_patch_preserves_state_and_follow_on()

    def test_follow_on_contract_has_same_error_but_distinct_success(self):
        events = [('patch', {'upper': 5}), ('patch', {'lower': 7}), ('patch', {'upper': 6})]
        good, bad = replay(events), replay(events, faulty=True)
        self.assertEqual(good[1], bad[1]); self.assertEqual(good[2][0], 200)
        self.assertEqual(bad[2][0], 422)

if __name__ == '__main__':
    unittest.main()
