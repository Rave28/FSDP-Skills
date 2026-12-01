"""Fresh public finite-model witnesses. Not a historical 3LM or FSDP evaluation."""
import hashlib
import itertools
import unittest
from pathlib import Path


WORLDS = tuple(itertools.product((0, 1), repeat=2))


def identify(worlds, query):
    if not worlds:
        return 'INCONSISTENT_DATA', set()
    values = {query(w) for w in worlds}
    return ('IDENTIFIED' if len(values) == 1 else 'AMBIGUOUS'), values


class SemanticContractTests(unittest.TestCase):
    def test_general_query_implies_structure_is_false(self):
        compatible = [w for w in WORLDS if w[0] == 1]
        self.assertEqual(identify(compatible, lambda w: w[0]), ('IDENTIFIED', {1}))
        self.assertEqual(identify(compatible, lambda w: w)[0], 'AMBIGUOUS')

    def test_restricted_separating_query_family(self):
        compatible = [w for w in WORLDS if w == (1, 0)]
        for k in range(2):
            self.assertEqual(identify(compatible, lambda w: w[k])[0], 'IDENTIFIED')
        self.assertEqual(identify(compatible, lambda w: w), ('IDENTIFIED', {(1, 0)}))

    def test_separation_criterion_exact_finite_enumeration(self):
        # The mathematical proof is in the note. Here verify the implementation
        # of the characterization on every binary law/query map over 3 worlds.
        h = (0, 1, 2)
        maps = tuple(itertools.product((0, 1), repeat=len(h)))
        subsets = [c for k in range(1, len(h) + 1) for c in itertools.combinations(h, k)]
        checked = 0
        for law, q1, q2 in itertools.product(maps, repeat=3):
            sep = all((q1[w], q2[w]) != (q1[v], q2[v]) or law[w] == law[v]
                      for w, v in itertools.product(h, repeat=2))
            universal = True
            for c in subsets:
                all_queries = len({q1[w] for w in c}) == len({q2[w] for w in c}) == 1
                law_known = len({law[w] for w in c}) == 1
                universal &= not all_queries or law_known
                checked += 1
            self.assertEqual(sep, universal)
        self.assertEqual(checked, 3584)

    def test_structure_can_be_known_but_nuisance_query_not(self):
        compatible = [w for w in WORLDS if w[0] == 1]
        self.assertEqual(identify(compatible, lambda w: w[0])[0], 'IDENTIFIED')
        self.assertEqual(identify(compatible, lambda w: w[1])[0], 'AMBIGUOUS')

    def test_empty_compatible_set_not_vacuous_identification(self):
        self.assertEqual(identify([], lambda w: w), ('INCONSISTENT_DATA', set()))

    def test_origin_integrity_is_separate_from_visible_query(self):
        # An unbound sender can report another state. Observation is a=1
        # of the transmitted state; source state is not necessarily that state.
        c = [(source, sent) for source, sent in itertools.product(WORLDS, repeat=2) if sent[0] == 1]
        self.assertEqual(identify(c, lambda pair: pair[1][0]), ('IDENTIFIED', {1}))
        self.assertEqual(identify(c, lambda pair: pair[0][0]), ('AMBIGUOUS', {0, 1}))
        bound = [pair for pair in c if pair[0] == pair[1]]
        self.assertEqual(identify(bound, lambda pair: pair[0][0]), ('IDENTIFIED', {1}))
        self.assertEqual(identify(bound, lambda pair: pair[0])[0], 'AMBIGUOUS')

    def test_source_revision_changes_only_a_dependent_assertion(self):
        v1 = b'Theorem: for real x with x != 0, x*x > 0.'
        v2 = b'Theorem: for all real x, x*x >= 0.'
        h1, h2 = (hashlib.sha256(v).hexdigest() for v in (v1, v2))
        self.assertNotEqual(h1, h2)
        # Exact independent counterexample to the advertised stronger theorem.
        self.assertFalse(0 * 0 > 0)
        self.assertTrue(0 * 0 >= 0)
        independently_proved = {'nonzero_square_positive', 'square_nonnegative'}
        source_bound = {'v1_statement_receipt': h1}
        stale = {k for k, h in source_bound.items() if h != h2}
        self.assertEqual(stale, {'v1_statement_receipt'})
        self.assertEqual(independently_proved, {'nonzero_square_positive', 'square_nonnegative'})

    def test_receiver_evidence_is_not_created_by_an_identification_proof(self):
        c = [w for w in WORLDS if w[0] == 0]
        self.assertEqual(identify(c, lambda w: w[0])[0], 'IDENTIFIED')
        receiver_record = {'run_status': 'NOT_RUN', 'raw_response': None, 'observed_qualified': False}
        self.assertIsNone(receiver_record['raw_response'])
        self.assertFalse(receiver_record['observed_qualified'])


if __name__ == '__main__':
    unittest.main()
