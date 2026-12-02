"""Finite fictional lifecycle witness, not a real policy engine or deployment tool."""
import unittest
from dataclasses import dataclass, replace


@dataclass(frozen=True)
class Record:
    revision: int = 2
    title: str = 'same'
    note: str | None = 'retain'
    protected: str = 'new-field'


@dataclass(frozen=True)
class Grant:
    actor: str = 'editor'
    resource: str = 'r1'
    contract: str = 'v2'
    revision: int = 2
    active: bool = True


def patch_record(record, grant, actor, resource, contract, revision, changes):
    # Declared in-memory atomic model; real enforcement needs a transaction.
    if (not grant.active or (actor, resource, contract, revision) !=
            (grant.actor, grant.resource, grant.contract, grant.revision) or
            revision != record.revision or not changes.keys() <= {'title', 'note'}):
        return 'DENIED', record, ()
    return 'APPLIED', replace(record, revision=revision + 1, **changes), ('effect',)


@dataclass(frozen=True)
class Run:
    artifact: str = 'artifact2'
    tree: str = 'tree2'
    workflow: str = 'workflow2'
    event: str = 'pull_request'
    attempt: int = 2
    jobs: tuple = (('auth-negative', 'success'), ('migration', 'success'))
    overall: str = 'success'


def ci_ok(run):
    if (run.artifact, run.tree, run.workflow, run.event, run.attempt) != (
            'artifact2', 'tree2', 'workflow2', 'pull_request', 2):
        return False
    jobs = dict(run.jobs)
    return (run.overall == 'success' and len(jobs) == len(run.jobs) and
            all(jobs.get(k) == 'success' for k in ('auth-negative', 'migration')))


@dataclass(frozen=True)
class Observation:
    artifact: str = 'artifact2'
    environment: str = 'staging'
    cohort: str = 'protected'
    attempt: str = 'a'
    outcome: str = 'ok'


def observe(rows, expected=('a', 'b')):
    # The expected set is independently supplied, not inferred from received logs.
    seen = {}
    for row in rows:
        if (row.artifact, row.environment, row.cohort) != ('artifact2', 'staging', 'protected'):
            continue
        if row.attempt not in expected:
            continue
        if row.outcome not in ('ok', 'error') or (row.attempt in seen and seen[row.attempt] != row.outcome):
            return 'UNKNOWN'
        seen[row.attempt] = row.outcome
    if 'error' in seen.values():
        return 'FAILURE'
    if not expected or set(seen) != set(expected):
        return 'UNKNOWN'
    return 'KNOWN_ZERO_FAILURES'


def legacy_overwrite(record, title):
    return {'revision': record.revision + 1, 'title': title}


def backward_write_compatible(record, after):
    return (isinstance(after, Record) and after.revision == record.revision + 1
            and after.protected == record.protected and after.note == record.note)


def eligible(run, rows, authorized, recovery_safe, old_effect):
    return (ci_ok(run) and observe(rows) == 'KNOWN_ZERO_FAILURES' and
            authorized is True and recovery_safe is True and old_effect == 'RECONCILED')


class LifecycleComposition(unittest.TestCase):
    def setUp(self):
        self.record = Record()
        self.grant = Grant()
        self.rows = [Observation(), Observation(attempt='b')]

    def test_valid_patch_preserves_new_protected_field(self):
        state, after, effects = patch_record(self.record, self.grant, 'editor', 'r1', 'v2', 2, {'title': 'changed'})
        self.assertEqual((state, after.title, after.protected, effects), ('APPLIED', 'changed', 'new-field', ('effect',)))

    def test_denial_does_not_mutate_or_emit_effect(self):
        for g, actor, resource, contract, rev, changes in [
            (replace(self.grant, active=False), 'editor', 'r1', 'v2', 2, {'title': 'x'}),
            (self.grant, 'other', 'r1', 'v2', 2, {'title': 'x'}),
            (self.grant, 'editor', 'r2', 'v2', 2, {'title': 'x'}),
            (self.grant, 'editor', 'r1', 'v3', 2, {'title': 'x'}),
            (self.grant, 'editor', 'r1', 'v2', 1, {'title': 'x'}),
            (self.grant, 'editor', 'r1', 'v2', 2, {'protected': 'x'}),
        ]:
            self.assertEqual(patch_record(self.record, g, actor, resource, contract, rev, changes), ('DENIED', self.record, ()))

    def test_equal_title_does_not_validate_old_revision(self):
        self.assertEqual(patch_record(self.record, replace(self.grant, revision=1), 'editor', 'r1', 'v2', 1, {'title': 'same'}), ('DENIED', self.record, ()))

    def test_ci_current_positive_and_stale_green(self):
        self.assertTrue(ci_ok(Run()))
        for field, value in [('artifact', 'artifact1'), ('tree', 'tree1'), ('workflow', 'workflow1'), ('event', 'push'), ('attempt', 1)]:
            stale = replace(Run(), **{field: value})
            self.assertEqual(stale.overall, 'success')
            self.assertFalse(ci_ok(stale))

    def test_green_summary_does_not_replace_required_job(self):
        for outcome in ('skipped', 'cancelled', 'failure', 'not_run'):
            self.assertFalse(ci_ok(replace(Run(), jobs=(('auth-negative', outcome), ('migration', 'success')))))
        self.assertFalse(ci_ok(replace(Run(), jobs=(('migration', 'success'),))))
        self.assertFalse(ci_ok(replace(Run(), jobs=Run().jobs + (('auth-negative', 'success'),))))

    def test_unrelated_job_does_not_invalidate_current_required_checks(self):
        self.assertTrue(ci_ok(replace(Run(), jobs=Run().jobs + (('optional', 'skipped'),))))

    def test_zero_failure_needs_matched_coverage(self):
        self.assertEqual(observe(self.rows), 'KNOWN_ZERO_FAILURES')
        self.assertEqual(observe([]), 'UNKNOWN')
        self.assertEqual(observe(self.rows[:1]), 'UNKNOWN')
        self.assertEqual(observe([], expected=()), 'UNKNOWN')
        self.assertEqual(observe([replace(x, artifact='artifact1') for x in self.rows]), 'UNKNOWN')
        self.assertEqual(observe([replace(x, cohort='other') for x in self.rows]), 'UNKNOWN')

    def test_observation_duplicate_conflict_and_failure(self):
        self.assertEqual(observe([self.rows[0], self.rows[0]]), 'UNKNOWN')
        self.assertEqual(observe(self.rows + [self.rows[0]]), 'KNOWN_ZERO_FAILURES')
        self.assertEqual(observe(self.rows + [replace(self.rows[0], outcome='error')]), 'UNKNOWN')
        self.assertEqual(observe([replace(self.rows[0], outcome='error')]), 'FAILURE')

    def test_omitted_note_and_explicit_null_are_distinct(self):
        args = (self.record, self.grant, 'editor', 'r1', 'v2', 2)
        self.assertEqual(patch_record(*args, {'title': 'new'})[1].note, 'retain')
        self.assertIsNone(patch_record(*args, {'note': None})[1].note)

    def test_old_read_compatibility_is_not_old_write_compatibility(self):
        after = legacy_overwrite(self.record, 'same')
        self.assertEqual(after['title'], self.record.title)
        self.assertFalse(backward_write_compatible(self.record, after))
        good = patch_record(self.record, self.grant, 'editor', 'r1', 'v2', 2, {'title': 'same'})[1]
        self.assertTrue(backward_write_compatible(self.record, good))

    def test_rollback_preserves_intervening_protected_write(self):
        later = replace(self.record, protected='later-valid-write')
        after = patch_record(later, self.grant, 'editor', 'r1', 'v2', 2, {'title': 'same'})[1]
        self.assertTrue(backward_write_compatible(later, after))
        self.assertFalse(backward_write_compatible(later, replace(after, protected='new-field')))

    def test_all_required_evidence_and_authority_not_one_green_signal(self):
        self.assertTrue(eligible(Run(), self.rows, True, True, 'RECONCILED'))
        for args in [(replace(Run(), tree='old'), self.rows, True, True, 'RECONCILED'),
                     (Run(), [], True, True, 'RECONCILED'),
                     (Run(), self.rows, False, True, 'RECONCILED'),
                     (Run(), self.rows, True, False, 'RECONCILED'),
                     (Run(), self.rows, True, True, 'UNKNOWN')]:
            self.assertFalse(eligible(*args))


if __name__ == '__main__':
    unittest.main()
