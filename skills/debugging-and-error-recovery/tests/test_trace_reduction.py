import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from trace_reduction import reduce_trace, Observation
from range_fixture import replay


TARGET = 'LATER_VALID_PATCH_REJECTED'
EVENTS = [('read', None), ('patch', {'upper': 5}), ('patch', {'label': 'ready'}),
          ('patch', {'lower': 7}), ('read', None), ('patch', {'upper': 6}), ('read', None)]


def range_probe(trace):
    good, bad = replay(trace), replay(trace, faulty=True)
    saw_rejected_range = False
    for event, g, b in zip(trace, good, bad):
        if event[0] == 'patch' and g == b == (422, {'error': 'INVALID_RANGE'}):
            saw_rejected_range = True
        if (saw_rejected_range and event[0] == 'patch' and g[0] == 200
                and b == (422, {'error': 'INVALID_RANGE'})):
            return Observation('FAIL', TARGET)
    if good != bad:
        return Observation('FAIL', 'OTHER_VISIBLE_DIFFERENCE')
    return Observation('PASS')


class TraceReductionTests(unittest.TestCase):
    def test_shortest_consumer_failure_requires_precondition_and_follow_on(self):
        r = reduce_trace(EVENTS, range_probe, TARGET)
        self.assertEqual(r.status, 'SHORTEST_IN_SUBSEQUENCES')
        self.assertEqual(r.indices, (1, 3, 5))
        # Same error response from both builds, different subsequent legal response.
        trace = [EVENTS[i] for i in r.indices]
        a, b = replay(trace), replay(trace, faulty=True)
        self.assertEqual(a[1], b[1]); self.assertEqual((a[2][0], b[2][0]), (200, 422))

    def test_other_failure_is_not_a_reproduction(self):
        def probe(t):
            return Observation('FAIL', TARGET if len(t) == 2 else 'IMPORT_ERROR')
        r = reduce_trace([1, 2], probe, TARGET)
        self.assertEqual((r.status, r.indices), ('SHORTEST_IN_SUBSEQUENCES', (0, 1)))

    def test_unknown_shorter_precludes_minimality(self):
        def probe(t):
            return Observation('FAIL', TARGET) if len(t) >= 1 else Observation('UNKNOWN')
        r = reduce_trace([1, 2], probe, TARGET)
        self.assertEqual((r.status, len(r.indices)), ('WITNESS_ONLY', 1))

    def test_budget_exhaustion_keeps_verified_original(self):
        r = reduce_trace(EVENTS, range_probe, TARGET, budget=1)
        self.assertEqual((r.status, r.indices, r.trials), ('WITNESS_ONLY', tuple(range(7)), 1))

    def test_inadmissible_shorter_is_resolved_not_failure(self):
        def probe(t):
            return Observation('FAIL', TARGET) if t == ('setup', 'call') else Observation('INADMISSIBLE')
        r = reduce_trace(['setup', 'noise', 'call'], lambda t: Observation('FAIL', TARGET) if len(t)==3 else probe(t), TARGET)
        self.assertEqual((r.status, r.indices), ('SHORTEST_IN_SUBSEQUENCES', (0, 2)))

    def test_nonreproduction_stops(self):
        r = reduce_trace([1, 2], lambda t: Observation('PASS'), TARGET)
        self.assertEqual((r.status, r.indices, r.trials), ('BASELINE_NOT_REPRODUCED', None, 1))

    def test_exact_search_not_one_deletion_greedy(self):
        def probe(t):
            return Observation('FAIL', TARGET) if len(t) in (1, 4) else Observation('PASS')
        r = reduce_trace([1, 2, 3, 4], probe, TARGET)
        self.assertEqual((r.status, r.indices), ('SHORTEST_IN_SUBSEQUENCES', (0,)))

    def test_empty_counterexample_and_duplicate_positions(self):
        r = reduce_trace([], lambda t: Observation('FAIL', TARGET), TARGET)
        self.assertEqual((r.status, r.indices), ('SHORTEST_IN_SUBSEQUENCES', ()))
        r = reduce_trace([1, 2, 1], lambda t: Observation('FAIL', TARGET) if t.count(1) == 2 else Observation('PASS'), TARGET)
        self.assertEqual(r.indices, (0, 2))

    def test_probe_exception_is_unknown(self):
        def probe(t):
            if len(t) == 0: raise RuntimeError('setup unavailable')
            return Observation('FAIL', TARGET)
        r = reduce_trace([1, 2], probe, TARGET)
        self.assertEqual(r.status, 'WITNESS_ONLY')

    def test_invalid_contract_rejected(self):
        with self.assertRaises(ValueError): reduce_trace([1], lambda t: Observation('PASS'), TARGET, budget=0)
        with self.assertRaises(ValueError): Observation('FAIL')
        with self.assertRaises(ValueError): Observation('PASS', TARGET)
        with self.assertRaises(ValueError): reduce_trace(list(range(17)), range_probe, TARGET)

if __name__ == '__main__': unittest.main()
