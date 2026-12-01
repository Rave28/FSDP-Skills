import copy
import itertools
import pathlib
import sys
import unittest
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'scripts'))
from lineage import project

TARGET={'claim_id':'c','scope':'population=A; period=1; endpoint=X; status=measurement'}

def root(i, origin=None, assumptions=(), **overrides):
    v={'id':i,'kind':'original','source':{'locator':'archive/'+i,'revision':'r1','sha256':('a' if i=='a' else 'b')*64},'inspection':'OPENED_ORIGINAL','origin_id':origin or i,'parents':[],'assumptions':list(assumptions),'dependencies_complete':True}
    v.update(overrides);return v

def report(i, parents, assumptions=(), **overrides):
    v={'id':i,'kind':'derived','source':{'locator':'report/'+i,'revision':'r1','sha256':'c'*64},'inspection':'OPENED_ORIGINAL','parents':parents,'assumptions':list(assumptions),'dependencies_complete':True}
    v.update(overrides);return v

def case(nodes, candidates=None):
    return {'target':copy.deepcopy(TARGET),'nodes':nodes,'candidates':candidates if candidates is not None else [{'node_id':n['id'],'target':copy.deepcopy(TARGET),'relation':'SUPPORTS'} for n in nodes]}

def pair(x, y, **kwargs):
    return project(case([x,y],**kwargs))['pairs'][0]

class LineageTests(unittest.TestCase):
    def test_same_origin_copies(self):
        self.assertEqual(pair(root('a','r'),root('b','r'))['status'],'SHARED_ORIGIN')
    def test_shared_assumption_distinct_origins(self):
        p=pair(root('a',assumptions=['cal']),root('b',assumptions=['cal']))
        self.assertEqual(p['status'],'SHARED_ASSUMPTION');self.assertEqual(p['shared_assumptions'],['cal'])
    def test_disjoint_declared_dependencies(self):
        self.assertEqual(pair(root('a'),root('b'))['status'],'DECLARED_DISJOINT')
    def test_identical_bytes_distinct_origins_not_proven(self):
        a=root('a');b=root('b');b['source']['sha256']=a['source']['sha256']
        self.assertEqual(pair(a,b)['status'],'IDENTICAL_BYTES_ORIGIN_UNRESOLVED')
    def test_transitive_copy(self):
        d=case([root('a'),report('b',['a']),report('c',['b'])]);r=project(d)
        self.assertEqual(r['lineages']['c']['origins'],['a']);self.assertEqual(len(r['pairs']),3)
        self.assertTrue(all(p['status']=='SHARED_ORIGIN' for p in r['pairs']))
    def test_transitive_shared_assumption(self):
        nodes=[root('a',assumptions=['oracle']),root('b',assumptions=['oracle']),report('c',['a']),report('d',['b'])]
        r=project(case(nodes,[{'node_id':i,'target':TARGET,'relation':'SUPPORTS'} for i in ['c','d']]))
        self.assertEqual(r['pairs'][0]['status'],'SHARED_ASSUMPTION')
    def test_multiple_parents_union(self):
        r=project(case([root('a'),root('b'),report('c',['a','b'])]));self.assertEqual(r['lineages']['c']['origins'],['a','b'])
    def test_missing_parent_keeps_known_origin(self):
        r=project(case([root('a'),report('b',['a','missing'])]));p=r['pairs'][0]
        self.assertEqual(p['status'],'SHARED_ORIGIN');self.assertFalse(p['complete']);self.assertIn('missing',r['lineages']['b']['missing_nodes'])
    def test_incomplete_lineage_no_disjoint(self):
        self.assertEqual(pair(root('a',dependencies_complete=False),root('b'))['status'],'UNRESOLVED')
    def test_reported_only_no_disjoint(self):
        self.assertEqual(pair(root('a',inspection='REPORTED_ONLY'),root('b'))['status'],'UNRESOLVED')
    def test_summary_open_not_raw_observation(self):
        r=project(case([root('a',inspection='REPORTED_ONLY'),report('b',['a'])]));self.assertFalse(r['lineages']['b']['complete'])
    def test_unknown_origin_no_disjoint(self):
        self.assertEqual(pair(root('a',origin_id=None),root('b'))['status'],'UNRESOLVED')
    def test_cycle_rejected(self):
        with self.assertRaises(ValueError): project(case([report('a',['b']),report('b',['a'])]))
    def test_duplicate_id_rejected(self):
        with self.assertRaises(ValueError): project(case([root('a'),root('a')]))
    def test_derived_without_parents_incomplete(self):
        self.assertFalse(project(case([report('a',[])]))['lineages']['a']['complete'])
    def test_scope_mismatch_excluded(self):
        d=case([root('a'),root('b')]);d['candidates'][1]['target']['scope']='different'
        r=project(d);self.assertEqual(r['pairs'],[]);self.assertEqual(r['excluded'][0]['reason'],'TARGET_MISMATCH')
    def test_counterevidence_not_support_pair(self):
        d=case([root('a'),root('b')]);d['candidates'][1]['relation']='CONTRADICTS';r=project(d)
        self.assertEqual(r['pairs'][0]['relation_pair'],['SUPPORTS','CONTRADICTS']);self.assertEqual(r['support_only_disjoint_pairs'],[])
    def test_overlap_not_equivalence(self):
        nodes=[root('a'),root('b'),report('ab',['a','b'])];r=project(case(nodes));p={tuple(x['nodes']):x['status'] for x in r['pairs']}
        self.assertEqual(p[('a','b')],'DECLARED_DISJOINT');self.assertEqual(p[('a','ab')],'SHARED_ORIGIN');self.assertEqual(p[('ab','b')],'SHARED_ORIGIN')
    def test_order_invariant(self):
        d=case([root('a'),root('b'),report('c',['a','b'])]);r=project(d);d['nodes'].reverse();d['candidates'].reverse();self.assertEqual(r,project(d))
    def test_revision_changes_fingerprint(self):
        d=case([root('a'),root('b')]);a=project(d)['projection_sha256'];d['nodes'][0]['source']['revision']='r2';self.assertNotEqual(a,project(d)['projection_sha256'])
    def test_unrelated_node_does_not_change_projection(self):
        d=case([root('a'),root('b')]);a=project(d);d['nodes'].append(root('z'));self.assertEqual(a,project(d))
    def test_output_detached(self):
        d=case([root('a')]);r=project(d);d['target']['scope']='different';self.assertEqual(r['target'],TARGET)
    def test_no_automatic_truth_verdict(self):
        r=project(case([root('a'),root('b')]));self.assertNotIn('claim_verdict',r);self.assertFalse(r['authenticates_evidence'])
    def test_invalid_digest(self):
        a=root('a');a['source']['sha256']='not-a-digest'
        with self.assertRaises(ValueError): project(case([a]))
    def test_invalid_bool(self):
        with self.assertRaises(ValueError):project(case([root('a',dependencies_complete='true')]))
    def test_unknown_candidate(self):
        d=case([root('a')]);d['candidates'][0]['node_id']='missing';self.assertEqual(project(d)['excluded'][0]['reason'],'NODE_UNAVAILABLE')
    def test_duplicate_candidate_rejected(self):
        d=case([root('a')]);d['candidates'].append(copy.deepcopy(d['candidates'][0]));
        with self.assertRaises(ValueError): project(d)
    def test_exhaustive_pair_conditions(self):
        for shared_root,shared_assumption,complete_a,complete_b,opened_a,opened_b in itertools.product([False,True],repeat=6):
            a=root('a','x' if shared_root else 'a',['cal'] if shared_assumption else [],dependencies_complete=complete_a,inspection='OPENED_ORIGINAL' if opened_a else 'REPORTED_ONLY')
            b=root('b','x' if shared_root else 'b',['cal'] if shared_assumption else [],dependencies_complete=complete_b,inspection='OPENED_ORIGINAL' if opened_b else 'REPORTED_ONLY')
            p=pair(a,b);expected='SHARED_ORIGIN' if shared_root else 'SHARED_ASSUMPTION' if shared_assumption else 'DECLARED_DISJOINT' if complete_a and complete_b and opened_a and opened_b else 'UNRESOLVED'
            self.assertEqual(p['status'],expected)
    def test_selective_candidate_binding(self):
        d=case([root('a',assumptions=['cal']),root('b'),report('c',['a'])]);r=project(d)
        d['nodes'][0]['source']['revision']='r2';q=project(d)
        self.assertNotEqual(r['lineage_sha256']['a'],q['lineage_sha256']['a'])
        self.assertNotEqual(r['lineage_sha256']['c'],q['lineage_sha256']['c'])
        self.assertEqual(r['lineage_sha256']['b'],q['lineage_sha256']['b'])
    def test_challenged_assumption_map_includes_transitive_consumers(self):
        r=project(case([root('a',assumptions=['cal']),root('b',assumptions=['oracle']),report('c',['a','b'])]))
        self.assertEqual(r['assumption_consumers'],{'cal':['a','c'],'oracle':['b','c']})
    def test_origin_consumers_include_transitive_consumers(self):
        r=project(case([root('a','run-1'),root('b','run-2'),report('c',['a','b'])]))
        self.assertEqual(r['origin_consumers'],{'run-1':['a','c'],'run-2':['b','c']})
    def test_polarity_is_in_consumer_binding(self):
        d=case([root('a')]);a=project(d)['lineage_sha256']['a'];d['candidates'][0]['relation']='CONTRADICTS';self.assertNotEqual(a,project(d)['lineage_sha256']['a'])
    def test_missing_parent_arrival_updates_only_consumers(self):
        d=case([root('a'),report('b',['z'])]);r=project(d);d['nodes'].append(root('z'));q=project(d)
        self.assertNotEqual(r['lineage_sha256']['b'],q['lineage_sha256']['b']);self.assertEqual(r['lineage_sha256']['a'],q['lineage_sha256']['a'])
