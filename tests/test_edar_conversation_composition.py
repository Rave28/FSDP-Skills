"""Finite EDAR inter-owner contract; no provider calls, permission or UI effects."""
import copy
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]


def load(owner, script):
    path = ROOT / 'skills' / owner / 'scripts' / (script + '.py')
    spec = importlib.util.spec_from_file_location(script, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


ci = load('ci-cd-and-automation', 'check_ci_evidence')
lhe = load('long-horizon-executor', 'edar_resume')
aid = load('adaptive-interaction-design', 'edar_wait_view')


def fixture():
    e = dict(repository_id=42, workflow_id=5, run_id=100, run_attempt=1,
             event='pull_request', ref='refs/pull/7/merge', head_sha='a'*40,
             tested_sha='b'*40, target_sha='a'*40, workflow_revision='c'*40,
             acceptance_id='required-v1', required_jobs={'test':['verify']},
             required_artifacts={})
    job = dict(key='test', run_id=100, run_attempt=1, tested_sha='b'*40,
               status='completed', conclusion='success', executed=True,
               steps={'verify':dict(status='completed', conclusion='success',
                                    executed=True, outcome='success')})
    o = dict(evidence_kind='EXTERNAL_OBSERVED', evidence_ref='synthetic:ci',
             fresh=True, current_target_sha='a'*40, latest_attempt=1,
             run={**{k:e[k] for k in ci.IDENTITY}, 'status':'completed',
                  'conclusion':'success'}, jobs_complete=True, jobs=[job])
    b = dict(project='sample', task='verify-ci', gate='gate-1',
             target_revision=e['target_sha'],
             attempt_key='repo:42/workflow:5/run:100/attempt:1',
             acceptance_id=e['acceptance_id'], consumer_id='next-task')
    return dict(expected=e, observed=o), b


def compose(doc, b, domain_admitted=False, authority='valid', effect='not_started', locale='en'):
    result = ci.assess(doc)
    # CONTRACT_MATCH is a local consistency result, not provider admission.
    mapping = {'AWAITING_EXTERNAL_RESULT':'pending', 'FAILED':'failed',
               'RECOVERY_REQUIRED':'recovery', 'SOURCE_UNAVAILABLE':'unavailable'}
    state = 'accepted' if domain_admitted and result['status']=='CONTRACT_MATCH' else mapping.get(result['status'], 'unknown')
    current = copy.deepcopy(b)
    if result['status']=='BINDING_CHANGED':
        current['attempt_key'] += ':changed'
    observation = dict(binding=copy.deepcopy(b), state=state,
                       evidence_kind='EXTERNAL_OBSERVED', fresh=True,
                       evidence_ref='synthetic:domain-declaration')
    r = lhe.assess(dict(expected=b, current=current, observation=observation,
                        authority=authority, effect=effect, prior_reconciliation=False,
                        independent_ready=['independent-docs']))
    # The independently ready frontier is intentionally completed before displaying a card.
    v = aid.project(dict(locale=locale, gate=b['gate'], binding=b, state=r['dependency'],
                         consumer_action=r['consumer_action'], native_supported=True,
                         plain_text=False, protected=False, independent_ready=False))
    return result, r, v


class EDARComposition(unittest.TestCase):
    def test_pending_signal_is_verification_only(self):
        d,b=fixture(); d['observed']['run'].update(status='in_progress',conclusion=None)
        c,r,v=compose(d,b)
        self.assertEqual(r['consumer_action'],'WAIT_FOR_SIGNAL')
        self.assertFalse(c['verified_ci_success'])
        self.assertEqual(json.loads(v['request'].split('EDAR.1 ',1)[1]), b)
        self.assertEqual(v['request'],v['fallback'])
        self.assertEqual(v['effect'],'REQUEST_VERIFICATION_OR_EVIDENCE_ONLY')
        self.assertEqual(r['independent_ready'],['independent-docs'])

    def test_consistency_is_not_admission(self):
        d,b=fixture(); c,r,v=compose(d,b)
        self.assertEqual(c['status'],'CONTRACT_MATCH'); self.assertFalse(c['verified_ci_success'])
        self.assertEqual(r['consumer_action'],'VERIFY_RESULT')
        self.assertNotEqual(v['title'],'Awaiting external result')
        _,r,v=compose(d,b,domain_admitted=True)
        self.assertEqual(r['consumer_action'],'RESUME_ELIGIBLE')
        self.assertEqual(v['mode'],'ROUTE_CURRENT_STATE')

    def test_stale_revision_or_attempt(self):
        for field,value in [('current_target_sha','f'*40),('latest_attempt',2)]:
            d,b=fixture();d['observed'][field]=value
            c,r,v=compose(d,b,domain_admitted=True)
            self.assertEqual(c['status'],'BINDING_CHANGED')
            self.assertEqual(r['consumer_action'],'RECONCILE_BINDING')
            self.assertNotIn('request',v)

    def test_revocation_uncertain_and_done(self):
        d,b=fixture()
        for authority,effect,expected in [('revoked','not_started','AUTHORITY_HOLD'),
                                          ('revoked','unknown','RECONCILE_PRIOR_EFFECT'),
                                          ('valid','verified_done','ALREADY_COMPLETED')]:
            _,r,v=compose(d,b,True,authority,effect)
            self.assertEqual(r['consumer_action'],expected)
            self.assertNotIn('request',v)

    def test_failure_and_language_parity(self):
        d,b=fixture();d['observed']['run']['conclusion']='failure'
        _,r,v=compose(d,b); self.assertEqual(r['consumer_action'],'DIAGNOSE_FAILURE')
        self.assertNotIn('request',v)
        d['observed']['run'].update(status='queued',conclusion=None)
        for lang in ('en','ar','fr'):
            _,r,v=compose(d,b,locale=lang)
            self.assertEqual(r['consumer_action'],'WAIT_FOR_SIGNAL')
            self.assertEqual(json.loads(v['request'].split('EDAR.1 ',1)[1]),b)

    def test_new_owner_suites_discoverable(self):
        # Existing root unittest discovery now covers the two new owner suites.
        for owner in ('adaptive-interaction-design','ci-cd-and-automation'):
            p=ROOT/'skills'/owner
            with self.subTest(owner=owner):
                proc=subprocess.run([sys.executable,'-B','-m','unittest','discover','-s','scripts','-p','test_*.py'],cwd=p,capture_output=True,text=True,timeout=120)
                self.assertEqual(proc.returncode,0,proc.stdout+proc.stderr)
        p=ROOT/'skills'/'adaptive-interaction-design'
        proc=subprocess.run([sys.executable,'-B','scripts/validate_examples.py'],cwd=p,capture_output=True,text=True,timeout=120)
        self.assertEqual(proc.returncode,0,proc.stdout+proc.stderr)
        self.assertIn('ALL ASSERTIONS PASSED',proc.stdout)

if __name__=='__main__': unittest.main()
