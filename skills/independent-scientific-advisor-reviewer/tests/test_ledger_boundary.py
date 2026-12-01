"""Public structural checks; neither a scientific referee nor model trial."""
import importlib.util
from pathlib import Path
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / 'scripts' / 'validate_claim_ledger.py'
spec = importlib.util.spec_from_file_location('ledger_guard', SCRIPT)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def record(label='AUTHOR-REPORTED', **changes):
    r = dict(id='C1', proposition='Claim under stated assumptions', assumptions=['Finite model'],
             evidence_label=label, evidence='Source report only', source='Synthetic source v1',
             status='PARTIAL', severity='MAJOR', closure_test='Inspect original proof', decision='HOLD')
    r.update(changes)
    return dict(project='Public fixture', version='v1', claims=[r])


class LedgerBoundaryTests(unittest.TestCase):
    def test_legacy_author_reported_retained(self):
        self.assertEqual(module.validate(record()), [])

    def test_current_reader_source_reported_supported(self):
        self.assertEqual(module.validate(record('SOURCE-REPORTED')), [])

    def test_malformed_unhashable_id_reports_issues(self):
        self.assertTrue(module.validate(record(id=['not a string'])))

    def test_malformed_unhashable_label_reports_issues(self):
        self.assertTrue(module.validate(record(evidence_label=['not a label'])))

    def test_unknown_evidence_label_not_promoted(self):
        self.assertTrue(module.validate(record('CERTIFIED ORIGINAL')))

    def test_missing_scope_not_accepted(self):
        p = record(); del p['claims'][0]['source']
        self.assertTrue(module.validate(p))


if __name__ == '__main__':
    unittest.main()
