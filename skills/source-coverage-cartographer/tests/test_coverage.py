import copy
import itertools
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'scripts'))
from coverage_projection import project

A = 'a' * 64
B = 'b' * 64

def target(id, revision='r1', sha=None):
    t = {'source_id': id, 'revision': revision}
    if sha is not None: t['expected_sha256'] = sha
    return t

def obs(id, source, kind, rev='r1', surface='index', **kw):
    return dict(observation_id=id, source_id=source, revision=rev, kind=kind,
                surface_id=surface, locator=f'loc:{id}', **kw)

def doc(targets, observations, mode='ENUMERATED', required=('OPENED_ORIGINAL_BYTES',)):
    return {'schema': 1, 'scope_id': 's1', 'snapshot_id': 'v1', 'denominator': mode,
            'manifest_ref': 'manifest:v1', 'required': list(required), 'check_id': 'review-v1',
            'surfaces': [{'surface_id': 'index', 'stop_reason': 'EXHAUSTED_QUERY'},
                         {'surface_id': 'archive', 'stop_reason': 'CAP'}],
            'targets': targets, 'observations': observations}

class CoverageTests(unittest.TestCase):
    def test_duplicate_hits_do_not_inflate(self):
        r = project(doc([target('x'), target('y')], [obs('a','x','SEARCH_HIT'),obs('b','x','SEARCH_HIT',surface='archive')]))
        self.assertEqual(r['counts']['discovered'],1)
        self.assertEqual(r['counts']['observations_in_scope'],2)
        self.assertEqual(r['verdict'],'PARTIAL')

    def test_same_bytes_different_sources_both_remain(self):
        r=project(doc([target('x',sha=A),target('y',sha=A)], [obs('a','x','OPENED_ORIGINAL_BYTES',sha256=A),obs('b','y','OPENED_ORIGINAL_BYTES',sha256=A)]))
        self.assertEqual(r['counts']['original_bytes'],2)
        self.assertEqual(r['counts']['distinct_byte_digests'],1)
        self.assertEqual(len(r['byte_groups'][A]),2)
        self.assertEqual(r['verdict'],'COMPLETE_FOR_DECLARED_REQUIREMENTS')

    def test_same_bytes_does_not_fill_unopened_target(self):
        r=project(doc([target('x',sha=A),target('y',sha=A)],[obs('a','x','OPENED_ORIGINAL_BYTES',sha256=A)]))
        self.assertEqual(r['counts']['original_bytes'],1)
        self.assertEqual(r['rows'][1]['next_action'],'DISCOVER_TARGET')

    def test_old_revision_is_not_current(self):
        r=project(doc([target('x','r2',A)],[obs('a','x','OPENED_ORIGINAL_BYTES',rev='r1',sha256=A)]))
        self.assertEqual(r['counts']['original_bytes'],0)
        self.assertEqual(r['outside_candidate_set'],['a'])

    def test_foreign_source_does_not_displace_missing(self):
        r=project(doc([target('x')],[obs('a','z','OPENED_ORIGINAL_BYTES',sha256=A)]))
        self.assertEqual(r['counts']['discovered'],0)
        self.assertEqual(r['verdict'],'PARTIAL')

    def test_unknown_universe_no_fraction_even_exhausted(self):
        d=doc([target('x')],[obs('a','x','OPENED_ORIGINAL_BYTES',sha256=A)],'UNKNOWN');d['surfaces'][1]['stop_reason']='EXHAUSTED_QUERY'
        r=project(d)
        self.assertIsNone(r['denominator'])
        self.assertIsNone(r['required_fraction'])
        self.assertEqual(r['verdict'],'UNKNOWN_DENOMINATOR')

    def test_unknown_without_manifest_ref(self):
        d=doc([],[],'UNKNOWN');d['manifest_ref']=None
        self.assertEqual(project(d)['verdict'],'UNKNOWN_DENOMINATOR')

    def test_enumerated_requires_manifest(self):
        d=doc([],[]);d['manifest_ref']=None
        with self.assertRaises(ValueError):project(d)

    def test_empty_declared_manifest_not_fake_fraction(self):
        r=project(doc([],[]));self.assertEqual(r['verdict'],'EMPTY_DECLARED_SET');self.assertIsNone(r['required_fraction'])

    def test_hash_conflict_holds_only_affected_revision(self):
        r=project(doc([target('x'),target('y')],[obs('a','x','OPENED_ORIGINAL_BYTES',sha256=A),obs('b','x','OPENED_ORIGINAL_BYTES',sha256=B),obs('c','y','OPENED_ORIGINAL_BYTES',sha256=B)]))
        self.assertEqual(r['counts']['original_bytes'],1)
        self.assertEqual(r['rows'][0]['next_action'],'RECONCILE_REVISION')
        self.assertTrue(r['rows'][1]['meets_required'])

    def test_pinned_hash_mismatch(self):
        r=project(doc([target('x',sha=A)],[obs('a','x','OPENED_ORIGINAL_BYTES',sha256=B)]))
        self.assertEqual(r['rows'][0]['identity_status'],'CONFLICT')
        self.assertFalse(r['rows'][0]['meets_required'])

    def test_matching_hash_cannot_erase_conflict(self):
        r=project(doc([target('x',sha=A)],[obs('a','x','OPENED_ORIGINAL_BYTES',sha256=A),obs('b','x','OPENED_ORIGINAL_BYTES',sha256=B)]))
        self.assertEqual(r['verdict'],'PARTIAL')

    def test_text_and_bytes_are_distinct(self):
        r=project(doc([target('x'),target('y')],[obs('a','x','OPENED_TEXT'),obs('b','y','OPENED_ORIGINAL_BYTES',sha256=A)],required=('OPENED_TEXT','OPENED_ORIGINAL_BYTES')))
        self.assertEqual(r['counts']['opened_text'],1)
        self.assertEqual(r['counts']['original_bytes'],1)
        self.assertEqual(r['counts']['meets_required'],0)

    def test_check_accepts_actual_matching_basis(self):
        r=project(doc([target('x')],[obs('a','x','OPENED_TEXT'),obs('b','x','CHECKED_CONTENT',basis_id='a',check_id='review-v1')],required=('CHECKED_CONTENT',)))
        self.assertEqual(r['counts']['checked_content'],1)
        self.assertEqual(r['verdict'],'COMPLETE_FOR_DECLARED_REQUIREMENTS')
        self.assertEqual(r['counts']['original_bytes'],0)

    def test_check_different_revision_basis_rejected(self):
        r=project(doc([target('x','r2')],[obs('a','x','OPENED_TEXT'),obs('b','x','CHECKED_CONTENT',rev='r2',basis_id='a',check_id='review-v1')],required=('CHECKED_CONTENT',)))
        self.assertEqual(r['counts']['checked_content'],0)
        self.assertIn('b',r['unadmitted_checks'])

    def test_check_for_other_purpose_not_credited(self):
        r=project(doc([target('x')],[obs('a','x','OPENED_TEXT'),obs('b','x','CHECKED_CONTENT',basis_id='a',check_id='another-review')],required=('CHECKED_CONTENT',)))
        self.assertEqual(r['counts']['checked_content'],0)

    def test_check_on_snippet_not_credited(self):
        r=project(doc([target('x')],[obs('a','x','SEARCH_HIT'),obs('b','x','CHECKED_CONTENT',basis_id='a',check_id='review-v1')],required=('CHECKED_CONTENT',)))
        self.assertEqual(r['counts']['checked_content'],0)

    def test_missing_basis_not_credited(self):
        r=project(doc([target('x')],[obs('b','x','CHECKED_CONTENT',basis_id='missing',check_id='review-v1')],required=('CHECKED_CONTENT',)))
        self.assertEqual(r['counts']['checked_content'],0)
        self.assertEqual(r['counts']['discovered'],0)

    def test_conflicted_basis_not_credited(self):
        r=project(doc([target('x',sha=A)],[obs('a','x','OPENED_ORIGINAL_BYTES',sha256=B),obs('b','x','CHECKED_CONTENT',basis_id='a',check_id='review-v1')],required=('CHECKED_CONTENT',)))
        self.assertEqual(r['counts']['checked_content'],0)
        self.assertEqual(r['rows'][0]['next_action'],'RECONCILE_REVISION')

    def test_unavailable_not_unsampled(self):
        r=project(doc([target('x'),target('y')],[obs('a','x','UNAVAILABLE',reason='DENIED')]))
        self.assertEqual(r['rows'][0]['next_action'],'RESOLVE_ACCESS')
        self.assertEqual(r['rows'][1]['next_action'],'DISCOVER_TARGET')
        self.assertEqual(r['counts']['discovered'],0)

    def test_alternate_surface_resolves_obligation_not_old_denial(self):
        r=project(doc([target('x')],[obs('a','x','UNAVAILABLE',reason='DENIED'),obs('b','x','OPENED_ORIGINAL_BYTES',surface='archive',sha256=A)]))
        self.assertTrue(r['rows'][0]['meets_required'])
        self.assertEqual(r['rows'][0]['unavailable_observations'],['a'])

    def test_search_exhaustion_never_implies_required_complete(self):
        d=doc([target('x')],[obs('a','x','SEARCH_HIT')]);d['surfaces'][1]['stop_reason']='EXHAUSTED_QUERY'
        self.assertEqual(project(d)['verdict'],'PARTIAL')

    def test_duplicate_target_rejected(self):
        with self.assertRaises(ValueError):project(doc([target('x'),target('x')],[]))

    def test_duplicate_observation_id_rejected(self):
        with self.assertRaises(ValueError):project(doc([target('x')],[obs('a','x','SEARCH_HIT'),obs('a','x','OPENED_TEXT')]))

    def test_bad_hash_rejected(self):
        with self.assertRaises(ValueError):project(doc([target('x')],[obs('a','x','OPENED_ORIGINAL_BYTES',sha256='bad')]))

    def test_unknown_surface_rejected(self):
        with self.assertRaises(ValueError):project(doc([target('x')],[obs('a','x','SEARCH_HIT',surface='undeclared')]))

    def test_invalid_status_rejected(self):
        with self.assertRaises(ValueError):project(doc([target('x')],[obs('a','x','DONE')]))

    def test_no_mutable_alias_in_result(self):
        d=doc([target('x')],[obs('a','x','OPENED_TEXT')]);r=project(d);before=copy.deepcopy(r);d['surfaces'][0]['stop_reason']='CAP';d['observations'][0]['locator']='changed';self.assertEqual(r,before)

    def test_order_invariance(self):
        d=doc([target('x'),target('y')],[obs('a','x','OPENED_TEXT'),obs('b','x','CHECKED_CONTENT',basis_id='a',check_id='review-v1'),obs('c','y','OPENED_ORIGINAL_BYTES',sha256=A)])
        r=project(d);d['observations'].reverse();d['targets'].reverse();d['surfaces'].reverse();self.assertEqual(project(d),r)

    def test_exhaustive_three_targets_four_states(self):
        for states in itertools.product(('NONE','SEARCH_HIT','OPENED_TEXT','OPENED_ORIGINAL_BYTES'),repeat=3):
            targets=[target(str(i)) for i in range(3)];observations=[obs(str(i),str(i),s,**({'sha256':A} if s=='OPENED_ORIGINAL_BYTES' else {})) for i,s in enumerate(states) if s!='NONE']
            r=project(doc(targets,observations))
            count=states.count('OPENED_ORIGINAL_BYTES');self.assertEqual(r['counts']['original_bytes'],count)
            self.assertEqual(r['verdict']=='COMPLETE_FOR_DECLARED_REQUIREMENTS',count==3)
            self.assertEqual(r['counts']['distinct_byte_digests'],int(count>0))

if __name__=='__main__': unittest.main()
