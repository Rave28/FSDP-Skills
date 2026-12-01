"""W02A real composition of local helpers on public synthetic source files.
No native agent, new method trial, installation or production-side effect.
"""
import copy
import hashlib
import json
from pathlib import Path
import sys
import unittest
import tempfile

ROOT = Path(__file__).resolve().parents[1]
for name in ('context-engineering', 'conversation-context-recovery', 'long-horizon-executor',
             'goal-continuation-sentinel', 'skill-library-governor'):
    sys.path.insert(0, str(ROOT / 'skills' / name / 'scripts'))
from recover_projection import recover, event_binding
from project_recovered_context import project, digest
from workfront import compile_frontier
from check_return import inspect as inspect_return
from snapshot_reconcile import evaluate as snapshot_evaluate
from retained_support import evaluate as retained_evaluate

EXAMPLE = ROOT / 'skills/conversation-context-recovery/examples'

def read(name):
    return json.loads((EXAMPLE / name).read_text(encoding='utf-8'))


def sha(value):
    return hashlib.sha256(value).hexdigest()


def contract(consumer='build-method', roots=('derived', 'governing', 'artifact')):
    # These are independently selected receiving requirements for this declared
    # fixture, not generated from the projection output.
    return dict(schema_version=1, consumer=consumer,
                scope=dict(project_id='project', branch_id='branch', target_segment='B',
                           target_through=5, goal_revision='current-goal'),
                required_slots=list(roots), admitted_slots={
                    s: dict(event_sha256=None, allowed_evidence=['SOURCE_REPORTED'])
                    for s in ('derived', 'method', 'artifact', 'governing', 'goal')})


def expected_packet(c, case):
    # Independent expected projection from original annotations + source
    # bindings, not the new helper or actual recovered output.
    rows = {r['id']: r for r in case['lineage']['records']}
    selected = {}
    for name, rid in [('derived', 'b-derived'), ('method', 'b-method'),
                      ('artifact', 'd-check'), ('governing', 'g-rule')]:
        r, e = rows[rid], case['events'][rid]
        seg = case['lineage']['segments'][r['segment']]
        selected[name] = dict(record_id=rid, value=e['value'],
                              event_sha256=event_binding(r, seg, e),
                              source_sha256=seg['revision'], source_ref=seg['source_ref'],
                              span=e['span'], excerpt_sha256=e['excerpt_sha256'],
                              declared_evidence=e['evidence'], requires=e['requires'])
    return dict(schema_version=1, consumer=c['consumer'], scope=c['scope'],
                contract_sha256=digest(c), required_slots=sorted(c['required_slots']), slots=selected)


def current_plan(c, expected_payload):
    scope = dict(project='project', branch='branch', goal_revision='current-goal')
    def task(name, property, needs=()):
        return dict(id=name, state='ACTIVE', contract=dict(property=property), needs=list(needs),
                    required_skills=[], reuse_goal_revisions=[], allowed_evidence=['LOCAL_CHECKED'])
    def route(name, needs=(), inputs=None):
        return dict(id=name, task=name, operation='fixture-'+name, goal_revision='current-goal',
                    needs=list(needs), capabilities=[], admission='LOCAL_ALLOWED', effect_key=None,
                    payload_inputs=inputs or {})
    tasks = [task('projection', 'form declared exact packet under '+digest(c)),
             task('build', 'consume selected packet', ('projection',)),
             task('goal-input', 'recover exact current goal slot'),
             task('goal-dependent', 'consume current goal', ('goal-input',)),
             task('independent', 'direct calculation independent of history')]
    routes = [route('projection'), route('build', inputs={'projection': expected_payload}),
              route('goal-input'), route('goal-dependent'), route('independent')]
    return dict(schema_version=1, scope=scope, tasks=tasks, routes=routes)


def observations(p, projection):
    receipts = []
    if projection['status'] == 'DECLARED_PROJECTION_READY':
        # LOCAL_CHECKED is only for the packet-formation property. Embedded
        # SOURCE_REPORTED values retain their original evidence class.
        receipts.append(dict(id='formed-packet', task='projection', scope=p['scope'],
                             contract_sha256=digest(p['tasks'][0]['contract']),
                             kind='LOCAL_CHECKED', verdict='SUPPORTED', applicability='ADMITTED',
                             ref='actual local projection result '+projection['report_sha256'],
                             applied_skills=[], dependency_bindings={}, payload_sha256=projection['payload_sha256']))
    return dict(receipts=receipts, capabilities=[], attempts=[])


def route_states(out):
    return {r['id']:r['status'] for r in out['routes']}


def return_fixture(parent_ready):
    # A declared return frame derived from the observed *structural* route
    # status, not a claim of actual human authorization or semantic readiness.
    state = 'READY' if parent_ready else 'BLOCKED'
    return dict(schema_version=1, project_id='project', roadmap_revision='plan-r1',
                goals={'G':dict(revision='current-goal', state='CURRENT', source='synthetic goal')},
                missions={
                    'main':dict(goal='G', role='MAIN', parent=None, source='synthetic main',
                                exit_condition=None, exit_state=None, return_to=None),
                    'recover':dict(goal='G', role='ENABLING', parent='main', source='synthetic recovery',
                                   exit_condition='recover needed packet or obstruction', exit_state='REACHED',
                                   return_to=dict(obligation='build', revision_at_capture='r1',
                                                  state_at_capture=state, goal_revision_at_capture='current-goal',
                                                  roadmap_revision_at_capture='plan-r1', capture_source='synthetic re-entry binding'))},
                obligations={
                    'build':dict(mission='main', revision='r1', state=state, replacement=None,
                                 evidence='synthetic workfront result'),
                    'extend':dict(mission='recover', revision='e1', state='READY', replacement=None,
                                  evidence='synthetic optional extension')},
                focus='recover',
                proposal=dict(id='return', project_id='project', roadmap_revision='plan-r1', goal='G',
                              goal_revision='current-goal', mission='main', kind='RETURN',
                              obligation='build', obligation_revision='r1'))


class W02AHandoff(unittest.TestCase):
    def setUp(self):
        self.i, self.c, self.pins = read('recovery-intent.json'), read('recovery-case.json'), read('recovery-pins.json')
        self.root = EXAMPLE/'recovery-sources'
        self.contract = contract()
        self.expected = expected_packet(self.contract, self.c)
        self.plan = current_plan(self.contract, digest(self.expected))
    def recovery(self, changed=False):
        return recover(self.i, self.c, self.root,
                       digest(self.i) if changed else self.pins['intent_sha256'],
                       digest(self.c) if changed else self.pins['case_sha256'])
    def projection(self, r=None, c=None):
        r = self.recovery() if r is None else r
        c = self.contract if c is None else c
        return project(c, r, digest(c), digest(r))
    def frontier(self, q, p=None, o=None):
        p = self.plan if p is None else p
        o = observations(p,q) if o is None else o
        return compile_frontier(p,o,digest(p))
    def test_pinned_recovery_actual_bytes(self):
        r=self.recovery();self.assertEqual(r,read('recovery-expected.json'))
        self.assertEqual(r['records']['p-later']['classification'],'AFTER_DECLARED_CUTOFF')
        self.assertNotIn('S',r['source_checks']);self.assertEqual(r['slots']['goal']['status'],'GAP')
    def test_current_packet_from_exact_source_and_transitive_dependency(self):
        q=self.projection();self.assertEqual(q['status'],'DECLARED_PROJECTION_READY')
        self.assertEqual(q['packet'],self.expected)
        self.assertEqual(q['payload_sha256'],digest(self.expected))
        self.assertEqual(q['packet']['slots']['derived']['requires'],{'method':'b-method'})
        self.assertNotIn('goal',q['packet']['slots']);self.assertNotIn('negative',q['packet']['slots'])
        self.assertTrue(all(x['declared_evidence']=='SOURCE_REPORTED' for x in q['packet']['slots'].values()))
    def test_ready_consumer_and_blocked_goal_coexist(self):
        f=self.frontier(self.projection());s=route_states(f)
        self.assertEqual(s['build'],'LOCAL_ACTION_CANDIDATE')
        self.assertEqual(s['goal-dependent'],'WAIT_DEPENDENCY')
        self.assertEqual(s['independent'],'LOCAL_ACTION_CANDIDATE')
        self.assertFalse(f['execution_performed']);self.assertFalse(f['execution_authorized'])
    def test_missing_goal_is_not_filled_with_verified_history(self):
        r=self.recovery();c=contract('goal-dependent',('goal',))
        self.assertEqual(r['slots']['goal']['last_verified_record'],'p-goal')
        q=self.projection(r,c);self.assertEqual(q['status'],'REVIEW_REQUIRED');self.assertIsNone(q['packet'])
    def test_old_payload_cannot_discharge_changed_consumer(self):
        p=copy.deepcopy(self.plan);p['routes'][1]['payload_inputs']['projection']='f'*64
        self.assertEqual(route_states(self.frontier(self.projection(),p))['build'],'BIND_DEPENDENCY_INPUT')
    def test_new_equal_valued_full_write_invalidates_exact_derivation(self):
        # Construct a hypothetical reviewed annotation at the existing fifth
        # source line. Source bytes remain exactly the bundled fixture.
        r=dict(id='b-method-new',segment='B',position=5,role='LINEAGE')
        self.c['lineage']['records'].append(r)
        raw=(self.root/'B.txt').read_text().splitlines(keepends=True)[4].encode()
        self.c['events'][r['id']]=dict(slot='method',mode='SET',value='m2',span=[5,5],
                                      excerpt_sha256=sha(raw),evidence='SOURCE_REPORTED',requires={})
        changed=self.recovery(changed=True)
        self.assertEqual(changed['slots']['method']['value'],'m2')
        self.assertEqual(changed['slots']['derived']['status'],'DEPENDENCY_CHANGED')
        q=self.projection(changed);self.assertEqual(q['status'],'REVIEW_REQUIRED')
        s=route_states(self.frontier(q));self.assertEqual(s['build'],'WAIT_DEPENDENCY');self.assertEqual(s['independent'],'LOCAL_ACTION_CANDIDATE')
        independent=self.projection(changed,contract('artifact-only',('artifact',)))
        self.assertEqual(independent['status'],'DECLARED_PROJECTION_READY')
        self.assertEqual(set(independent['packet']['slots']),{'artifact'})
    def test_unrelated_recovery_report_changes_do_not_invalidate_packet(self):
        r=self.recovery();q=self.projection(r);r['slots']['negative']['detail']['additional']='unrelated diagnostic'
        q2=self.projection(r);self.assertNotEqual(q['report_sha256'],q2['report_sha256']);self.assertEqual(q['payload_sha256'],q2['payload_sha256'])
    def test_earlier_goal_revision_does_not_pass_scope_binding(self):
        c=copy.deepcopy(self.contract);c['scope']['goal_revision']='older'
        self.assertEqual(self.projection(c=c)['reason'],'SCOPE_CHANGED')
    def test_return_structural_check_consumes_actual_workfront_state(self):
        s=route_states(self.frontier(self.projection()));d=return_fixture(s['build']=='LOCAL_ACTION_CANDIDATE')
        match=inspect_return(d);self.assertEqual(match['status'],'STRUCTURAL_MATCH');self.assertFalse(match['best_action_selected'])
        d['proposal'].update(mission='recover',kind='ENABLING',obligation='extend',obligation_revision='e1')
        self.assertEqual(inspect_return(d)['status'],'REVIEW_REQUIRED')
    def test_return_blocked_when_required_packet_is_held(self):
        q=self.projection(c=contract('goal-dependent',('goal',)))
        s=route_states(self.frontier(q));d=return_fixture(s['build']=='LOCAL_ACTION_CANDIDATE')
        self.assertEqual(inspect_return(d)['status'],'DECLARED_MISMATCH')
        self.assertEqual(s['independent'],'LOCAL_ACTION_CANDIDATE')
    def test_property_retention_is_distinct_from_exact_instance(self):
        # Mathematical witness: if x=2 then x*x=4 regardless of record label.
        with tempfile.TemporaryDirectory() as td:
            root=Path(td);a=root/'x.json';w=root/'proof.txt';w.write_text('For integer x=2, x*x=4. No dependence on event label.');a.write_text('{"x":2,"event":"old"}')
            h=sha(a.read_bytes());hw=sha(w.read_bytes());scope=dict(project='project',branch='branch',goal='square')
            facts={'raw':dict(source='x',mode='BYTES',keys=[],fields=[]),
                   'x':dict(source='x',mode='JSON_FIELDS',keys=['x','event'],fields=['x']),
                   'proof':dict(source='proof',mode='BYTES',keys=[],fields=[])}
            def route(name,fs):return dict(id=name,facts=fs,depends={},witness='proof')
            c=dict(schema_version=1,scope=scope,facts=facts,claims={
                'property':dict(claim={'x_squared':4},routes=[route('value',{'x':digest({'x':2}),'proof':hw})]),
                'instance':dict(claim={'input_sha256':h},routes=[route('exact',{'raw':h,'proof':hw})])})
            a.write_text('{"x":2,"event":"new"}')
            snap=dict(schema_version=1,scope=scope,sources={k:dict(state='ADMITTED',path=p.name,sha256=sha(p.read_bytes()),ref=p.name) for k,p in [('x',a),('proof',w)]})
            out=retained_evaluate(c,snap,root,digest(c),digest(snap))
            self.assertEqual(out['claims']['property']['status'],'RETAINED_DECLARED_SUPPORT')
            self.assertEqual(out['claims']['instance']['status'],'REVIEW_REQUIRED')
            self.assertFalse(out['semantic_validity_certified'])
    def test_governor_separates_exact_source_and_unqualified_resolution(self):
        p=ROOT/'skills/context-engineering/SKILL.md';b=p.read_bytes()
        manifest=[dict(path='SKILL.md',sha256=sha(b),size=len(b))]
        # Complete manifest for a declared one-file synthetic record, not a
        # claim about the complete mounted skill tree.
        exp=dict(origin='candidate',record_id='r1',name='context-engineering',manifest=manifest,require_unique_name=True)
        ob=dict(origin='candidate',record_id='r1',name=exp['name'],manifest=manifest,manifest_complete=True,state='active')
        d=dict(scope='synthetic reader',coverage='partial',expected=[exp],observed=[ob]);self.assertEqual(snapshot_evaluate(d)['status'],'UNKNOWN')
        d['observed'].append(dict(ob,origin='other'));self.assertEqual(snapshot_evaluate(d)['status'],'MISMATCH')
        exp['require_unique_name']=False;self.assertEqual(snapshot_evaluate(d)['status'],'MATCH')

if __name__=='__main__':unittest.main()
