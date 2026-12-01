"""Synthetic producer-consumer contrasts; no external receipts or effects."""
import copy
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from integrate import integrate
from revision_projection import snapshot

KEYS = ['stream_id', 'record_id', 'revision']


def observation(oid, rid, rev, known, operation='UPSERT'):
    return dict(observation_id=oid, record_id=rid, revision=rev, known_at=known,
                event_at=5 if operation == 'UPSERT' else None, operation=operation,
                values={'outcome': 'DONE'} if operation == 'UPSERT' else {})


def ledger():
    return dict(stream_id='service', time_basis='declared integer clock',
                fields=['outcome'], expected_ids=['001', '002', '003'], window=[0, 10],
                observations=[observation('a', '001', 1, 10),
                              observation('b', '002', 1, 10),
                              observation('c', '001', 2, 15),
                              observation('d', '002', 2, 15, 'RETRACT')])


def eligible(s):
    # The population is s['records'], not this eligible subset.
    return [dict(stream_id=s['query']['stream_id'], record_id=k,
                 revision=str(r['revision']), evidence_sha256=r['evidence_sha256'])
            for k, r in s['records'].items() if r['state'] == 'ACTIVE']


def receipt(rev='1', stream='service', rid='001', receipt_id='R1', **extra):
    return dict(stream_id=stream, record_id=rid, revision=rev, receipt_id=receipt_id, **extra)


def join(s, right, keys=KEYS):
    return integrate(dict(left=eligible(s), right=right, keys=keys, cardinality='1:1',
                          left_unmatched='retain', right_unmatched='report'))


class RevisionEnrichmentTests(unittest.TestCase):
    def test_business_key_alone_is_not_a_revision_match(self):
        s = snapshot(ledger(), 20)
        self.assertEqual(join(s, [receipt()], ['record_id'])['output_rows'][0]['right_row'], 1)
        r = join(s, [receipt()])
        self.assertIsNone(r['output_rows'][0]['right'])
        self.assertEqual(r['right_unmatched_rows'], [1])

    def test_equal_value_replacement_and_fresh_receipt(self):
        old, new = snapshot(ledger(), 10), snapshot(ledger(), 20)
        self.assertEqual(old['records']['001']['values'], new['records']['001']['values'])
        self.assertEqual(join(old, [receipt()])['output_rows'][0]['right_row'], 1)
        self.assertEqual(join(new, [receipt('2')])['output_rows'][0]['right_row'], 1)

    def test_audit_population_is_not_active_projection(self):
        s = snapshot(ledger(), 20)
        self.assertEqual({k: r['state'] for k, r in s['records'].items()},
                         {'001': 'ACTIVE', '002': 'RETRACTED', '003': 'NOT_OBSERVED'})
        self.assertEqual([r['record_id'] for r in eligible(s)], ['001'])
        self.assertEqual(len(join(s, [])['output_rows']), 1)
        self.assertEqual(len(s['records']), 3)

    def test_same_id_and_revision_in_other_stream_is_unmatched(self):
        r = join(snapshot(ledger(), 20), [receipt('2', stream='other')])
        self.assertIsNone(r['output_rows'][0]['right'])
        self.assertEqual(r['right_unmatched_rows'], [1])

    def test_distinct_receipts_are_not_silently_deduplicated(self):
        s = snapshot(ledger(), 20)
        r = join(s, [receipt('2'), receipt('2', receipt_id='R2')])
        self.assertEqual(r['status'], 'WITHHELD')
        self.assertEqual(r['exceptions'][0]['kind'], 'cardinality')

    def test_evidence_only_change_respects_actual_lookup_contract(self):
        m = ledger()
        old = snapshot(m, 20)
        m['observations'].append(observation('e', '001', 2, 21))
        new = snapshot(m, 21)
        bound = receipt('2', evidence_sha256=old['records']['001']['evidence_sha256'])
        self.assertEqual(join(new, [bound])['output_rows'][0]['right_row'], 1)
        self.assertIsNone(join(new, [bound], KEYS + ['evidence_sha256'])['output_rows'][0]['right'])
        fresh = dict(bound, evidence_sha256=new['records']['001']['evidence_sha256'])
        self.assertEqual(join(new, [fresh], KEYS + ['evidence_sha256'])['output_rows'][0]['right_row'], 1)

    def test_unresolved_chain_and_missing_lookup_key_not_invented(self):
        m = ledger()
        m['observations'].append(observation('e', '003', 2, 20))
        s = snapshot(m, 20)
        self.assertEqual(s['records']['003']['state'], 'UNRESOLVED')
        r = join(s, [receipt('')])
        self.assertEqual(r['status'], 'WITHHELD')
        self.assertEqual(r['exceptions'][0]['kind'], 'missing_key')

    def test_preserve_immutable_sources(self):
        m, receipts = ledger(), [receipt('2')]
        original = copy.deepcopy((m, receipts))
        join(snapshot(m, 20), receipts)
        self.assertEqual((m, receipts), original)


if __name__ == '__main__':
    unittest.main()
