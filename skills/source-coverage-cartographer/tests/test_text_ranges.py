import itertools
import pathlib
import sys
import unittest
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'scripts'))
from coverage_projection import project
from test_coverage import doc, target, obs


def ranged_target(id='x', revision='r1', length=10):
    t = target(id, revision)
    t['text_extent'] = {'representation_id':'parser-v1:lines', 'unit':'line', 'total_units':length}
    return t


def part(id, start, end, representation='parser-v1:lines', rev='r1', source='x', surface='index'):
    return obs(id,source,'OPENED_TEXT_RANGE',rev=rev,surface=surface,representation_id=representation,start=start,end=end)


def run(events, targets=None, required=('OPENED_TEXT',), mode='ENUMERATED'):
    return project(doc(targets if targets is not None else [ranged_target()],events,mode,required))


class RangeTests(unittest.TestCase):
    def test_adjacent_ranges_form_complete_text(self):
        r=run([part('a',0,4),part('b',4,10,surface='archive')]);self.assertTrue(r['rows'][0]['stages']['OPENED_TEXT']);self.assertEqual(r['rows'][0]['text_coverage']['missing_ranges'],[])

    def test_overlap_does_not_inflate_coverage(self):
        r=run([part('a',0,5),part('b',2,7)]);self.assertEqual(r['rows'][0]['text_coverage']['covered_units'],7);self.assertEqual(r['rows'][0]['text_coverage']['missing_ranges'],[[7,10]])
        self.assertEqual(r['rows'][0]['next_action'],'FILL_TEXT_GAPS')

    def test_internal_gap_survives(self):
        r=run([part('a',0,4),part('b',5,10)]);self.assertEqual(r['rows'][0]['text_coverage']['missing_ranges'],[[4,5]]);self.assertEqual(r['verdict'],'PARTIAL')

    def test_duplicate_span_does_not_close_gap(self):
        r=run([part('a',0,5),part('b',0,5)]);self.assertEqual(r['rows'][0]['text_coverage']['covered_units'],5)

    def test_different_representation_never_joins(self):
        r=run([part('a',0,5),part('b',5,10,representation='parser-v2:lines')]);self.assertEqual(r['unadmitted_ranges'],['b']);self.assertFalse(r['rows'][0]['stages']['OPENED_TEXT'])

    def test_old_revision_never_joins(self):
        r=run([part('a',0,5),part('b',5,10,rev='r0')]);self.assertEqual(r['outside_candidate_set'],['b']);self.assertFalse(r['rows'][0]['stages']['OPENED_TEXT'])

    def test_out_of_extent_does_not_credit_or_block_other_target(self):
        r=run([part('a',0,11),part('b',0,10,source='y')],[ranged_target(),ranged_target('y')]);self.assertEqual(r['unadmitted_ranges'],['a']);self.assertEqual(r['counts']['opened_text'],1)

    def test_unknown_extent_never_infers_completion(self):
        r=run([part('a',0,100)],[target('x')]);self.assertIsNone(r['rows'][0]['text_coverage']);self.assertEqual(r['counts']['opened_text'],0);self.assertEqual(r['counts']['partial_text'],1)

    def test_partial_basis_not_full_content_check(self):
        r=run([part('a',0,5),part('b',5,10),obs('c','x','CHECKED_CONTENT',basis_id='a',check_id='review-v1')],required=('CHECKED_CONTENT',));self.assertEqual(r['counts']['checked_content'],0);self.assertEqual(r['counts']['opened_text'],1)

    def test_explicit_full_open_retains_coverage(self):
        r=run([part('a',0,5),obs('b','x','OPENED_TEXT',representation_id='parser-v1:lines')]);self.assertEqual(r['counts']['opened_text'],1);self.assertEqual(r['rows'][0]['text_coverage']['missing_ranges'],[])

    def test_full_open_different_representation_not_credited(self):
        r=run([obs('a','x','OPENED_TEXT',representation_id='parser-v2:lines')]);self.assertEqual(r['counts']['opened_text'],0);self.assertIn('a',r['unadmitted_ranges'])

    def test_invalid_range_rejected(self):
        for start,end in [(-1,4),(4,4),(6,5),(False,4),(0,1.5)]:
            with self.subTest(start=start,end=end):
                with self.assertRaises(ValueError): run([part('a',start,end)])

    def test_invalid_extent_rejected(self):
        for length in [0,-1,False,1.2]:
            with self.subTest(length=length):
                with self.assertRaises(ValueError): run([], [ranged_target(length=length)])

    def test_range_plan_identity_changes_with_representation(self):
        a=ranged_target(); b=ranged_target(); b['text_extent']['representation_id']='parser-v2:lines';self.assertNotEqual(run([], [a])['universe_sha256'],run([], [b])['universe_sha256'])

    def test_evidence_change_binds_snapshot(self):
        a=run([part('a',0,5)]);b=run([part('a',0,5),part('b',5,10)]);self.assertEqual(a['universe_sha256'],b['universe_sha256']);self.assertNotEqual(a['observation_set_sha256'],b['observation_set_sha256'])

    def test_denial_on_sibling_surface_does_not_replace_known_gap(self):
        r=run([part('a',0,5),obs('b','x','UNAVAILABLE',surface='archive',reason='DENIED')]);self.assertEqual(r['rows'][0]['next_action'],'FILL_TEXT_GAPS')

    def test_check_requirement_prioritizes_known_gap(self):
        r=run([part('a',0,5)],required=('CHECKED_CONTENT',));self.assertEqual(r['rows'][0]['next_action'],'FILL_TEXT_GAPS')

    def test_text_union_not_raw_original_evidence(self):
        r=run([part('a',0,5),part('b',5,10)],required=('OPENED_ORIGINAL_BYTES',));self.assertEqual(r['counts']['opened_text'],1);self.assertEqual(r['counts']['original_bytes'],0);self.assertEqual(r['verdict'],'PARTIAL')

    def test_exhaustive_union_of_three_unit_intervals(self):
        spans=[(i,j) for i in range(3) for j in range(i+1,4)]
        for mask in itertools.product((False,True),repeat=len(spans)):
            selected=[s for s,yes in zip(spans,mask) if yes];covered=set().union(*(set(range(a,b)) for a,b in selected));r=run([part(str(i),a,b) for i,(a,b) in enumerate(selected)],[ranged_target(length=3)]);x=r['rows'][0]['text_coverage']
            self.assertEqual(x['covered_units'],len(covered));self.assertEqual({i for a,b in x['missing_ranges'] for i in range(a,b)},set(range(3))-covered);self.assertEqual(r['verdict']=='COMPLETE_FOR_DECLARED_REQUIREMENTS',len(covered)==3)

if __name__=='__main__': unittest.main()
