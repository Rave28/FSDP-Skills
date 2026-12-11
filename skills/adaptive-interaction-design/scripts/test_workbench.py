"""Deterministic declared-state tests; no external effects or client rendering."""
import copy
import itertools
import unittest
from workbench import (ROOT, read, digest, operation_request, compose, project,
                       prepare, validate_library, validate_workflow, checkpoint, restore, compare)


def fixtures():
    return (read(ROOT/'references/workbench-operations.json'), read(ROOT/'references/workbench-review.json'), read(ROOT/'references/workbench-example.json'))


def view(lib,plan,s):
    return {n['id']:n for n in project(lib,plan,s)['nodes']}


def record(lib,plan,s,k,state='verified',outcome='complete',tag='synthetic'):
    n=view(lib,plan,s)[k]
    assert n['status']=='READY_TO_REQUEST', (k,n['status'])
    s['receipts'][k]=dict(binding_sha256=n['binding_sha256'],state=state,
                         outcome=outcome if state=='verified' else None,
                         evidence_ref=tag+':'+k,artifact_sha256=digest([tag,k,outcome]) if state=='verified' else None)
    return s


def scenario(lib,plan,s,name):
    s=copy.deepcopy(s)
    if name=='initial': return s
    for k in ('scan','review'):record(lib,plan,s,k)
    if name in ('pending','unknown','failed'):
        record(lib,plan,s,'verify',state=name);return s
    result='pass' if name.startswith('pass') else 'fail'
    record(lib,plan,s,'verify',outcome=result)
    if name=='pass-complete':record(lib,plan,s,'report');record(lib,plan,s,'notes')
    elif name in ('repair-pass','repair-fail'):
        record(lib,plan,s,'repair');record(lib,plan,s,'reverify',outcome='pass' if name=='repair-pass' else 'fail')
    return s


class WorkbenchTests(unittest.TestCase):
    def setUp(self):self.l,self.p,self.s=fixtures()
    def v(self,s=None):return view(self.l,self.p,self.s if s is None else s)
    def scen(self,name):return scenario(self.l,self.p,self.s,name)

    def test_typed_localized_requests(self):
        for locale in ('ar','en','fr'):
            for op in self.l['operations']:
                fields=self.l['operations'][op]['fields'];vals={k:self.s['parameters'][k] for k in fields}
                r=operation_request(self.l,op,vals,locale)
                self.assertEqual(r['parameters'],vals); self.assertEqual(r['locale'],locale)
                self.assertFalse(r['authority_granted']);self.assertFalse(r['execution_performed'])
                self.assertNotIn('{{',r['body'])

    def test_exact_data_nonrecursive_expansion(self):
        v={'focus':'A {{depth}}\n"quote" <tag>','depth':'deep'}
        r=operation_request(self.l,'review',v,'en')
        self.assertIn('{{depth}}',r['body']);self.assertIn('\\n',r['body']);self.assertEqual(r['parameters'],v)

    def test_reject_invalid_inputs_and_contracts(self):
        for op,v in [('scan',{'source_ref':'x'}),('verify',{'max_cases':True}),('verify',{'max_cases':21}),('review',{'focus':'x','depth':'fake'}),('report',{'report_language':'en','include_limits':1}),('notes',{'notes_scope':' '})]:
            with self.subTest(op=op,v=v),self.assertRaises(ValueError):operation_request(self.l,op,v,'en')
        bad=copy.deepcopy(self.l);bad['operations']['verify']['variants']['en']['body']+=' {{rogue}}'
        with self.assertRaises(ValueError):validate_library(bad)

    def test_order_exhaustive_against_chain_oracle(self):
        accepted=0
        for order in itertools.permutations(['scan','review','verify','report','notes']):
            pos={k:order.index(k) for k in order};valid=pos['scan']<pos['review']<pos['verify']<pos['report']
            try:r=compose(self.l,list(order),self.s['parameters'],'ar');ok=True
            except ValueError:ok=False
            self.assertEqual(ok,valid)
            if ok:
                accepted+=1;self.assertEqual([x['request']['operation'] for x in r['stages']],list(order));self.assertFalse(r['execution_performed'])
        self.assertEqual(accepted,5)

    def test_composition_rejects_ambiguous_producer(self):
        with self.assertRaises(ValueError):compose(self.l,['scan','review','verify','repair'],self.s['parameters'],'en')
        with self.assertRaises(ValueError):compose(self.l,['scan','scan'],self.s['parameters'],'en')

    def test_workflow_bad_edges_and_contract(self):
        for mutation in ('forward','wrong_kind','unbound','wrong_outcome','duplicate','scope'):
            p=copy.deepcopy(self.p)
            if mutation=='forward':p['nodes'][0]['when']={'review':['complete']}
            elif mutation=='wrong_kind':p['nodes'][2]['inputs']['review']='scan';p['nodes'][2]['when']['scan']=['complete']
            elif mutation=='unbound':p['nodes'][1]['when']={}
            elif mutation=='wrong_outcome':p['nodes'][3]['when']['verify']=['invented']
            elif mutation=='duplicate':p['nodes'][1]['id']='scan'
            else:p['scope']='private'
            with self.subTest(mutation=mutation),self.assertRaises(ValueError):validate_workflow(self.l,p)

    def test_branch_scenarios_and_independent_notes(self):
        expected={'initial':{'scan','notes'},'pending':{'notes'},'unknown':{'notes'},'failed':{'notes'},'pass':{'report','notes'},'fail':{'repair','notes'},'repair-pass':{'repaired-report','notes'},'repair-fail':{'limitations','notes'},'pass-complete':set()}
        for name,ready in expected.items():
            s=self.scen(name);p=project(self.l,self.p,s)
            self.assertEqual(set(p['ready']),ready);self.assertFalse(p['execution_performed'])
            if name in ('pending','unknown'):self.assertIn('verify',p['unresolved'])
        self.assertEqual(self.v(self.scen('failed'))['verify']['status'],'HOLD_FAILURE')
        self.assertEqual(self.v(self.scen('fail'))['verify']['status'],'VERIFIED_DECLARED')

    def test_selective_revision_against_exact_dependency_oracle(self):
        before=self.scen('pass-complete');completed={'scan','review','verify','report','notes'}
        # Independent truth oracle derived from declared ancestor parameter sets.
        influence={'scan':{'source_revision','source_ref'},'review':{'source_revision','source_ref','focus','depth'},'verify':{'source_revision','source_ref','focus','depth','max_cases'},'report':{'source_revision','source_ref','focus','depth','max_cases','report_language','include_limits'},'notes':{'notes_scope'}}
        changes={'source_revision':'r2','source_ref':'other.md','focus':'new focus','depth':'brief','max_cases':6,'report_language':'fr','include_limits':False,'notes_scope':'new notes'}
        # All 256 subsets of changes, not just a single happy path.
        for bits in itertools.product((0,1),repeat=len(changes)):
            delta={k:changes[k] for k,b in zip(changes,bits) if b};after=copy.deepcopy(before);after['parameters'].update(delta)
            result=compare(self.l,self.p,before,after)
            expected={k for k in completed if not influence[k].intersection(delta)}
            self.assertEqual(set(result['retained_verified']),expected,delta)
            self.assertEqual(set(result['not_currently_verified']),completed-expected)
            self.assertEqual(after['receipts'],before['receipts'])

    def test_unselected_branch_propagates_without_discarding_receipts(self):
        v=self.v(self.scen('pass'))
        for k in ('repair','reverify','repaired-report','limitations'):
            self.assertEqual(v[k]['status'],'BRANCH_NOT_SELECTED')
        v=self.v(self.scen('repair-fail'))
        self.assertEqual(v['repaired-report']['status'],'BRANCH_NOT_SELECTED')
        self.assertEqual(v['limitations']['status'],'READY_TO_REQUEST')

    def test_changed_parent_evidence_propagates(self):
        s=self.scen('pass-complete');s['receipts']['scan']['artifact_sha256']='b'*64
        v=self.v(s);self.assertEqual(v['scan']['status'],'VERIFIED_DECLARED');self.assertEqual(v['review']['status'],'REFRESH_RECEIPT')
        self.assertEqual(v['verify']['status'],'WAIT_DEPENDENCY');self.assertEqual(v['notes']['status'],'VERIFIED_DECLARED')

    def test_selected_locale_and_field_contract(self):
        s=self.scen('pass-complete');l=copy.deepcopy(self.l)
        l['operations']['review']['variants']['fr']['title']+=' changed'
        self.assertEqual(view(l,self.p,s)['review']['status'],'VERIFIED_DECLARED')
        l['fields']['depth']['choices'].append('extra')
        self.assertEqual(view(l,self.p,s)['review']['status'],'REFRESH_RECEIPT')

    def test_pending_unknown_survive_revisions_and_branch_change(self):
        for state in ('pending','unknown'):
            s=self.scen(state);s['parameters']['source_revision']='r2'
            self.assertEqual(self.v(s)['verify']['status'],'RECONCILE_EFFECT')
            self.assertIn('notes',project(self.l,self.p,s)['ready'])
        s=self.scen('pass');record(self.l,self.p,s,'report',state='unknown')
        s['receipts']['verify']['outcome']='fail';s['receipts']['verify']['artifact_sha256']='a'*64
        v=self.v(s);self.assertEqual(v['report']['status'],'RECONCILE_EFFECT');self.assertEqual(v['repair']['status'],'READY_TO_REQUEST')
        # Independent readiness does not establish real shared-resource independence.
        self.assertFalse(prepare(self.l,self.p,s,'repair',v['repair']['binding_sha256'])['authority_granted'])

    def test_removed_stage_retains_orphan_effect(self):
        s=self.scen('pass');record(self.l,self.p,s,'report',state='pending');p=copy.deepcopy(self.p);p['nodes']=[n for n in p['nodes'] if n['id']!='report']
        v=project(self.l,p,s);self.assertIn('report',v['unresolved']);self.assertEqual(v['orphan_receipts']['report']['receipt'],s['receipts']['report'])

    def test_prepare_stale_scope_rejection_and_unrelated_edit(self):
        b=self.v()['scan']['binding_sha256'];s=copy.deepcopy(self.s);s['parameters']['report_language']='fr'
        self.assertEqual(prepare(self.l,self.p,s,'scan',b)['status'],'REQUEST_READY')
        for key,value in [('branch','other'),('project','other'),('locale','fr')]:
            a=copy.deepcopy(s);a[key]=value;self.assertEqual(prepare(self.l,self.p,a,'scan',b)['status'],'REFRESH_OR_RECONCILE')
        s['parameters']['source_revision']='r2';self.assertEqual(prepare(self.l,self.p,s,'scan',b)['status'],'REFRESH_OR_RECONCILE')
        s=self.scen('pending');self.assertEqual(prepare(self.l,self.p,s,'verify',s['receipts']['verify']['binding_sha256'])['status'],'REFRESH_OR_RECONCILE')

    def test_bad_receipts_do_not_admit(self):
        s=self.scen('pass');s['receipts']['verify']['outcome']='invented'
        with self.assertRaises(ValueError):self.v(s)
        s=self.scen('pending');s['receipts']['verify']['artifact_sha256']='a'*64
        with self.assertRaises(ValueError):self.v(s)

    def test_checkpoint_roundtrip_tamper_and_revision(self):
        s=self.scen('unknown');p=checkpoint(self.l,self.p,s);r=restore(self.l,self.p,p)
        self.assertEqual(r['snapshot'],s);self.assertEqual(r['view'],project(self.l,self.p,s));self.assertFalse(p['saved'])
        bad=copy.deepcopy(p);bad['payload']['snapshot']['branch']='other'
        with self.assertRaises(ValueError):restore(self.l,self.p,bad)
        l=copy.deepcopy(self.l);l['operations']['notes']['variants']['en']['title']+=' changed'
        with self.assertRaises(ValueError):restore(l,self.p,p)

if __name__=='__main__':unittest.main()
