import unittest
from test_rewrite_modes import node,common
from joint_replacement import check
from route_projection import project

class EvidenceDependencies(unittest.TestCase):
    def test_same_evidence_distinct_providers(self):
        g=common()
        for n in g['nodes']:
            if n['id'] in ('A','B'): n['source']['evidence_unit']='same-experiment'
        a=check(dict(g,replacements={'T':'T2'},nodes=g['nodes']+[node('T2',['result'],[('A','p'),('B','q')])]))
        b=project(dict(g,edits=[]))
        for r in (a,b):
            self.assertEqual(r['shared_evidence_units'],{'same-experiment':['A','B']})
            self.assertIn('SHARED_EVIDENCE_UNIT_REVIEW',r['issues'])
            self.assertEqual(r['independence'],'NOT_ESTABLISHED')
    def test_shared_provider_across_consumers(self):
        g=dict(nodes=[node('A',['p']),node('B',['q']),node('C',['p','q']),node('X',['x'],[('A','p')]),node('Y',['y'],[('B','q')]),node('T',['t'],[('X','x'),('Y','y')])],target='T',admitted_assumptions=[])
        a=check(dict(g,replacements={'A':'C','B':'C'}))
        b=project(dict(g,edits=[dict(consumer='X',old='A',property='p',new='C'),dict(consumer='Y',old='B',property='q',new='C')]))
        for r in (a,b):
            self.assertEqual(r['shared_providers'],[dict(provider='C',consumer_properties=[{'consumer':'X','property':'p'},{'consumer':'Y','property':'q'}],original_providers=['A','B'])])
            self.assertIn('SHARED_PROVIDER_REVIEW',r['issues'])
            self.assertEqual(r['coalesced_edges'],[])
    def test_unknown_evidence_not_independence(self):
        g=common();g['nodes'][0]['source']['evidence_unit']=None
        r=project(dict(g,edits=[]))
        self.assertIn('A',r['unknown_evidence_nodes']);self.assertEqual(r['independence'],'NOT_ESTABLISHED')
    def test_cycle_keeps_dependency_information(self):
        g=common()
        for n in g['nodes']:
            if n['id'] in ('AA','BB'):n['source']['evidence_unit']='same-source'
        a=check(dict(g,replacements={'A':'AA','B':'BB'}))
        b=project(dict(g,edits=[dict(consumer='T',old='A',property='p',new='AA'),dict(consumer='T',old='B',property='q',new='BB'),dict(consumer='AA',old='B',property='q',new='BB'),dict(consumer='BB',old='A',property='p',new='AA')]))
        self.assertEqual(a['status'],'JOINT_CYCLE');self.assertEqual(b['status'],'CIRCULAR_ROUTE')
        self.assertEqual(a['shared_evidence_units'],b['shared_evidence_units']);self.assertIn('SHARED_EVIDENCE_UNIT_REVIEW',b['issues'])
    def test_same_source_not_same_unit(self):
        g=common()
        for n in g['nodes']:
            if n['id'] in ('A','B'):n['source']['id']='paper'
        r=project(dict(g,edits=[]))
        self.assertEqual(r['shared_evidence_units'],{})
        self.assertEqual(r['shared_source_revisions'],[{'source':'paper','revision':'1','nodes':['A','B']}])
        self.assertEqual(r['independence'],'NOT_ESTABLISHED')
