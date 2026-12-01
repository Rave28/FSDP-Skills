"""Public synthetic SQLite fixture: source-bound migration, legacy adapter, atomic rollback.
Not a production migrator, browser test, or observed Skill routing result.
"""
import copy
import json
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path

OWNER = Path(__file__).resolve().parents[1] / 'skills' / 'source-driven-development'
sys.path.insert(0, str(OWNER / 'scripts'))
from migration_compat import Contract, MigrationError, digest, encoded
from coupled_patch import plan_batch

# Old wire contract: key and team strings; the new canonical model adds
# state, optional nullable note, revision, and a separately bound storage epoch.
SPEC = {'scope': 'w04a-fixture-v2', 'key': 'id', 'fields': {
    'id': {'type': 'string'}, 'team': {'type': 'string'},
    'state': {'type': 'string', 'enum': ['DRAFT', 'APPLIED', 'UNCERTAIN']},
    'note': {'type': 'string', 'optional': True, 'nullable': True}},
    'legacy_fields': {'key': 'id', 'team': 'team'}, 'legacy_allowed': {},
    'writable': ['team'], 'write_guard': {'state': 'DRAFT'}}
OLD = [('001', 'A'), ('002', 'B'), ('003', 'C'), ('004', 'D')]
ADDITIONS = {'001': {'state': 'DRAFT', 'note': 'new-only'},
             '002': {'state': 'DRAFT', 'note': None},
             '003': {'state': 'APPLIED'}, '004': {'state': 'UNCERTAIN'}}
EXPECTED_V2 = [{'revision': 1, 'record': {'id': k, 'team': t, **ADDITIONS[k]}} for k, t in OLD]

class InjectedFailure(RuntimeError):
    pass


def connection(path):
    # Explicit SQL transaction handling: Python >=3.12 exposes this constant;
    # older sqlite3 versions use the same explicit isolation_level=None mode.
    kwargs = {'isolation_level': None, 'timeout': 1.0}
    if hasattr(sqlite3, 'LEGACY_TRANSACTION_CONTROL'):
        kwargs['autocommit'] = sqlite3.LEGACY_TRANSACTION_CONTROL
    return sqlite3.connect(path, **kwargs)


def metadata(db):
    return db.execute('SELECT version, contract FROM meta').fetchone()


def rows(db):
    return [{'revision': r, 'record': json.loads(p)} for r, p in
            db.execute('SELECT revision, payload FROM canonical ORDER BY id')]


def old_rows(db):
    return db.execute('SELECT id, team FROM legacy ORDER BY id').fetchall()


def put(db, record):
    db.execute('INSERT INTO canonical VALUES (?, ?, ?)',
               (record['record']['id'], record['revision'], encoded(record['record']).decode()))


def migrate(db, peer, fail=False):
    """Single local storage transaction; no external side effects."""
    contract = Contract(SPEC)
    db.execute('BEGIN IMMEDIATE')
    try:
        if metadata(db) != (1, 'legacy-v1') or old_rows(db) != OLD:
            raise MigrationError('wrong source epoch or snapshot')
        db.execute('CREATE TABLE canonical(id TEXT PRIMARY KEY, revision INTEGER, payload TEXT)')
        for k, team in old_rows(db):
            put(db, contract.upgrade({'key': k, 'team': team}, ADDITIONS[k]))
        db.execute('UPDATE meta SET version=2, contract=?', (contract.contract_sha256,))
        db.execute('DROP TABLE legacy')
        assert rows(db) == EXPECTED_V2
        # A separate connection sees the old, internally consistent snapshot.
        assert metadata(peer) == (1, 'legacy-v1') and old_rows(peer) == OLD
        if fail:
            raise InjectedFailure('before migration commit')
        db.execute('COMMIT')
    except BaseException:
        if db.in_transaction:
            db.execute('ROLLBACK')
        raise


def prepare_sender(snapshot):
    """Sender captures intended edits and pins the exact request before transfer."""
    c = Contract(SPEC)
    return {'contract_sha256': c.contract_sha256, 'snapshot_sha256': digest(c.snapshot(snapshot)),
            'policy': {'kind': 'EXACT_COUNTS', 'field': 'team', 'counts': dict.fromkeys('ABCD', 1)},
            'patches': [{'id': e['record']['id'], 'token': c.view(e)['token'], 'changes': {'team': t}}
                        for e,t in zip(snapshot[:2], ['B', 'A'])]}


def apply(db, peer, intent, pin, fail=False):
    db.execute('BEGIN IMMEDIATE')
    try:
        if metadata(db) != (2, Contract(SPEC).contract_sha256):
            raise MigrationError('wrong receiving epoch')
        before = rows(db)
        plan = plan_batch(SPEC, before, intent, pin)
        after = {e['record']['id']: e for e in plan['after']}
        for i, old in enumerate(before):
            key = old['record']['id']
            if key not in plan['changed_ids']:
                continue
            new = after[key]
            result = db.execute('UPDATE canonical SET revision=?, payload=? WHERE id=? AND revision=? AND payload=?',
                       (new['revision'], encoded(new['record']).decode(), key, old['revision'], encoded(old['record']).decode()))
            if result.rowcount != 1:
                raise MigrationError('stale row at storage boundary')
            if i == 0:
                # Even while writer has an intermediate nonneutral state,
                # peer sees only the full committed snapshot.
                assert rows(peer) == before
                if fail:
                    raise InjectedFailure('after first row update')
        assert rows(db) == plan['after']
        assert rows(peer) == before
        db.execute('COMMIT')
        return plan
    except BaseException:
        if db.in_transaction:
            db.execute('ROLLBACK')
        raise


class MigrationFixture(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / 'fixture.sqlite'
        self.db = connection(self.path)
        self.db.execute('CREATE TABLE meta(version INTEGER, contract TEXT)')
        self.db.execute('INSERT INTO meta VALUES (1, ?)', ('legacy-v1',))
        self.db.execute('CREATE TABLE legacy(id TEXT PRIMARY KEY, team TEXT)')
        self.db.executemany('INSERT INTO legacy VALUES (?, ?)', OLD)
        self.peer = connection(self.path)
        self.addCleanup(self.tmp.cleanup)
        self.addCleanup(self.peer.close)
        self.addCleanup(self.db.close)

    def reopen(self):
        return connection(self.path)

    def test_migration_interruption_rolls_back_schema_data_and_meta(self):
        with self.assertRaises(InjectedFailure):
            migrate(self.db, self.peer, fail=True)
        observer = self.reopen()
        try:
            self.assertEqual(metadata(observer), (1, 'legacy-v1'))
            self.assertEqual(old_rows(observer), OLD)
            self.assertIsNone(observer.execute("SELECT name FROM sqlite_master WHERE name='canonical'").fetchone())
        finally:
            observer.close()

    def test_migration_preserves_legacy_projection_and_new_values(self):
        migrate(self.db, self.peer)
        c = Contract(SPEC)
        self.assertEqual(metadata(self.peer), (2, c.contract_sha256))
        self.assertEqual(rows(self.peer), EXPECTED_V2)
        self.assertEqual([c.view(e)['record'] for e in rows(self.peer)], [{'key': k, 'team': t} for k,t in OLD])
        self.assertEqual(c.view(rows(self.peer)[0])['record']['key'], '001')
        self.assertNotIn('note', rows(self.peer)[2]['record'])
        self.assertIsNone(rows(self.peer)[1]['record']['note'])

    def test_individually_valid_write_is_not_jointly_safe(self):
        migrate(self.db, self.peer)
        before = rows(self.db)
        c = Contract(SPEC)
        old = before[0]
        one = c.patch(old, c.view(old)['token'], {'team': 'B'})
        self.assertEqual(one['record']['team'], 'B')
        intent = prepare_sender(before)
        intent['patches'] = intent['patches'][:1]
        with self.assertRaisesRegex(MigrationError, 'final counts'):
            apply(self.db, self.peer, intent, digest(intent))
        self.assertEqual(rows(self.peer), before)

    def test_coupled_rollback_then_success_preserves_other_rows(self):
        migrate(self.db, self.peer)
        before = rows(self.db)
        intent = prepare_sender(before)
        pin = digest(intent)
        with self.assertRaises(InjectedFailure):
            apply(self.db, self.peer, intent, pin, fail=True)
        observer = self.reopen()
        try:
            self.assertEqual(rows(observer), before)
            self.assertEqual(metadata(observer), metadata(self.db))
        finally:
            observer.close()
        plan = apply(self.db, self.peer, intent, pin)
        expected = copy.deepcopy(before)
        for e,team in zip(expected[:2], ['B','A']):
            e['revision'] = 2
            e['record']['team'] = team
        self.assertEqual(plan['cycles'], [['001','002']])
        self.assertEqual(rows(self.peer), expected)
        self.assertEqual(plan['after'], expected)
        observer = self.reopen()
        try:
            self.assertEqual(rows(observer), expected)
        finally:
            observer.close()

    def test_receiver_rejects_stale_snapshot_and_changed_intent(self):
        migrate(self.db, self.peer)
        before = rows(self.db)
        intent = prepare_sender(before)
        pin = digest(intent)
        changed = copy.deepcopy(intent)
        changed['patches'].reverse()
        with self.assertRaisesRegex(MigrationError, 'intent pin'):
            apply(self.db, self.peer, changed, pin)
        self.assertEqual(rows(self.peer), before)
        # A v2-only update changes no old projection but invalidates the old snapshot.
        newer = copy.deepcopy(before[0]); newer['revision'] += 1
        newer['record']['note'] = 'post-cutover edit'
        self.db.execute('UPDATE canonical SET revision=?, payload=? WHERE id=?',
                        (newer['revision'], encoded(newer['record']).decode(), '001'))
        self.assertEqual(Contract(SPEC).view(before[0])['record'], Contract(SPEC).view(newer)['record'])
        with self.assertRaisesRegex(MigrationError, 'stale snapshot'):
            apply(self.db, self.peer, intent, pin)
        self.assertEqual(rows(self.peer)[0], newer)
        stale_rebound = copy.deepcopy(intent)
        stale_rebound['snapshot_sha256'] = digest(rows(self.peer))
        with self.assertRaisesRegex(MigrationError, 'stale or wrong-scope token'):
            apply(self.db, self.peer, stale_rebound, digest(stale_rebound))
        self.assertEqual(rows(self.peer)[0], newer)

    def test_post_cutover_recovery_rejects_old_backup_and_preserves_residual(self):
        migrate(self.db, self.peer)
        c = Contract(SPEC)
        before = rows(self.db)
        stale = c.export(before)
        intent = prepare_sender(before)
        apply(self.db, self.peer, intent, digest(intent))
        current = rows(self.peer)
        pin = digest(current)
        with self.assertRaises(MigrationError):
            c.recover(stale, pin)
        self.assertEqual(c.recover(c.export(current), pin), current)
        self.assertEqual(current[2:], before[2:])


if __name__ == '__main__':
    unittest.main()
