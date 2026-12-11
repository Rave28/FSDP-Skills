import itertools
import random
import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from fiber_conjunction import analyze


def brute(n, columns, literals):
    """Enumerate full admitted worlds; independent of Hall compression."""
    names = list(columns)
    choices = []
    for t, f, lo, hi in columns.values():
        choices.append([x for x in range(1 << n)
                        if x & t == t and not x & f and lo <= x.bit_count() <= hi])
    full = (1 << n) - 1
    low = n
    possible = 0
    certain = full
    for world in itertools.product(*choices):
        values = dict(zip(names, world))
        match = full
        for atom, positive in literals:
            match &= values[atom] if positive else full ^ values[atom]
        low = min(low, match.bit_count())
        possible |= match
        certain &= match
    return low, possible, certain


class FiberConjunctionTests(unittest.TestCase):
    def check(self, n, cols, lits):
        r = analyze(n, cols, lits)
        self.assertEqual((r['min_count'], r['possible_rows'], r['certain_rows']),
                         brute(n, cols, lits))
        self.assertEqual(r['status'], 'ALL_WORLDS_MATCH' if r['min_count'] else
                         'NO_MATCH' if not r['possible_rows'] else 'UNRESOLVED')
        return r

    def test_collective_guarantee_without_fixed_witness(self):
        r = self.check(3, {'a': (0, 0, 2, 2), 'b': (0, 0, 2, 2)}, [('a', True), ('b', True)])
        self.assertEqual(r['min_count'], 1)
        self.assertEqual(r['certain_rows'], 0)
        self.assertEqual(r['method'], 'UNIFORM_DIRECT')

    def test_hall_bottleneck_beats_global_capacity(self):
        cols = {'a': (56, 0, 4, 4), 'b': (56, 0, 4, 4), 'c': (7, 0, 4, 4)}
        r = self.check(6, cols, [(a, True) for a in cols])
        self.assertEqual(r['min_count'], 1)
        self.assertEqual(r['simple_lower'], 0)
        self.assertEqual(r['method'], 'HALL_SUBSETS')
        self.assertEqual(r['certain_rows'], 0)
        self.assertEqual(r['hall_rows'].bit_count() - r['hall_capacity'], 1)

    def test_split_existential_witnesses_not_joint(self):
        r = self.check(2, {'a': (0, 0, 1, 2), 'b': (0, 0, 1, 2)}, [('a', True), ('b', True)])
        self.assertEqual(r['status'], 'UNRESOLVED')

    def test_negative_literal_and_repetition(self):
        cols = {'a': (1, 0, 1, 2), 'b': (0, 2, 0, 1)}
        for lits in [[('a', True), ('b', False)], [('a', True), ('a', True)],
                     [('a', True), ('a', False)], []]:
            self.check(2, cols, lits)

    def test_saturated_count_infers_rows(self):
        r = self.check(4, {'a': (1, 8, 3, 3), 'b': (0, 0, 4, 4)}, [('a', True), ('b', True)])
        self.assertEqual(r['certain_rows'], 7)
        self.assertEqual(r['possible_rows'], 7)

    def test_invalid_evidence_fails_closed(self):
        for n, cols, lits in [(0, {}, []), (True, {}, []), (2, {'a': (1, 1, 0, 2)}, []),
                             (2, {'a': (3, 0, 0, 1)}, []), (2, {'a': (4, 0, 0, 2)}, []),
                             (2, {'a': (0, 0, 0, 3)}, []), (2, {}, [('a', True)]),
                             (2, {'a': (0, 0, 0, 2)}, [('a', 1)])]:
            with self.subTest(n=n, cols=cols, lits=lits), self.assertRaises(ValueError):
                analyze(n, cols, lits)
        # Invalid unused evidence does not become vacuously consistent.
        with self.assertRaises(ValueError):
            analyze(2, {'x': (0, 3, 1, 2)}, [])

    def test_cap_is_not_a_certificate(self):
        cols = {str(i): (0, 0, 0, 2) for i in range(13)}
        with self.assertRaises(ValueError):
            analyze(2, cols, [(a, True) for a in cols])

    def test_exhaustive_two_child_columns(self):
        rows = []
        for status in itertools.product((-1, 0, 1), repeat=2):
            t = sum(1 << i for i, s in enumerate(status) if s == 1)
            f = sum(1 << i for i, s in enumerate(status) if s == -1)
            for lo in range(3):
                for hi in range(lo, 3):
                    if max(lo, t.bit_count()) <= min(hi, 2 - f.bit_count()):
                        rows.append((t, f, lo, hi))
        for a, b in itertools.product(rows, repeat=2):
            for sa, sb in itertools.product((False, True), repeat=2):
                self.check(2, {'a': a, 'b': b}, [('a', sa), ('b', sb)])

    def test_random_partial_fibers(self):
        rng = random.Random(20261211)
        for _ in range(350):
            n = rng.randrange(1, 5)
            full = (1 << n) - 1
            cols = {}
            for atom in 'abc':
                truth = rng.randrange(1 << n)
                observed = rng.randrange(1 << n)
                c = truth.bit_count()
                cols[atom] = (truth & observed, (full ^ truth) & observed,
                              rng.randrange(c + 1), rng.randrange(c, n + 1))
            self.check(n, cols, [(a, bool(rng.getrandbits(1))) for a in cols])

    def test_possible_rows_not_simultaneous_maximum(self):
        r = self.check(3, {'a': (0, 0, 1, 1)}, [('a', True)])
        self.assertEqual(r['possible_rows'], 7)
        self.assertEqual(r['min_count'], 1)
        self.assertEqual(r['upper_count_outer'], 1)


if __name__ == '__main__':
    unittest.main()
