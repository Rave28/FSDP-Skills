import copy
import itertools
import json
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'scripts'))
from challenger import analyze


def fixture():
    return {
        'claim_id': 'calibration', 'scope': 'finite integer sensor model',
        'premise': 'zero_bias', 'relaxable': ['zero_bias'],
        'required': ['zero_bias', 'law'], 'observed': {'y': 5}, 'asserted_target': 5,
        'worlds': [
            {'id': 'A', 'premises': {'zero_bias': True, 'law': True}, 'observations': {'y': 5}, 'target': 5},
            {'id': 'B', 'premises': {'zero_bias': False, 'law': True}, 'observations': {'y': 5}, 'target': 4},
            {'id': 'C', 'premises': {'zero_bias': False, 'law': True}, 'observations': {'y': 5}, 'target': 3},
        ],
        'checks': [{'id': 'solver1', 'status': 'OBSERVED_SHARED', 'source': 'spec-a'},
                   {'id': 'solver2', 'status': 'OBSERVED_SHARED', 'source': 'spec-b'}],
        'protocols': [
            {'id': 'repeat', 'outcomes': {'A': [5], 'B': [5], 'C': [5]}},
            {'id': 'zero-test', 'outcomes': {'A': [0], 'B': [1], 'C': [1]}},
            {'id': 'reference', 'outcomes': {'A': [0], 'B': [1], 'C': [2]}},
        ]}


class ChallengeTests(unittest.TestCase):
    def test_relaxation_not_refutation(self):
        r = analyze(fixture())
        self.assertEqual(r['baseline'], 'NO_COUNTEREXAMPLE_IN_LISTED_WORLDS')
        self.assertEqual(r['challenge'], 'ROBUSTNESS_BOUNDARY_WITNESS')
        self.assertEqual(r['cross_scope_pairs'], [['A', 'B'], ['A', 'C']])
    def test_in_scope_counterexample(self):
        x = fixture(); x['worlds'][1]['premises']['zero_bias'] = True
        r = analyze(x)
        self.assertEqual(r['baseline'], 'IN_SCOPE_COUNTEREXAMPLE')
        self.assertEqual(r['baseline_counterexamples'], ['B'])
    def test_original_inconsistent_not_vacuous_success(self):
        x = fixture(); x['worlds'] = x['worlds'][1:]; x['protocols'] = []
        self.assertEqual(analyze(x)['baseline'], 'NO_LISTED_BASELINE_WORLD')
    def test_nontransitive_alternative_targets(self):
        r = analyze(fixture()); p = {p['id']: p for p in r['protocols']}
        self.assertTrue(p['zero-test']['separates_cross_scope'])
        self.assertFalse(p['zero-test']['identifies_target'])
        self.assertTrue(p['reference']['identifies_target'])
        self.assertEqual(p['repeat']['separated_pairs'], [])
    def test_missing_outcome_not_disjoint(self):
        x = fixture(); del x['protocols'][2]['outcomes']['C']
        p = analyze(x)['protocols'][2]
        self.assertFalse(p['identifies_target']); self.assertIn(['A','C'], p['unknown_pairs'])
    def test_overlap_not_separation(self):
        x = fixture(); x['protocols'][2]['outcomes']['B'] = [0,1]
        self.assertIn(['A','B'], analyze(x)['protocols'][2]['overlap_pairs'])
    def test_preserve_other_assumptions(self):
        x = fixture(); x['worlds'][1]['premises']['law'] = False
        self.assertEqual(analyze(x)['excluded_worlds']['B'], 'OTHER_REQUIRED_PREMISE_FALSE')
    def test_observation_mismatch(self):
        x = fixture(); x['worlds'][1]['observations']['y'] = 6
        self.assertEqual(analyze(x)['excluded_worlds']['B'], 'OBSERVATION_MISMATCH')
    def test_no_relaxation_authorized_in_model(self):
        x = fixture(); x['relaxable'] = []
        with self.assertRaises(ValueError): analyze(x)
    def test_reported_dependency_not_observed(self):
        x = fixture(); x['checks'][1]['status'] = 'PLAUSIBLE_SHARED'
        self.assertEqual(analyze(x)['dependence'], 'PLAUSIBLE_SHARED')
    def test_unknown_dependency(self):
        x = fixture(); x['checks'][1]['status'] = 'UNKNOWN'
        self.assertEqual(analyze(x)['dependence'], 'INDEPENDENCE_UNRESOLVED')
    def test_same_target_no_vacuous_discriminator(self):
        x = fixture(); x['worlds'][1]['target'] = x['worlds'][2]['target'] = 5
        r = analyze(x); self.assertEqual(r['challenge'], 'NO_LISTED_BOUNDARY_WITNESS')
        self.assertIsNone(r['protocols'][2]['identifies_target'])
    def test_strict_boolean_not_integer(self):
        x = fixture(); x['worlds'][1]['premises']['law'] = 1
        with self.assertRaises(ValueError): analyze(x)
    def test_typed_target_identity(self):
        x = fixture(); x['asserted_target'] = 1; x['worlds'][0]['target'] = True
        self.assertEqual(analyze(x)['baseline_counterexamples'], ['A'])
    def test_duplicate_world_id(self):
        x = fixture(); x['worlds'][1]['id'] = 'A'
        with self.assertRaises(ValueError): analyze(x)
    def test_incomplete_premise_assignment(self):
        x = fixture(); del x['worlds'][1]['premises']['law']
        with self.assertRaises(ValueError): analyze(x)
    def test_empty_outcome_rejected(self):
        x = fixture(); x['protocols'][0]['outcomes']['A'] = []
        with self.assertRaises(ValueError): analyze(x)
    def test_unknown_world_rejected(self):
        x = fixture(); x['protocols'][0]['outcomes']['Z'] = [1]
        with self.assertRaises(ValueError): analyze(x)
    def test_immutable_result(self):
        x = fixture(); old = copy.deepcopy(x); r = analyze(x)
        self.assertEqual(x, old); x['worlds'][0]['target'] = 0
        self.assertEqual(r['asserted_target'], 5)
    def test_no_physical_or_replication_claim(self):
        r = analyze(fixture()); self.assertEqual(r['execution'], 'FINITE_MODEL_CHECK_ONLY')
    def test_exhaustive_noisy_outcome_oracle(self):
        # 4 nonempty subsets of {0,1,2} including overlapping cases; 64 cases.
        choices = [[0], [1], [0,1], [2]]
        for a,b,c in itertools.product(choices, repeat=3):
            x = fixture(); x['protocols'] = [{'id':'p','outcomes':dict(zip('ABC',[a,b,c]))}]
            p = analyze(x)['protocols'][0]
            expected = [[i,j] for (i,u),(j,v) in itertools.combinations(zip('ABC',[a,b,c]),2) if not any(s==t for s in u for t in v)]
            self.assertEqual(p['separated_pairs'], expected)
            self.assertEqual(p['identifies_target'], len(expected)==3)
    def test_missing_observed_field_rejected(self):
        x = fixture(); x['worlds'][1]['observations'] = {}
        with self.assertRaises(ValueError): analyze(x)
    def test_case_binding_changes_on_model_revision(self):
        x = fixture(); old = analyze(x)['case_sha256']
        x['worlds'][1]['target'] = 2
        self.assertNotEqual(old, analyze(x)['case_sha256'])
    def test_case_binding_is_canonical_for_mapping_order(self):
        x = fixture()
        self.assertEqual(analyze(x)['case_sha256'], analyze(dict(reversed(list(x.items()))))['case_sha256'])
    def test_case_binding_changes_on_receiver_scope(self):
        x = fixture(); old = analyze(x)['case_sha256']; x['scope'] += ' revised'
        self.assertNotEqual(old, analyze(x)['case_sha256'])
    def test_joint_protocol_not_fabricated(self):
        x = fixture(); x['protocols'] = x['protocols'][:2]
        self.assertFalse(any(p['identifies_target'] for p in analyze(x)['protocols']))


if __name__ == '__main__': unittest.main()
