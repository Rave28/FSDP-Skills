"""Finite-model diagnostics: not model-performance or discovery tests."""
import math
import unittest
from epistemic_diagnostics import information_metrics, entropy_bits, demo


class EpistemicDiagnosticsTests(unittest.TestCase):
    def test_point_mass_entropy(self):
        self.assertEqual(entropy_bits([1, 0]), 0)

    def test_uniform_noise_entropy(self):
        self.assertAlmostEqual(entropy_bits([1 / 256] * 256), 8)

    def test_independent_noise_has_no_information(self):
        result = information_metrics([0.25] * 4, [[1 / 256] * 256] * 4)
        self.assertAlmostEqual(result['expected_surprisal_bits'], 8)
        self.assertAlmostEqual(result['information_gain_bits'], 0)
        self.assertAlmostEqual(result['expected_posterior_entropy_bits'], 2)

    def test_balanced_partition_gives_one_bit(self):
        result = information_metrics([0.25] * 4, [[1, 0], [1, 0], [0, 1], [0, 1]])
        self.assertAlmostEqual(result['information_gain_bits'], 1)
        self.assertAlmostEqual(result['expected_posterior_entropy_bits'], 1)

    def test_full_revelation_gives_two_bits(self):
        likelihood = [[int(i == j) for j in range(4)] for i in range(4)]
        result = information_metrics([0.25] * 4, likelihood)
        self.assertAlmostEqual(result['information_gain_bits'], 2)

    def test_noisy_binary_sensor(self):
        result = information_metrics([0.5, 0.5], [[0.9, 0.1], [0.1, 0.9]])
        self.assertAlmostEqual(result['information_gain_bits'], 1 - entropy_bits([0.9, 0.1]))

    def test_known_hypothesis_has_zero_gain(self):
        result = information_metrics([1, 0], [[1, 0], [0, 1]])
        self.assertAlmostEqual(result['information_gain_bits'], 0)

    def test_zero_probability_outcome_is_safe(self):
        result = information_metrics([0.5, 0.5], [[1, 0, 0], [0, 1, 0]])
        self.assertAlmostEqual(result['information_gain_bits'], 1)

    def test_rejects_invalid_probability_vectors(self):
        for vector in ([], [0, 0], [-0.1, 1.1], [0.2, 0.2], [math.nan, 1], [math.inf, 0], [True, False], ['1']):
            with self.subTest(vector=vector), self.assertRaises(ValueError):
                entropy_bits(vector)

    def test_rejects_bad_matrix_shapes(self):
        for matrix in ([], [[1, 0]], [[1, 0], [1]], [[0.1, 0.1], [0.5, 0.5]]):
            with self.subTest(matrix=matrix), self.assertRaises(ValueError):
                information_metrics([0.5, 0.5], matrix)

    def test_demo_disagrees_on_best_sensor(self):
        result = demo()
        self.assertEqual(result['raw_surprise_choice'], 'irreducible_noise')
        self.assertEqual(result['information_gain_choice'], 'balanced_test')
        self.assertFalse(result['skill_performance_established'])

    def test_prior_is_not_mutated(self):
        prior = [0.5, 0.5]
        matrix = [[0.9, 0.1], [0.1, 0.9]]
        information_metrics(prior, matrix)
        self.assertEqual(prior, [0.5, 0.5])
        self.assertEqual(matrix, [[0.9, 0.1], [0.1, 0.9]])


if __name__ == '__main__':
    unittest.main()
