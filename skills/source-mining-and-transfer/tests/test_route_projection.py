import copy, sys, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from route_projection import project
from test_proof_roles import node


def edit(consumer,old,prop,new):
    return {'consumer':consumer,'old':old,'property':prop,'new':new}


def graph():
    # A and B each provide a result and an alternate input to the other.
    p=node('P','p',assumptions=['old-p'],unit='P')
    q=node('Q','q',assumptions=['old-q'],unit='Q')
    a=node('A','a',[('P','p')],assumptions=['shared'],unit='A')
    a['provides'].append('q')
    b=node('B','b',[('Q','q')],unit='B'); b['provides'].append('p')
    c=node('C','p',assumptions=['new-p'],unit='C',access='inspected')
    t=node('T','goal',[('A','a'),('B','b')],assumptions=['shared'],unit='T')
    return {'target':'T','nodes':[p,q,a,b,c,t], 'admitted_assumptions':['old-p','old-q','new-p','shared'],'edits':[]}

class RouteProjection(unittest.TestCase):
    def test_no_edit(self):
        r=project(graph());self.assertEqual(r['status'],'UNCHANGED_ROUTE');self.assertEqual(r['recheck_consumers'],[])
    def test_replace_removes_only_unused_assumption(self):
        d=graph();d['edits']=[edit('A','P','p','C')];r=project(d)
        self.assertEqual(r['status'],'BRIDGE_REVIEW_REQUIRED');self.assertEqual(r['removed_nodes'],['P']);self.assertEqual(r['introduced_nodes'],['C']);self.assertEqual(r['removed_assumptions'],['old-p']);self.assertEqual(r['introduced_assumptions'],['new-p']);self.assertEqual(r['recheck_consumers'],['A','T']);self.assertEqual(r['unaffected_retained_nodes'],['B','Q'])
    def test_shared_assumption_retained(self):
        d=graph();d['nodes'][1]['assumptions'].append('old-p');d['edits']=[edit('A','P','p','C')];self.assertEqual(project(d)['removed_assumptions'],[])
    def test_shared_provider_retained(self):
        d=graph();d['nodes'][-1]['depends'].append({'node':'P','property':'p'});d['edits']=[edit('A','P','p','C')];self.assertEqual(project(d)['removed_nodes'],[])
    def test_original_missing_premise_can_be_removed(self):
        d=graph();d['admitted_assumptions'].remove('old-p');d['edits']=[edit('A','P','p','C')];self.assertEqual(project(d)['missing_assumptions'],[])
    def test_retained_missing_premise(self):
        d=graph();d['admitted_assumptions'].remove('old-q');d['edits']=[edit('A','P','p','C')];r=project(d);self.assertEqual(r['status'],'MISSING_ASSUMPTIONS');self.assertEqual(r['missing_assumptions'],['old-q'])
    def test_new_missing_premise(self):
        d=graph();d['admitted_assumptions'].remove('new-p');d['edits']=[edit('A','P','p','C')];self.assertEqual(project(d)['missing_assumptions'],['new-p'])
    def test_individually_acyclic_jointly_cyclic(self):
        x=edit('A','P','p','B');y=edit('B','Q','q','A')
        for e in (x,y):
            d=graph();d['edits']=[e];self.assertEqual(project(d)['status'],'BRIDGE_REVIEW_REQUIRED')
        d=graph();d['edits']=[x,y];r=project(d);self.assertEqual(r['status'],'CIRCULAR_ROUTE');self.assertEqual(r['cycle'],['A','B','A'])
    def test_wrong_property(self):
        d=graph();d['edits']=[edit('A','P','p','Q')];self.assertRaises(ValueError,project,d)
    def test_nonexistent_edge(self):
        d=graph();d['edits']=[edit('B','P','p','C')];self.assertRaises(ValueError,project,d)
    def test_duplicate_edit(self):
        d=graph();d['edits']=[edit('A','P','p','C')]*2;self.assertRaises(ValueError,project,d)
    def test_noop_edit(self):
        d=graph();d['edits']=[edit('A','P','p','P')];self.assertRaises(ValueError,project,d)
    def test_unused_edit(self):
        d=graph();d['nodes'].append(node('U','u',[('P','p')],unit='U'));d['edits']=[edit('U','P','p','C')];r=project(d);self.assertEqual(r['status'],'UNUSED_EDITS');self.assertEqual(len(r['unused_edits']),1);self.assertEqual(r['recheck_consumers'],[])
    def test_unresolved_retained(self):
        d=graph();d['nodes'][1]['source']['access']='unknown';d['edits']=[edit('A','P','p','C')];r=project(d);self.assertEqual(r['status'],'SOURCE_UNRESOLVED');self.assertIn('Q',r['unresolved_sources'])
    def test_reported_not_upgraded(self):
        d=graph();d['edits']=[edit('A','P','p','C')];r=project(d);self.assertIn('B',r['reported_sources']);self.assertEqual(r['evidence'],'declared-route-structure');self.assertEqual(r['authority'],'NOT_GRANTED')
    def test_same_evidence_not_independent(self):
        d=graph();d['nodes'][4]['source']['evidence_unit']='A';d['edits']=[edit('A','P','p','C')];self.assertEqual(project(d)['shared_evidence_units'],{'A':['A','C']})
    def test_digest_binds_changed_assumption(self):
        d=graph();d['edits']=[edit('A','P','p','C')];a=project(d);d['admitted_assumptions'].remove('shared');b=project(d);self.assertNotEqual(a['input_sha256'],b['input_sha256'])
    def test_no_mutation(self):
        d=graph();d['edits']=[edit('A','P','p','C')];before=copy.deepcopy(d);project(d);self.assertEqual(d,before)
    def test_bounded(self):
        d=graph();d['nodes'] += [node('x'+str(i),'v') for i in range(256)];self.assertRaises(ValueError,project,d)
    def test_coalesced_edge_review(self):
        d=graph();d['nodes'][1]['provides'].append('p');d['nodes'][2]['depends'].append({'node':'Q','property':'p'});d['edits']=[edit('A','P','p','Q')];r=project(d);self.assertEqual(r['status'],'COALESCED_EDGES_REVIEW');self.assertEqual(r['coalesced_edges'],[{'consumer':'A','provider':'Q','property':'p','occurrences':2}])
    def test_missing_and_unknown_both_retained(self):
        d=graph();d['admitted_assumptions'].remove('old-q');d['nodes'][1]['source']['access']='unknown';d['edits']=[edit('A','P','p','C')];r=project(d);self.assertEqual(r['issues'],['MISSING_ASSUMPTIONS','SOURCE_UNRESOLVED'])
    def test_new_dependency_changes_affected_ancestors(self):
        d=graph();d['nodes'][4]['depends']=[{'node':'B','property':'b'}];d['edits']=[edit('A','P','p','C'),edit('B','Q','q','A')];self.assertEqual(project(d)['cycle'],['A','C','B','A'])
    def test_no_edit_with_missing_premise_not_clear(self):
        d=graph();d['admitted_assumptions'].remove('shared');self.assertEqual(project(d)['status'],'MISSING_ASSUMPTIONS')
    def test_multiple_edits_remove_distinct_premises(self):
        d=graph();d['nodes'].append(node('D','q',assumptions=['new-q'],unit='D',access='inspected'));d['admitted_assumptions'].append('new-q');d['edits']=[edit('A','P','p','C'),edit('B','Q','q','D')];r=project(d);self.assertEqual(r['removed_nodes'],['P','Q']);self.assertEqual(r['recheck_consumers'],['A','B','T'])

if __name__=='__main__':unittest.main()
