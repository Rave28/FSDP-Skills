"""Declared structural extraction, not semantic proof checking."""
import itertools
import random
import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts'))
from proof_module import extract


def model(edges, seeds, barriers=(), targets=None, n=None):
    names=sorted(set(seeds)|set(barriers)|{x for e in edges for x in e}|set(n or []))
    nodes=[dict(id=x, role=x, provides=['p','q'], assumptions=[],
                depends=[dict(node=b,property='p') for a,b in edges if a==x],
                source=dict(id='reviewed-graph',revision='r1',locator=x,
                            access='inspected',evidence_unit='shared-source')) for x in names]
    return dict(schema_version=1, scope=dict(project='P',branch='B',question='Q'),
                nodes=nodes, seeds=list(seeds), barriers=list(barriers),
                target_ports=targets or [dict(node=names[0],property='q')],admitted_assumptions=[])


def acyclic_after_contraction(names, edges, region):
    # Independent direct oracle: collapse the specified set and Kahn-sort.
    def key(x): return 'MODULE' if x in region else x
    ns={key(x) for x in names}; es={(key(a),key(b)) for a,b in edges if key(a)!=key(b)}
    while ns:
        ready={x for x in ns if not any(b==x for a,b in es)}
        if not ready:return False
        ns-=ready;es={(a,b) for a,b in es if a not in ready}
    return True


class ModuleTests(unittest.TestCase):
    def test_hole_and_exact_boundary(self):
        d=model([('T','a'),('a','b'),('b','c'),('c','z'),('U','c')],['a','c'],targets=[{'node':'T','property':'q'},{'node':'U','property':'q'},{'node':'c','property':'q'}])
        r=extract(d)
        self.assertEqual(r['status'],'BRIDGE_REVIEW_REQUIRED')
        self.assertEqual(r['module_nodes'],['a','b','c'])
        self.assertEqual(r['required_connectors'],{'b':['a','b','c']})
        self.assertEqual(r['inputs'],[{'node':'z','property':'p','consumers':['c']}])
        self.assertEqual(r['outputs'],[{'node':'a','property':'p','consumers':['T'],'requested_target':False},{'node':'c','property':'p','consumers':['U'],'requested_target':False},{'node':'c','property':'q','consumers':[],'requested_target':True}])
        self.assertEqual(r['affected_targets'],[{'node':'T','property':'q'},{'node':'U','property':'q'},{'node':'c','property':'q'}])
        self.assertEqual(r['shared_evidence_units'],{'shared-source':['a','b','c']})
        self.assertEqual(r['support_evidence_dependencies']['shared_evidence_units'],{'shared-source':['a','b','c','z']})
        self.assertEqual(r['support_evidence_dependencies']['independence'],'NOT_ESTABLISHED')
    def test_barrier_is_obstruction_not_permission(self):
        d=model([('a','b'),('b','c')],['a','c'],['b'])
        r=extract(d);self.assertEqual(r['status'],'BARRIER_BLOCKED');self.assertEqual(r['blocked_connectors'],['b']);self.assertEqual(r['required_connectors']['b'],['a','b','c'])
    def test_assumption_and_unresolved_evidence(self):
        d=model([('a','b'),('b','c')],['a','c']);d['nodes'][1]['assumptions']=['not-admitted'];d['nodes'][2]['source']['access']='hypothesis'
        r=extract(d);self.assertEqual(r['status'],'SUPPORT_REVIEW_REQUIRED');self.assertEqual(r['missing_assumptions'],['not-admitted']);self.assertEqual(r['unresolved_sources'],['c'])
    def test_external_consumers_retained_even_not_target(self):
        d=model([('a','b'),('X','b')],['a','b'],targets=[{'node':'a','property':'q'}]);r=extract(d)
        self.assertIn({'node':'b','property':'p','consumers':['X'],'requested_target':False},r['outputs'])
    def test_distinct_ports_do_not_merge(self):
        d=model([('a','b')],['b'],targets=[{'node':'a','property':'q'}]);d['nodes'][0]['depends'].append({'node':'b','property':'q'})
        r=extract(d);self.assertEqual([v['property'] for v in r['outputs']],['p','q'])
    def test_invalid_graphs_and_request(self):
        for d in [model([('a','b'),('b','a')],['a']),model([('a','b')],['z']),model([('a','b')],['a'],['a'])]:
            if d['barriers']==['a']:
                self.assertEqual(extract(d)['status'],'BARRIER_BLOCKED')
            else:
                with self.assertRaises(ValueError):extract(d)
        d=model([('a','b')],['a']);d['target_ports'][0]['property']='not-provided'
        with self.assertRaises(ValueError):extract(d)
        d=model([('a','b')],['a']);d['seeds']=['a','a']
        with self.assertRaises(ValueError):extract(d)
    def test_exact_minimum_against_independent_contraction_oracle(self):
        rng=random.Random(727)
        for _ in range(200):
            names=list('abcdefg');edges=[(a,b) for a,b in itertools.combinations(names,2) if rng.random()<.35]
            # root is an actual consumer of every selected seed.
            edges += [('root',x) for x in names]
            seeds=set(rng.sample(names,rng.randint(1,4)))
            d=model(edges,sorted(seeds),targets=[{'node':'root','property':'q'}]);r=extract(d)
            candidates=[];remaining=set(names+['root'])-seeds
            for k in range(len(remaining)+1):
                for plus in itertools.combinations(sorted(remaining),k):
                    s=seeds|set(plus)
                    if acyclic_after_contraction(names+['root'],edges,s): candidates.append(s)
            self.assertTrue(candidates)
            expected=set.intersection(*candidates)
            self.assertIn(expected,candidates)
            self.assertEqual(set(r['module_nodes']),expected)
            self.assertTrue(acyclic_after_contraction(names+['root'],edges,expected))

if __name__=='__main__':unittest.main()
