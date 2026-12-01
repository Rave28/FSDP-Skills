import copy
import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from proof_roles import analyze
from joint_replacement import check


def node(i, props, dependencies=(), assumptions=(), access='derived', unit='unit'):
    return dict(id=i, role=i, provides=props, depends=[dict(node=n, property=p) for n,p in dependencies], assumptions=list(assumptions), source=dict(id=i, revision='1', locator='development fixture', access=access, evidence_unit=unit))


def fixture():
    return dict(nodes=[node('A',['p']),node('B',['q']),node('T',['result'],[('A','p'),('B','q')]),node('AA',['p'],[('B','q')]),node('BB',['q'],[('A','p')]),node('C',['p','q']),node('D',['q'],assumptions=['extra']),node('E',['q'],access='hypothesis'),node('F',['q'],access='reported'),node('G',['q'],unit=None)], target='T', admitted_assumptions=[],replacements={'A':'AA','B':'BB'})

class JointReplacement(unittest.TestCase):
    def test_individually_screened_not_joint(self):
        d=fixture()
        for old,new in d['replacements'].items():
            a=analyze(dict(d,replace=old))
            self.assertEqual(next(x['status'] for x in a['alternatives'] if x['id']==new),'BRIDGE_REVIEW_REQUIRED')
        r=check(d)
        self.assertEqual(r['status'],'JOINT_CYCLE')
        self.assertEqual(r['cycle'],['AA','BB','AA'])
    def test_cycle_break(self):
        d=fixture();d['replacements']['B']='C';r=check(d)
        self.assertEqual(r['status'],'JOINT_BRIDGE_REVIEW_REQUIRED')
        self.assertEqual(r['required_nodes'],['AA','C','T'])
    def test_property_mismatch(self):
        d=fixture();d['replacements']={'A':'D'}
        r=check(d);self.assertEqual(r['status'],'PROPERTY_MISMATCH')
        self.assertEqual(r['missing_properties'][0]['property'],'p')
    def test_single_replacement_retains_old_B(self):
        d=fixture();d['replacements']={'A':'AA'}
        self.assertEqual(check(d)['required_nodes'],['AA','B','T'])
    def test_missing_assumption(self):
        d=fixture();d['replacements']={'B':'D'}
        self.assertEqual(check(d)['missing_assumptions'],['extra'])
        self.assertEqual(check(d)['status'],'MISSING_ASSUMPTIONS')
    def test_assumption_admission(self):
        d=fixture();d['replacements']={'B':'D'};d['admitted_assumptions']=['extra']
        self.assertEqual(check(d)['status'],'JOINT_BRIDGE_REVIEW_REQUIRED')
    def test_hypothesis(self):
        d=fixture();d['replacements']={'B':'E'}
        self.assertEqual(check(d)['status'],'SOURCE_UNRESOLVED')
    def test_reported_not_verified(self):
        d=fixture();d['replacements']={'B':'F'}
        r=check(d);self.assertEqual(r['status'],'JOINT_BRIDGE_REVIEW_REQUIRED');self.assertEqual(r['reported_sources'],['F'])
        self.assertEqual(r['authority'],'NOT_GRANTED')
    def test_unknown_evidence_unit(self):
        d=fixture();d['replacements']={'B':'G'};self.assertEqual(check(d)['status'],'SOURCE_UNRESOLVED')
    def test_retained_dependency(self):
        d=fixture();d['nodes'][1]['assumptions']=['retained'];d['replacements']={'A':'AA'}
        self.assertEqual(check(d)['missing_assumptions'],['retained'])
    def test_replaced_target(self):
        d=fixture();d['replacements']={'T':'C'}
        self.assertEqual(check(d)['status'],'PROPERTY_MISMATCH')
        self.assertEqual(check(d)['missing_properties'][0]['property'],'result')
    def test_same_provider_for_two_roles(self):
        d=fixture();d['replacements']={'A':'C','B':'C'}
        self.assertEqual(check(d)['required_nodes'],['C','T'])
    def test_discarded_dependency_does_not_block(self):
        d=fixture();d['nodes'][0]['assumptions']=['obsolete'];d['replacements']={'A':'C'}
        self.assertEqual(check(d)['missing_assumptions'],[])
    def test_invalid_map(self):
        for m in ({'A':'A'},{'A':'B','B':'C'},{'unknown':'C'},{'C':'AA'},{'A':'unknown'},{}):
            d=fixture();d['replacements']=m
            with self.subTest(m=m),self.assertRaises(ValueError): check(d)
    def test_invalid_original_graph(self):
        d=fixture();d['nodes'][0]['depends']=[{'node':'T','property':'result'}]
        with self.assertRaises(ValueError):check(d)
    def test_shared_evidence_not_counted_twice(self):
        d=fixture();d['replacements']={'A':'C','B':'C'}
        self.assertEqual(check(d)['shared_evidence_units'],{'unit':['C','T']})

if __name__=='__main__': unittest.main()
