import contextlib
from copy import deepcopy
import io
import json
from pathlib import Path
import random
import tempfile
import unittest

from corpus_guard import audit, exact_key, load_rows, main, split_rows, write_new


def seed(rid='s1', text='Identify an ambiguous supplier specification.', family=None):
    return dict(id=rid, text=text, family_id=family or rid, root_seed_ids=[rid],
                parent_ids=[], generation_round=0, split='unassigned', source_kind='seed',
                label_status='unverified', label=None, evidence_refs=[],
                generator=dict(model='fixture', prompt_id='seed', run_id='test'))


def child(parent, rid='c1'):
    row = deepcopy(parent)
    row.update(id=rid, text='Prepare a draft asking which voltage is required.',
               parent_ids=[parent['id']], generation_round=parent['generation_round']+1,
               source_kind='synthetic')
    return row


class GuardTests(unittest.TestCase):
    def test_valid_seed_is_limited_pass(self):
        result = audit([seed()])
        self.assertEqual(result['status'], 'PASS_WITH_LIMITATIONS')
        self.assertTrue(result['warnings'])

    def test_valid_descendant(self):
        row = seed()
        self.assertFalse(audit([row, child(row)])['errors'])

    def test_empty(self):
        self.assertEqual(audit([])['status'], 'FAIL')

    def test_unknown_field(self):
        row = seed(); row['probability'] = .01
        self.assertTrue(audit([row])['errors'])

    def test_invalid_nested_metadata(self):
        row = seed(); row['generator']['extra'] = True
        self.assertTrue(audit([row])['errors'])

    def test_boolean_round_rejected(self):
        row = seed(); row['generation_round'] = False
        self.assertTrue(audit([row])['errors'])

    def test_unhashable_split_handled(self):
        row = seed(); row['split'] = []
        self.assertTrue(audit([row])['errors'])

    def test_nan_label_rejected(self):
        row = seed(); row['label'] = float('nan')
        self.assertTrue(audit([row])['errors'])

    def test_duplicate_id(self):
        self.assertTrue(audit([seed(), seed(text='A different task')])['errors'])

    def test_exact_duplicate_unicode_whitespace(self):
        self.assertEqual(exact_key('e\u0301  x\n y'), exact_key('é x y'))
        self.assertTrue(audit([seed(), seed('s2', 'Identify  an ambiguous supplier specification.')])['errors'])

    def test_mathematical_case_preserved(self):
        self.assertNotEqual(exact_key('A+a'), exact_key('a+a'))

    def test_missing_parent(self):
        row = seed(); c = child(row); c['parent_ids'] = ['absent']
        self.assertTrue(audit([row, c])['errors'])

    def test_parent_round_cycle(self):
        row = seed(); c = child(row); c['parent_ids'] = ['c1']
        self.assertTrue(audit([row, c])['errors'])

    def test_wrong_root_union(self):
        row = seed(); other = seed('s2','A separate task'); c = child(row)
        c['root_seed_ids'] = ['s2']
        self.assertTrue(audit([row, other, c])['errors'])

    def test_root_not_seed(self):
        row = seed(); c = child(row); c['root_seed_ids'] = ['c1']
        self.assertTrue(audit([row,c])['errors'])

    def test_seed_invalid_ancestry(self):
        row = seed(); row['parent_ids'] = ['s1']
        self.assertTrue(audit([row])['errors'])

    def test_label_needs_evidence(self):
        row = seed(); row.update(label_status='verified', label=False)
        self.assertTrue(audit([row])['errors'])
        row['evidence_refs'] = ['validator/artifact.json']
        self.assertFalse(audit([row])['errors'])

    def test_not_applicable_null(self):
        row = seed(); row.update(label_status='not_applicable', label='answer')
        self.assertTrue(audit([row])['errors'])

    def test_ancestry_leakage_across_new_family(self):
        row = seed(); row['split'] = 'train'; c = child(row)
        c.update(family_id='renamed', split='test')
        self.assertTrue(audit([row,c])['errors'])

    def test_family_leakage_between_seeds(self):
        a=seed(); b=seed('s2','A different query', a['family_id'])
        a['split']='train'; b['split']='test'
        self.assertTrue(audit([a,b])['errors'])

    def test_partial_assignment_rejected(self):
        row=seed(); c=child(row); c['split']='train'
        self.assertTrue(audit([row,c])['errors'])

    def test_split_deterministic_and_order_invariant(self):
        rows=[seed(f's{i}',f'Unique case number {i}') for i in range(30)]
        a=split_rows(rows); b=split_rows(list(reversed(rows)))
        self.assertEqual({r['id']:r['split'] for r in a}, {r['id']:r['split'] for r in b})
        self.assertTrue(all(r['split']=='unassigned' for r in rows))

    def test_connected_union(self):
        a=seed(); b=seed('s2','Independent seed'); c=child(a)
        c.update(parent_ids=['s1','s2'],root_seed_ids=['s1','s2'])
        result=split_rows([a,b,c])
        self.assertEqual(len({r['split'] for r in result}),1)
        report=audit(result)
        self.assertEqual(report['declared_lineage_groups'],1)
        self.assertTrue(any('empty split' in w for w in report['warnings']))

    def test_frozen_split_refused(self):
        row=seed(); row['split']='test'
        with self.assertRaises(ValueError): split_rows([row])

    def test_lexical_near_only_warning(self):
        a=seed(text='Ask which voltage the supplier is able to provide today')
        b=seed('s2','Ask which voltage the supplier is able to provide tomorrow')
        result=audit([a,b],near_threshold=.7)
        self.assertFalse(result['errors']); self.assertTrue(result['lexical_near_pairs'])

    def test_scan_skip_explicit(self):
        self.assertEqual(audit([seed()],near_limit=0)['near_scan'],'skipped')

    def test_near_report_bounded_without_hiding_count(self):
        rows=[seed(f's{i}',f'Ask which voltage the supplier can provide now {i}') for i in range(30)]
        result=audit(rows, near_threshold=.5)
        self.assertEqual(result['lexical_near_pair_count'],435)
        self.assertEqual(len(result['lexical_near_pairs']),200)
        self.assertTrue(result['near_pairs_truncated'])

    def test_seeded_10000_lineage_mutations(self):
        rng=random.Random(20261027)
        for i in range(10000):
            a=seed(f'a{i}',f'Source context {i}'); b=seed(f'b{i}',f'Other context {i}')
            parent=rng.choice([a,b]); c=child(parent, f'c{i}')
            mutation=i % 5
            if mutation == 1:
                parent['split']='train'; c['split']='test'
            elif mutation == 2:
                c['root_seed_ids']=[b['id'] if parent is a else a['id']]
            elif mutation == 3:
                c['generation_round']=0
            elif mutation == 4:
                c['text']=parent['text']
            result=audit([a,b,c],near_limit=0)
            self.assertEqual(bool(result['errors']), mutation != 0, f'case {i}')

    def test_bad_json_duplicate_keys_and_nan(self):
        with tempfile.TemporaryDirectory() as td:
            path=Path(td)/'bad.jsonl'
            for content in ('{"id":1,"id":2}\n','{"label":NaN}\n','\n'):
                path.write_text(content)
                with self.assertRaises(ValueError): load_rows(path)

    def test_no_overwrite(self):
        with tempfile.TemporaryDirectory() as td:
            path=Path(td)/'out.json'; path.write_text('preserved')
            with self.assertRaises(FileExistsError): write_new(path,'replacement')
            self.assertEqual(path.read_text(),'preserved')

    def test_cli_audit_and_split(self):
        with tempfile.TemporaryDirectory() as td, contextlib.redirect_stdout(io.StringIO()):
            base=Path(td); inp=base/'corpus.jsonl'; rep=base/'audit.json'; out=base/'split.jsonl'
            inp.write_text(json.dumps(seed(),ensure_ascii=False)+'\n')
            self.assertEqual(main(['audit','--input',str(inp),'--report',str(rep)]),0)
            self.assertEqual(len(json.loads(rep.read_text())['input_sha256']),64)
            self.assertEqual(main(['split','--input',str(inp),'--output',str(out)]),0)
            self.assertNotEqual(load_rows(out)[0]['split'],'unassigned')


if __name__ == '__main__':
    unittest.main()
