"""Public synthetic premise challenge. Two local SQLite stores represent separate
worker and receiver durability boundaries; no real external action is invoked.
"""
import hashlib
import sqlite3
import tempfile
import unittest
from pathlib import Path

OWNER = Path(__file__).resolve().parents[1] / 'skills' / 'doubt-driven-development'


class LostAcknowledgement(RuntimeError):
    pass


class PayloadConflict(RuntimeError):
    pass


def receiver_apply(db, op, value, atomic, fail_before_effect=False):
    """A receiver-local durable effect. The unsafe case has no deduplication."""
    db.execute('BEGIN IMMEDIATE')
    try:
        if atomic:
            previous = db.execute('SELECT value FROM dedup WHERE op=?', (op,)).fetchone()
            if previous is not None:
                if previous[0] != value:
                    raise PayloadConflict(op)
                db.execute('COMMIT')
                return
            db.execute('INSERT INTO dedup VALUES (?,?)', (op, value))
        if fail_before_effect:
            raise LostAcknowledgement('receiver transaction interrupted')
        db.execute('INSERT INTO effects VALUES (?,?)', (op, value))
        db.execute('COMMIT')
    except BaseException:
        if db.in_transaction:
            db.execute('ROLLBACK')
        raise


def worker_deliver(worker, receiver, op, value, atomic, lose_ack=False):
    old = worker.execute('SELECT value FROM processed WHERE op=?', (op,)).fetchone()
    if old is not None:
        if old[0] != value:
            raise PayloadConflict(op)
        return
    receiver_apply(receiver, op, value, atomic)
    if lose_ack:
        raise LostAcknowledgement('effect committed, worker did not record acknowledgement')
    worker.execute('INSERT INTO processed VALUES (?,?)', (op, value))


class PremiseWitness(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.wp = Path(self.tmp.name) / 'worker.sqlite'
        self.rp = Path(self.tmp.name) / 'receiver.sqlite'
        self.worker = self.connect(self.wp)
        self.receiver = self.connect(self.rp)
        self.worker.execute('CREATE TABLE processed(op TEXT PRIMARY KEY, value INTEGER)')
        self.receiver.execute('CREATE TABLE dedup(op TEXT PRIMARY KEY, value INTEGER)')
        self.receiver.execute('CREATE TABLE effects(op TEXT, value INTEGER)')
        self.addCleanup(lambda: self.receiver.close())
        self.addCleanup(lambda: self.worker.close())

    @staticmethod
    def connect(path):
        return sqlite3.connect(path, isolation_level=None)

    def reopen(self):
        self.worker.close()
        self.receiver.close()
        self.worker = self.connect(self.wp)
        self.receiver = self.connect(self.rp)

    def effects(self):
        return self.receiver.execute('SELECT op,value FROM effects ORDER BY rowid').fetchall()

    def test_ordinary_retry_does_not_discriminate_unsafe_design(self):
        worker_deliver(self.worker, self.receiver, 'one', 7, False)
        worker_deliver(self.worker, self.receiver, 'one', 7, False)
        self.assertEqual(self.effects(), [('one', 7)])

    def test_lost_ack_separates_local_success_from_receiver_effects(self):
        with self.assertRaises(LostAcknowledgement):
            worker_deliver(self.worker, self.receiver, 'one', 7, False, True)
        self.reopen()
        self.assertIsNone(self.worker.execute('SELECT value FROM processed').fetchone())
        self.assertEqual(self.effects(), [('one', 7)])
        worker_deliver(self.worker, self.receiver, 'one', 7, False)
        # Two checks of the same local premise agree, but both omit receiver state.
        self.assertEqual(self.worker.execute('SELECT COUNT(*) FROM processed').fetchone()[0], 1)
        self.assertEqual(self.worker.execute('SELECT value FROM processed WHERE op=?', ('one',)).fetchone(), (7,))
        self.assertEqual(self.effects(), [('one', 7), ('one', 7)])

    def test_atomic_receiver_preserves_at_most_once_after_lost_ack(self):
        with self.assertRaises(LostAcknowledgement):
            worker_deliver(self.worker, self.receiver, 'one', 7, True, True)
        self.reopen()
        self.assertEqual(self.effects(), [('one', 7)])
        for _ in range(3):
            worker_deliver(self.worker, self.receiver, 'one', 7, True)
        self.assertEqual(self.effects(), [('one', 7)])
        self.assertEqual(self.worker.execute('SELECT value FROM processed').fetchone(), (7,))

    def test_receiver_interruption_rolls_back_reservation_and_effect(self):
        with self.assertRaises(LostAcknowledgement):
            receiver_apply(self.receiver, 'one', 7, True, True)
        self.reopen()
        self.assertEqual(self.effects(), [])
        self.assertEqual(self.receiver.execute('SELECT COUNT(*) FROM dedup').fetchone()[0], 0)
        worker_deliver(self.worker, self.receiver, 'one', 7, True)
        self.assertEqual(self.effects(), [('one', 7)])

    def test_receiver_rejects_reused_identity_with_changed_payload(self):
        with self.assertRaises(LostAcknowledgement):
            worker_deliver(self.worker, self.receiver, 'one', 7, True, True)
        self.reopen()
        with self.assertRaises(PayloadConflict):
            worker_deliver(self.worker, self.receiver, 'one', 8, True)
        self.assertEqual(self.effects(), [('one', 7)])
        worker_deliver(self.worker, self.receiver, 'two', 8, True)
        self.assertEqual(self.effects(), [('one', 7), ('two', 8)])

    def test_restored_references_are_exact_and_callable(self):
        expected = {
            'consequential-doubt-w4d.md': 'cee40774d80f936b63a855374307b49c09c3941578784ef480acfcd1a67ba7a9',
            'semantic-interoperability.md': 'c4541d30c330418541cf1209cf0c650e08b62c996885bbfc87cacb3c6be78c69',
        }
        text = (OWNER / 'SKILL.md').read_text()
        for name, sha in expected.items():
            self.assertEqual(hashlib.sha256((OWNER / 'references' / name).read_bytes()).hexdigest(), sha)
            self.assertIn('(references/' + name + ')', text)
        self.assertIn('A sufficient direct check needs no additional skill.', text)


if __name__ == '__main__':
    unittest.main()
