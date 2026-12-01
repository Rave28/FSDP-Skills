"""Synthetic two-step information test; not an agent benchmark."""
import unittest
from epistemic_diagnostics import stepping_stone_demo


class SteppingStoneTests(unittest.TestCase):
    def test_enabling_action_has_no_immediate_information(self):
        r = stepping_stone_demo()
        self.assertEqual(r['initial_information_bits']['build_instrument'], 0)

    def test_immediate_greedy_selects_existing_test(self):
        r = stepping_stone_demo()
        self.assertEqual(r['greedy_first_action'], 'existing_test')

    def test_equal_budget_information_gap(self):
        r = stepping_stone_demo()
        self.assertEqual(r['budget_units'], 2)
        self.assertEqual(r['plans']['repeat_existing_test']['cost_units'], 2)
        self.assertEqual(r['plans']['build_then_new_test']['cost_units'], 2)
        self.assertEqual(r['plans']['repeat_existing_test']['information_bits'], 1)
        self.assertEqual(r['plans']['build_then_new_test']['information_bits'], 2)

    def test_no_claim_of_skill_performance(self):
        self.assertFalse(stepping_stone_demo()['skill_performance_established'])


if __name__ == '__main__':
    unittest.main()
