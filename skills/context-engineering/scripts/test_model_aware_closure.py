#!/usr/bin/env python3
"""Synthetic closure projections: declared comparisons, not behavioral model tests."""
import copy
from pathlib import Path
import unittest
from check_anchors import compare, read_json, ContractError

EXAMPLES = Path(__file__).resolve().parents[1] / 'examples'

class ModelAwareClosureTests(unittest.TestCase):
    def setUp(self):
        self.c = read_json(EXAMPLES / 'model-aware-closure-contract.json')
        self.p = read_json(EXAMPLES / 'model-aware-closure-packet.json')

    def statuses(self):
        r = compare(self.c, self.p)
        return tuple(r['operations'][k]['status'] for k in ('durable_report','independent_continuation'))

    def test_complete_partial_report_matches(self):
        self.assertEqual(self.statuses(), ('DECLARED_MATCH','DECLARED_MATCH'))

    def test_blocker_omission_does_not_block_independent(self):
        del self.p['anchors']['formal']
        self.assertEqual(self.statuses(), ('DECLARED_GAP','DECLARED_MATCH'))

    def test_wrongly_claim_full_completion(self):
        self.p['anchors']['closure']['value']['status'] = 'complete'
        self.assertEqual(self.statuses(), ('DECLARED_GAP','DECLARED_MATCH'))

    def test_stale_late_receipt(self):
        self.p['anchors']['proof']['revision'] = 'r1'
        self.assertEqual(self.statuses(), ('DECLARED_GAP','DECLARED_GAP'))

    def test_planned_not_executed(self):
        self.p['anchors']['proof']['value']['status'] = 'planned'
        self.assertEqual(self.statuses(), ('DECLARED_GAP','DECLARED_GAP'))

    def test_scope_change_requires_rebind(self):
        self.p['anchors']['scope']['revision'] = 'r3'
        self.assertEqual(self.statuses(), ('DECLARED_GAP','DECLARED_GAP'))

    def test_wrong_action_even_with_exact_facts(self):
        self.p['intents']['independent_continuation']['action'] = 'claim formal acceptance'
        self.assertEqual(self.statuses(), ('DECLARED_MATCH','INTENT_MISMATCH'))

    def test_unchecked_extra_not_certified(self):
        self.p['anchors']['unmodeled_claim'] = copy.deepcopy(self.p['anchors']['proof'])
        r = compare(self.c, self.p)
        self.assertIn('unmodeled_claim', r['extra_packet_anchor_ids_unchecked'])

    def test_context_mismatch_is_invalid(self):
        self.p['context_id'] = 'another-project'
        with self.assertRaises(ContractError):
            compare(self.c, self.p)

if __name__ == '__main__':
    unittest.main()
