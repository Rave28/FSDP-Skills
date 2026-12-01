import copy
import itertools
import json
import tempfile
import unittest
from pathlib import Path
from inspect_lineage import inspect, load, Invalid


def segment(branch, source, parent=None, cutoff=None, relation='CONTINUES', state='ESTABLISHED', project='P'):
    return {'project_id':project,'branch_id':branch,'source_ref':source,'revision':'r1','span':[1,4],
            'observed_ranges':[[1,4]],'access':'OPENED','origin':'LINKED' if parent else 'ROOT_RECORDED',
            'predecessor':{'parent':parent,'through':cutoff,'relation':relation,'evidence_state':state,
                           'anchor':'declared synthetic anchor'} if parent else None}


def fixture():
    return {'schema_version':1,'project_id':'P','target_segment':'B2','target_through':4,
            'segments':{'A':segment('main','source-A'),
                        'B1':segment('B','source-B1','A',2,'FORKED_FROM'),
                        'B2':segment('B','source-B2','B1',3),
                        'C':segment('C','source-C','A',4,'FORKED_FROM'),
                        'foreign':segment('B','source-foreign',project='Q')},'records':[]}


def classify(d, seg, pos, role='LINEAGE'):
    d['records']=[{'id':'r','segment':seg,'position':pos,'role':role}]
    return inspect(d)['records'][0]['classification']


class LineageTests(unittest.TestCase):
    def test_current(self): self.assertEqual(classify(fixture(),'B2',4),'WITHIN_DECLARED_PREFIX')
    def test_parent_prefix(self): self.assertEqual(classify(fixture(),'A',2),'WITHIN_DECLARED_PREFIX')
    def test_parent_postfork(self): self.assertEqual(classify(fixture(),'A',3),'AFTER_DECLARED_CUTOFF')
    def test_continuation_cutoff(self): self.assertEqual(classify(fixture(),'B1',4),'AFTER_DECLARED_CUTOFF')
    def test_sibling_not_ancestry(self): self.assertEqual(classify(fixture(),'C',1),'OUTSIDE_DECLARED_LINEAGE')
    def test_same_project_dependency(self): self.assertEqual(classify(fixture(),'C',1,'DEPENDENCY_CANDIDATE'),'SEPARATE_ADMISSION_REQUIRED')
    def test_postfork_governing_rule(self): self.assertEqual(classify(fixture(),'A',4,'GOVERNING_CANDIDATE'),'SEPARATE_ADMISSION_REQUIRED')
    def test_foreign(self): self.assertEqual(classify(fixture(),'foreign',1,'DEPENDENCY_CANDIDATE'),'OUTSIDE_PROJECT')
    def test_history(self): self.assertEqual(classify(fixture(),'A',4,'HISTORY'),'HISTORICAL_ONLY')
    def test_target_cutoff(self):
        d=fixture();d['target_through']=2
        self.assertEqual(classify(d,'B2',3),'AFTER_DECLARED_CUTOFF')
    def test_unobserved(self):
        d=fixture(); d['segments']['A'].update(access='DENIED',observed_ranges=[])
        self.assertEqual(classify(d,'A',1),'SOURCE_NOT_OBSERVED')
        self.assertFalse(inspect(d)['declared_prefix_fully_observed_to_recorded_root'])
    def test_partial_prefix_still_sufficient_for_declared_cutoff(self):
        d=fixture(); d['segments']['A'].update(access='PARTIAL',observed_ranges=[[1,2]])
        self.assertTrue(inspect(d)['declared_prefix_fully_observed_to_recorded_root'])
    def test_partial_gap(self):
        d=fixture();d['segments']['B1'].update(access='PARTIAL',observed_ranges=[[1,1],[3,4]])
        self.assertEqual(inspect(d)['chain_current_to_ancestors'][1]['missing_ranges_in_prefix'],[[2,2]])
        self.assertEqual(classify(d,'B1',2),'SOURCE_NOT_OBSERVED')
    def test_candidate_edge(self):
        for state in ['CANDIDATE','REPORTED','DISPUTED']:
            d=fixture();d['segments']['B1']['predecessor']['evidence_state']=state
            self.assertEqual(classify(d,'A',1),'OUTSIDE_DECLARED_LINEAGE')
            self.assertEqual(inspect(d)['termination']['status'],'UNRESOLVED_PREDECESSOR')
    def test_unknown_origin(self):
        d=fixture();d['segments']['A']['origin']='UNKNOWN'
        self.assertFalse(inspect(d)['declared_prefix_fully_observed_to_recorded_root'])
    def test_cycle(self):
        d=fixture();d['segments']['A'].update(origin='LINKED',predecessor={'parent':'B2','through':1,'relation':'FORKED_FROM','evidence_state':'ESTABLISHED','anchor':'cycle'})
        with self.assertRaises(Invalid):inspect(d)
    def test_branch_mismatch(self):
        d=fixture();d['segments']['B1']['predecessor']['relation']='CONTINUES'
        with self.assertRaises(Invalid):inspect(d)
    def test_cross_project_edge(self):
        d=fixture();d['segments']['B1']['predecessor']['parent']='foreign'
        with self.assertRaises(Invalid):inspect(d)
    def test_bad_cutoff(self):
        d=fixture();d['segments']['B1']['predecessor']['through']=5
        with self.assertRaises(Invalid):inspect(d)
    def test_bool_position(self):
        d=fixture();d['target_through']=True
        with self.assertRaises(Invalid):inspect(d)
    def test_no_fake_opened_ranges(self):
        d=fixture();d['segments']['A']['access']='DENIED'
        with self.assertRaises(Invalid):inspect(d)
    def test_missing_parent(self):
        d=fixture();d['segments']['B1']['predecessor']['parent']='unknown'
        with self.assertRaises(Invalid):inspect(d)
    def test_duplicate_json(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'d.json';p.write_text('{"a":1,"a":2}')
            with self.assertRaises(Invalid):load(p)
    def test_nonfinite(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'d.json';p.write_text('{"a":NaN}')
            with self.assertRaises(Invalid):load(p)
    def test_no_claim_of_authentication(self):
        r=inspect(fixture())
        for k in ['ancestry_authenticated','semantic_admission_verified','authority_verified','native_history_complete_verified','action_readiness_verified']:
            self.assertIs(r[k],False)
    def test_exhaustive_cutoffs(self):
        # 64 cutoff combinations, 12 observed positions each = 768 classifications.
        count=0
        for a,b,c in itertools.product(range(1,5),repeat=3):
            d=fixture();d['segments']['B1']['predecessor']['through']=a
            d['segments']['B2']['predecessor']['through']=b;d['target_through']=c
            d['records']=[{'id':f'{s}-{i}','segment':s,'position':i,'role':'LINEAGE'} for s in ['A','B1','B2'] for i in range(1,5)]
            expected=['WITHIN_DECLARED_PREFIX' if i<=cut else 'AFTER_DECLARED_CUTOFF' for cut in [a,b,c] for i in range(1,5)]
            self.assertEqual([r['classification'] for r in inspect(d)['records']],expected)
            count+=len(expected)
        self.assertEqual(count,768)


if __name__=='__main__': unittest.main()
