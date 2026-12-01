"""Scoped exact regression contrasts, not model trials or remote receipt authentication."""
import hashlib
import importlib.util
import json
import tempfile
import unittest
from fractions import Fraction
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('delivery', ROOT / 'skills/artifact-delivery-integrity/scripts/delivery_manifest.py')
delivery = importlib.util.module_from_spec(spec)
spec.loader.exec_module(delivery)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def valid_schedules(slots):
    """Three exams; A-B and B-C conflict; room 2 unavailable in slot 1."""
    choices = [(t, r) for t in range(1, slots + 1) for r in (1, 2) if (t, r) != (1, 2)]
    for a, b, c in product(choices, repeat=3):
        if len({a, b, c}) == 3 and a[0] != b[0] and b[0] != c[0]:
            yield a, b, c


def meters(raw):
    obj = json.loads(raw)
    factor = {'m': Fraction(1), 'cm': Fraction(1, 100)}[obj['unit']]
    return Fraction(obj['value']) * factor


class RepairAndRevision(unittest.TestCase):
    def test_local_repair_impossible_but_coupled_repair_exists(self):
        old = ((1, 1), (2, 1), (1, 2))
        repairs = list(valid_schedules(2))
        self.assertEqual(len(repairs), 2)
        self.assertTrue(all(sum(x[0] != y[0] for x, y in zip(old, new)) == 3 for new in repairs))
        self.assertFalse(any(new[:2] == old[:2] for new in repairs))
        self.assertIn(((2, 1), (1, 1), (2, 2)), repairs)
        self.assertIn(((1, 1), (2, 1), (3, 1)), list(valid_schedules(3)))

    def test_weak_predicate_is_not_contract(self):
        patch = lambda x: 1
        self.assertEqual(patch(-1), abs(-1))
        self.assertNotEqual(patch(0), abs(0))
        self.assertNotEqual(patch(2), abs(2))
        fixed = lambda x: x if x >= 0 else -x
        self.assertTrue(all(fixed(x) == abs(x) for x in range(-30, 31)))

    def test_alternative_support_requires_complete_route(self):
        routes = (frozenset(('guard', 'A')), frozenset(('guard', 'B')))
        def supported(observed):
            return any(route <= observed for route in routes)
        for g, a, b in product((False, True), repeat=3):
            observed = {k for k, v in zip(('guard', 'A', 'B'), (g, a, b)) if v}
            self.assertEqual(supported(observed), g and (a or b))
        self.assertTrue(supported({'guard', 'B'}))
        self.assertFalse(supported({'A', 'B'}))

    def test_partial_update_can_break_invariant(self):
        permitted = {(1, 1), (2, 2)}
        self.assertIn((1, 1), permitted)
        self.assertIn((2, 2), permitted)
        self.assertNotIn((2, 1), permitted)
        self.assertNotIn((1, 2), permitted)

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.old = b'{"value":1,"unit":"m"}\n'
        self.equivalent = b'{"value":100,"unit":"cm"}\n'
        self.changed = b'{"value":1,"unit":"cm"}\n'
        self.export = b'distance: 1 m\n'
        self.protected = b'unchanged independently verified evidence\n'
        for name, data in [('source.json', self.old), ('report.txt', self.export), ('independent.txt', self.protected)]:
            (self.root / name).write_bytes(data)
        self.rows = [self.row('src', 'source.json', 'json'),
                     self.row('report', 'report.txt', 'txt', {'src': digest(self.old)}),
                     self.row('independent', 'independent.txt', 'txt')]

    def row(self, id, path, fmt, parents=None):
        return dict(id=id, path=path, sha256=digest((self.root / path).read_bytes()),
                    parents=parents or {}, format=fmt, qa_sha256=None)

    def statuses(self):
        return {k: r['status'] for k, r in delivery.verify(self.root, self.rows)['files'].items()}

    def change_source(self, data):
        (self.root / 'source.json').write_bytes(data)
        self.rows[0]['sha256'] = digest(data)

    def test_semantics_survive_exact_parent_receipt_does_not(self):
        self.assertEqual(self.statuses(), {'src': 'MATCH', 'report': 'MATCH', 'independent': 'MATCH'})
        self.change_source(self.equivalent)
        self.assertEqual(meters(self.old), meters(self.equivalent))
        self.assertNotEqual(digest(self.old), digest(self.equivalent))
        self.assertEqual(self.statuses(), {'src': 'MATCH', 'report': 'STALE_PARENT', 'independent': 'MATCH'})
        # Actual deterministic re-export of the canonical value, not just relabeling receipt.
        data = ('distance: %s m\n' % meters(self.equivalent)).encode()
        (self.root / 'report.txt').write_bytes(data)
        self.assertEqual(data, self.export)
        self.rows[1] = self.row('report', 'report.txt', 'txt', {'src': digest(self.equivalent)})
        result = delivery.verify(self.root, self.rows)
        self.assertEqual(result['status'], 'BYTE_BINDINGS_MATCH')
        self.assertEqual(result['files']['report']['qa_binding'], 'NOT_SUPPLIED')
        self.assertEqual((self.root / 'independent.txt').read_bytes(), self.protected)

    def test_equal_number_changed_definition_is_not_semantic_match(self):
        self.change_source(self.changed)
        self.assertEqual(json.loads(self.old)['value'], json.loads(self.changed)['value'])
        self.assertNotEqual(meters(self.old), meters(self.changed))
        self.assertEqual(self.statuses()['report'], 'STALE_PARENT')
        # False declared export receipt can pass byte bindings; semantic check still rejects.
        self.rows[1]['parents']['src'] = digest(self.changed)
        self.assertEqual(delivery.verify(self.root, self.rows)['status'], 'BYTE_BINDINGS_MATCH')
        self.assertNotEqual(self.export, ('distance: %s m\n' % meters(self.changed)).encode())

    def test_missing_evidence_does_not_invalidate_independent_file(self):
        (self.root / 'source.json').unlink()
        self.assertEqual(self.statuses(), {'src': 'MISSING', 'report': 'BLOCKED_PARENT', 'independent': 'MATCH'})

    def test_old_review_digest_not_current_review(self):
        self.rows[1]['qa_sha256'] = digest(self.export)
        data = b'distance: 1.0 m\n'
        (self.root / 'report.txt').write_bytes(data)
        self.rows[1]['sha256'] = digest(data)
        self.assertEqual(self.statuses()['report'], 'STALE_QA')
        self.assertEqual(self.statuses()['independent'], 'MATCH')

    def test_rollback_keeps_protected_content(self):
        self.change_source(self.changed)
        self.assertEqual(self.statuses()['report'], 'STALE_PARENT')
        self.change_source(self.old)
        self.assertEqual(self.statuses(), {'src': 'MATCH', 'report': 'MATCH', 'independent': 'MATCH'})
        self.assertEqual(digest((self.root / 'independent.txt').read_bytes()), digest(self.protected))


if __name__ == '__main__':
    unittest.main()
