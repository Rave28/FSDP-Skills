"""Six exact owner packages, composed in a synthetic calibration challenge.
No live receiver, scientific replication, or authorization is implied.
"""
import copy
import hashlib
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
OWNERS = ('source-coverage-cartographer', 'evidence-claim-lineage',
          'temporal-attribution-auditor', 'operational-state-reconciler',
          'cross-account-evidence-transfer', 'shared-assumption-challenger')
for owner in OWNERS:
    sys.path.insert(0, str(ROOT / 'skills' / owner / 'scripts'))
import coverage_projection as coverage
import lineage
import temporal_projection as temporal
import state_projection as state
import transfer_projection as transfer
import challenger

SOURCE_BYTES = {'spec-A': b'synthetic solver A: y=x+b; assume b=0',
                'spec-B': b'synthetic solver B: invert x=y; assume b=0'}
PREMISE = 'zero_bias'
RECEIVER = 'lab-b'


def hash_bytes(b):
    return hashlib.sha256(b).hexdigest()


def evidence_case(*, old_source=False, late=False, wrong_recipient=False,
                  wrong_target=False, missing_original=False, changed_dependency=False,
                  changed_destination=False, owner_hold=False, noisy=False):
    """Explicit synthetic input, then actual computations at each boundary."""
    case = json.loads((ROOT / 'skills' / OWNERS[-1] / 'examples/calibration-worlds.json').read_text())
    if noisy:
        # Use a broadened reference measurement; preserve the exact original observations.
        for p in case['protocols']:
            if p['id'] == 'reference':
                p['outcomes'] = {w: [v[0]-1, v[0], v[0]+1] for w, v in p['outcomes'].items()}
    hashes = {k: hash_bytes(v) for k, v in SOURCE_BYTES.items()}
    obs = [dict(observation_id='obs-'+k, source_id=k, revision='r0' if old_source and k=='spec-B' else 'r1',
                surface_id='fixture', locator='synthetic:'+k, kind='OPENED_ORIGINAL_BYTES', sha256=h)
           for k,h in hashes.items()]
    cv = coverage.project(dict(schema=1, scope_id=case['claim_id'], snapshot_id='r1', denominator='ENUMERATED',
                               manifest_ref='synthetic:manifest', required=['OPENED_ORIGINAL_BYTES'],
                               surfaces=[dict(surface_id='fixture', stop_reason='EXHAUSTED_QUERY')],
                               targets=[dict(source_id=k,revision='r1',expected_sha256=h) for k,h in hashes.items()],
                               observations=obs))
    covered = {r['source_id']:r['meets_required'] for r in cv['rows']}
    ev = lambda loc, rev='r1': dict(locator=loc,revision=rev,inspection='OPENED',admitted=True)
    events = [dict(id='decision',kind='decision',window=[10,10],consumer=RECEIVER,evidence=ev('synthetic:decision'))]
    req = []
    for k in hashes:
        info = dict(id=k,revision='r1',consumer=RECEIVER)
        available = dict(info, consumer='other-lab' if wrong_recipient and k=='spec-B' else RECEIVER)
        tick = 12 if late and k=='spec-B' else 8
        events.append(dict(id='available-'+k,kind='availability',window=[tick,tick],information=available,evidence=ev('synthetic:access:'+k)))
        req.append(dict(id='req-'+k,before='available-'+k,after='decision',min=0,max=None,kind='AS_OF',reason='availability at intended decision',information=info))
    tr = temporal.audit(dict(claim=case['claim_id'],clock='synthetic integer ticks',events=events,relations=[],requirements=req))
    timely = {r['id'].removeprefix('req-'):r['verdict']=='ORDER_SUPPORTED' for r in tr['requirements']}
    target = dict(claim_id=case['claim_id'],scope=case['scope'])
    nodes=[]; candidates=[]
    for k,h in hashes.items():
        inspected = covered[k] and timely[k]
        nodes.append(dict(id=k,kind='original',source=dict(locator='synthetic:'+k,revision='r1',sha256=h if inspected else None),
                          inspection='OPENED_ORIGINAL' if inspected else 'REPORTED_ONLY',parents=[],origin_id=k if inspected else None,
                          assumptions=[PREMISE],dependencies_complete=inspected))
        candidate = dict(target,scope='different claim scope') if wrong_target and k=='spec-B' else dict(target)
        candidates.append(dict(node_id=k,target=candidate,relation='SUPPORTS'))
    lr = lineage.project(dict(target=target,nodes=nodes,candidates=candidates))
    common = next((p for p in lr['pairs'] if p['nodes']==sorted(hashes) and PREMISE in p['shared_assumptions'] and
                   p['relation_pair']==['SUPPORTS','SUPPORTS']),None)
    case['checks']=[dict(id=k,status=('OBSERVED_SHARED' if common and common['complete'] and covered[k] and timely[k]
                                      else 'PLAUSIBLE_SHARED' if common else 'UNKNOWN'),
                         source='synthetic:'+k+':'+lr['projection_sha256']+':'+tr['record_sha256']+':'+cv['observation_set_sha256']) for k in hashes]
    cr = challenger.analyze(case)
    # The carried claim concerns this computation, not a physically verified calibration.
    scope=dict(packet_id='p1',origin='lab-a',destination=RECEIVER,purpose='review-model-challenge')
    items=[]
    for k,h in hashes.items():
        inspected=covered[k] and timely[k]
        items.append(dict(id=k,revision='r1',kind='SOURCE',classification='ORDINARY',
                          mode='COPIED_ALLOWED' if inspected else 'MISSING',evidence_class='CONDITIONAL',
                          payload_sha256=h if inspected else None, original_sha256=h if inspected else None,
                          source_status='OPENED_ORIGINAL_BYTES' if inspected else 'UNAVAILABLE'))
    report=dict(id='challenge',revision=cr['case_sha256'],kind='CLAIM',classification='ORDINARY',mode='SANITIZED_DERIVATIVE',
                evidence_class='CONDITIONAL',payload_sha256=transfer.fingerprint(cr),
                routes=[[dict(id=s['id'],basis='ORIGINAL',record_sha256=transfer.fingerprint(s)) for s in items]])
    # The source record may change after deriving the challenge. Fresh receipt is not a fresh derivation.
    if changed_dependency: items[1]['revision']='r2'
    items.append(report)
    receipts=[]
    for item in items:
        if item['payload_sha256'] is None: continue
        b=transfer.binding(scope,item)
        receipts.extend([dict(binding=b,kind='TRANSFER_REVIEW',outcome='PASS',sha256=None),
                         dict(binding=b,kind='PACKET_CHECK',outcome='PASS',sha256=item['payload_sha256'])])
        if item['kind']=='SOURCE' and not (missing_original and item['id']=='spec-B'):
            receipts.append(dict(binding=b,kind='ORIGINAL_CHECK',outcome='PASS',sha256=item['original_sha256']))
    if changed_destination: scope['destination']='other-lab'
    tx=transfer.project(dict(scope=scope,items=items,receipts=receipts))
    # This advisory state is scoped to exact case and destination; the fixture is not a grant.
    state_scope=dict(project='synthetic-calibration',item='review-challenger',branch=scope['destination'],revision=cr['case_sha256'])
    values=dict(premise=cr['dependence'],time=tr['verdict'],packet=tx['items']['challenge']['destination'],
                routing='HOLD' if owner_hold else 'CONTINUE')
    expected=dict(premise='OBSERVED_SHARED',time='ORDER_SUPPORTED',packet='ACCEPT_AS_REFERENCE',routing='CONTINUE')
    # Do not treat a transfer/reference decision as a permission or a proof.
    axes={k:dict(values=sorted({v,expected[k]}),sources={'fixture':dict(kind='OWNER_DECISION' if k=='routing' else 'OBSERVED',rank=1)}) for k,v in values.items()}
    contract=dict(scope=state_scope,as_of=10,axes=axes,completion={},
                  action=dict(name='review-finite-challenger',requires=expected,required_kinds={k:'OWNER_DECISION' if k=='routing' else 'OBSERVED' for k in values}))
    records=[dict(id=k,scope=state_scope,axis=k,value=v,authority='fixture',kind='OWNER_DECISION' if k=='routing' else 'OBSERVED',
                  opened=True,effective_at=10,available_at=10,source_revision=cr['case_sha256'],locator='synthetic:'+k) for k,v in values.items()]
    sr=state.reconcile(contract,records)
    return dict(coverage=cv,lineage=lr,temporal=tr,challenge=cr,transfer=tx,state=sr)


class IntegrationTests(unittest.TestCase):
    def test_six_owner_chain(self):
        x=evidence_case()
        self.assertEqual(x['coverage']['counts']['meets_required'],2)
        self.assertEqual(x['lineage']['pairs'][0]['status'],'SHARED_ASSUMPTION')
        self.assertEqual(x['challenge']['dependence'],'OBSERVED_SHARED')
        self.assertEqual(x['challenge']['challenge'],'ROBUSTNESS_BOUNDARY_WITNESS')
        self.assertEqual(x['temporal']['verdict'],'ORDER_SUPPORTED')
        self.assertEqual(x['transfer']['items']['challenge']['destination'],'ACCEPT_AS_REFERENCE')
        self.assertEqual(x['state']['action']['status'],'DECLARED_PREREQUISITES_MET')
    def test_old_source_cannot_complete_current_coverage(self):
        x=evidence_case(old_source=True)
        self.assertEqual(x['coverage']['counts']['meets_required'],1)
        self.assertNotEqual(x['challenge']['dependence'],'OBSERVED_SHARED')
        self.assertEqual(x['state']['action']['status'],'HOLD')
    def test_late_source_is_not_historically_available(self):
        x=evidence_case(late=True)
        self.assertEqual(x['temporal']['verdict'],'ORDER_CONTRADICTED')
        self.assertEqual(x['state']['action']['status'],'HOLD')
    def test_wrong_recipient_not_available(self):
        x=evidence_case(wrong_recipient=True)
        self.assertEqual(x['temporal']['verdict'],'BINDING_UNRESOLVED')
        self.assertEqual(x['state']['action']['status'],'HOLD')
    def test_other_target_not_corroboration(self):
        x=evidence_case(wrong_target=True)
        self.assertEqual(x['lineage']['excluded'],[{'node_id':'spec-B','reason':'TARGET_MISMATCH'}])
        self.assertEqual(x['challenge']['dependence'],'INDEPENDENCE_UNRESOLVED')
        self.assertEqual(x['state']['action']['status'],'HOLD')
    def test_packet_read_not_original_read(self):
        x=evidence_case(missing_original=True)
        self.assertEqual(x['transfer']['items']['challenge']['destination'],'HOLD_DEPENDENCY')
        self.assertEqual(x['state']['action']['status'],'HOLD')
    def test_changed_source_revision_needs_rederivation(self):
        x=evidence_case(changed_dependency=True)
        blocked=x['transfer']['items']['challenge']['blocked_routes'][0]['blocked']
        self.assertIn({'id':'spec-B','reason':'DEPENDENCY_RECORD_MISMATCH'},blocked)
        self.assertEqual(x['state']['action']['status'],'HOLD')
    def test_new_destination_needs_scoped_receipts(self):
        x=evidence_case(changed_destination=True)
        self.assertEqual(x['transfer']['items']['challenge']['destination'],'REQUEST_SCOPE')
        self.assertEqual(x['state']['action']['status'],'HOLD')
    def test_owner_hold_preserves_computation(self):
        x=evidence_case(owner_hold=True)
        self.assertEqual(x['challenge']['challenge'],'ROBUSTNESS_BOUNDARY_WITNESS')
        self.assertEqual(x['state']['action']['status'],'HOLD')
    def test_change_noise_changes_identifiability_not_original_scope(self):
        a=evidence_case(); b=evidence_case(noisy=True)
        self.assertNotEqual(a['challenge']['case_sha256'],b['challenge']['case_sha256'])
        self.assertEqual(a['challenge']['baseline'],b['challenge']['baseline'])
        p=lambda x: next(y for y in x['challenge']['protocols'] if y['id']=='reference')
        self.assertTrue(p(a)['identifies_target']); self.assertFalse(p(b)['identifies_target'])
    def test_zero_test_not_full_target_discriminator(self):
        x=evidence_case(); p=next(y for y in x['challenge']['protocols'] if y['id']=='zero-test')
        self.assertTrue(p['separates_cross_scope']); self.assertFalse(p['identifies_target'])
    def test_reference_is_not_replication_or_authority(self):
        x=evidence_case()
        self.assertFalse(x['lineage']['authenticates_evidence'])
        self.assertFalse(x['transfer']['native_authority_granted'])
        self.assertFalse(x['transfer']['transfer_performed'])
        self.assertFalse(x['transfer']['claim_validity_established'])
        self.assertEqual(x['transfer']['items']['challenge']['evidence_class'],'CONDITIONAL')
        self.assertEqual(x['challenge']['execution'],'FINITE_MODEL_CHECK_ONLY')


if __name__=='__main__': unittest.main()
