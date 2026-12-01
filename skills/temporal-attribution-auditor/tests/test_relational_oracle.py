"""Independent finite enumeration checks for correlated timestamp models."""
import itertools
import unittest
from test_temporal import audit, event, record, relation, requirement


class RelationalOracleTests(unittest.TestCase):
    def test_relative_models_against_integer_enumeration(self):
        windows = [(-1, -1), (-1, 1), (0, 1)]
        lags = [(-2, 0), (0, 0), (1, 2), (-1, 2)]
        for wa, wb, wc in itertools.product(windows, repeat=3):
            for ab, bc in itertools.product(lags, repeat=2):
                r = record([event(k, *w) for k, w in zip('abc', (wa, wb, wc))],
                           [relation('ab', 'a', 'b', *ab), relation('bc', 'b', 'c', *bc)],
                           [requirement('ac', 'a', 'c', 1, 2)])
                schedules = [s for s in itertools.product(*(range(lo, hi+1) for lo, hi in (wa, wb, wc)))
                             if ab[0] <= s[1]-s[0] <= ab[1] and bc[0] <= s[2]-s[1] <= bc[1]]
                out = audit(r)
                if not schedules:
                    self.assertEqual(out['verdict'], 'INCONSISTENT_EVIDENCE')
                    self.assertIsNone(out['satisfying_schedule'])
                    continue
                values = [c-a for a, b, c in schedules]
                self.assertEqual(out['requirements'][0]['lag_bounds'], [min(values), max(values)])
                flags = [1 <= lag <= 2 for lag in values]
                expected = 'ORDER_SUPPORTED' if all(flags) else 'ORDER_CONTRADICTED' if not any(flags) else 'ORDER_AMBIGUOUS'
                self.assertEqual(out['verdict'], expected)
                for key, wanted in [('satisfying_schedule', True), ('violating_schedule', False)]:
                    w = out[key]
                    self.assertEqual(w is not None, wanted in flags)
                    if w is not None:
                        s = tuple(w[k] for k in 'abc')
                        self.assertIn(s, schedules)
                        self.assertEqual(1 <= s[2]-s[0] <= 2, wanted)

    def test_large_integer_ticks_no_float_rounding(self):
        a = 2**80
        out = audit(record([event('a', a, a), event('b', a+1, a+1)]))
        self.assertEqual(out['requirements'][0]['lag_bounds'], [1, 1])
        self.assertEqual(out['verdict'], 'ORDER_SUPPORTED')

    def test_unbounded_absolute_times_keep_relative_order(self):
        out = audit(record([event('a', None, None), event('b', None, None)],
                           [relation('lag', 'a', 'b', 1, None)]))
        self.assertEqual(out['verdict'], 'ORDER_SUPPORTED')
        self.assertEqual(out['requirements'][0]['lag_bounds'], [1, None])

    def test_reflexive_strict_order_cannot_hold(self):
        out = audit(record(requirements=[requirement('r', 'a', 'a')]))
        self.assertEqual(out['verdict'], 'ORDER_CONTRADICTED')

    def test_availability_binding_not_admitted(self):
        from test_temporal import AsOfTests
        r = AsOfTests().scenario(t=1)
        r['events'][0]['evidence']['admitted'] = False
        self.assertEqual(audit(r)['verdict'], 'BINDING_UNRESOLVED')

    def test_required_lag_is_not_evidence(self):
        out = audit(record(requirements=[requirement('ab', 'a', 'b', 2)]))
        self.assertEqual(out['requirements'][0]['lag_bounds'], [-4, 4])
        self.assertEqual(out['verdict'], 'ORDER_AMBIGUOUS')

if __name__ == '__main__':
    unittest.main()
