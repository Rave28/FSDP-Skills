"""Declared finite contrasts, not automatic historical or linguistic interpretation."""
import copy
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LANG = ROOT / 'skills/linguistic-structure-and-meaning'
COLL = ROOT / 'skills/scientific-cultural-collection-stewardship'
sys.path[:0] = [str(LANG / 'scripts'), str(COLL / 'scripts')]
from language import run
from preview_export import export


def fixture():
    return json.loads((COLL / 'examples/rain-gauge-catalog.json').read_text())


def scope(views, collapse=False):
    """Quantify over exact displayed record IDs, or the deliberately bad title key."""
    rows = [(audience, item['title'] if collapse else item['record'])
            for audience, view in views.items() for item in view['display_preview']]
    return [e['truth'] for e in run({
        'mode': 'scope', 'domain_x': sorted(views),
        'domain_y': sorted({y for _, y in rows}),
        'patterns': [[['forall', 'x'], ['exists', 'y']],
                     [['exists', 'y'], ['forall', 'x']]],
        'relation': [list(p) for p in sorted(set(rows))],
    })['evaluations']]


class MeaningAndProvenance(unittest.TestCase):
    def test_shared_title_is_not_shared_record(self):
        # Two declared audience-specific previews, not real access grants.
        a = fixture()
        b = copy.deepcopy(a)
        a['exhibit'] = [{'record': 'gauge', 'fields': []}]
        b['exhibit'] = [{'record': 'photo', 'fields': []}]
        next(r for r in b['records'] if r['id'] == 'photo')['title'] = 'Rain gauge No. 4'
        views = {'A': export(a), 'B': export(b)}
        self.assertEqual(scope(views), [True, False])
        self.assertEqual(scope(views, collapse=True), [True, True])
        self.assertEqual(views['B']['display_preview'][0]['category'], 'Digital representation')

    def test_same_record_different_date_role_not_conflict(self):
        d = fixture()
        # A date of accession does not contradict a date of manufacture.
        d['assertions'][1]['field'] = 'accession_year'
        d['exhibit'][0]['fields'] = ['manufacture_year', 'accession_year']
        fields = export(d)['display_preview'][0]['fields']
        self.assertEqual([(f['field'], f['status']) for f in fields],
                         [('manufacture_year', 'RECORDED'), ('accession_year', 'RECORDED')])
        self.assertIn('1962', fields[0]['text'])
        self.assertIn('1964', fields[1]['text'])
        d['assertions'][1]['field'] = 'manufacture_year'
        self.assertEqual(export(d)['display_preview'][0]['fields'][0]['status'], 'DISPUTED')

    def test_private_conflict_and_admitted_conflict_are_distinct(self):
        d = fixture()
        d['assertions'][1]['field'] = 'accession_year'
        before = export(d)
        d['assertions'].append({'id': 'fresh', 'subject': 'gauge', 'source': 'private_note',
                                'field': 'manufacture_year', 'value': '2099', 'kind': 'reported'})
        self.assertEqual(export(d), before)
        # Explicit changed declared metadata scope, not publication authorization.
        next(r for r in d['records'] if r['id'] == 'private_note')['preview_scopes'] = ['preview_metadata']
        after = export(d)
        self.assertNotEqual(before['display_sha256'], after['display_sha256'])
        self.assertEqual(after['display_preview'][0]['fields'][0]['status'], 'DISPUTED')
        self.assertIsNone(after['display_preview'][1]['media'])
        self.assertEqual(after['authority'], 'PREVIEW_ONLY_NOT_PUBLICATION')

    def test_revocation_changes_consumer_revision_and_preserves_original(self):
        d = fixture()
        before = export(d)
        next(r for r in d['records'] if r['id'] == 'photo')['preview_scopes'] = []
        after = export(d)
        self.assertNotEqual(before['display_sha256'], after['display_sha256'])
        self.assertIsNone(after['display_preview'][0]['media'])
        self.assertEqual(before['display_preview'][0]['fields'], after['display_preview'][0]['fields'])
        self.assertEqual(after['display_preview'][0]['category'], 'Object')
        self.assertEqual(after['display_preview'][2]['category'], 'Model output')


if __name__ == '__main__':
    unittest.main()
