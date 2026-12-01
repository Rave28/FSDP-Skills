"""Synthetic contract cases; no actual human or host permission is asserted."""
import copy
import hashlib
import itertools
import json
import pathlib
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from scope_projection import project, strict_loads


def grant(gid, seq, issuer, recipient, actions, *, parent=None, delegable=(), expires=None, requires=()):
    return dict(kind='grant', id=gid, seq=seq, issuer=issuer, recipient=recipient,
                actions=list(actions), parent=parent, delegable=list(delegable),
                expires_at=expires, requires=list(requires), source='synthetic:' + gid)


def revoke(rid, seq, issuer, target, actions):
    return dict(kind='revoke', id=rid, seq=seq, issuer=issuer, target=target,
                actions=list(actions), source='synthetic:' + rid)


def packet(events=(), *, subject='worker', cutoff=10, requested=('read', 'write')):
    actions = {a:dict(account='test-account', workspace='test-workspace', resource='repo-A',
                      revision='rev-1', operation=a) for a in ('read', 'write')}
    actions['other'] = dict(actions['write'], account='other-account')
    p = dict(schema=1, actions=actions, events=list(events), subject=subject,
             as_of=cutoff, requested=list(requested), conditions=[], reviews={})
    for a in requested:
        p['reviews'][a] = dict(subject=subject, as_of=cutoff, state='CLEAR',
                               source='synthetic:review', context_sha256=fixture_binding(p, a))
    return p


def fixture_binding(p, a):
    # Construct exact canonical context independently from the implementation.
    record={'schema':1,'subject':p['subject'],'as_of':p['as_of'],'action_id':a,
            'action':p['actions'][a],'events':[e for e in p['events'] if e['seq']<=p['as_of'] and a in e['actions']]}
    return hashlib.sha256(json.dumps(record, ensure_ascii=False, separators=(',',':'), sort_keys=True).encode()).hexdigest()


def statuses(p):
    return {a:r['status'] for a,r in project(p)['results'].items()}


class ScopeTests(unittest.TestCase):
    def setUp(self):
        self.root = grant('g1', 1, 'owner', 'worker', ['read','write'])
        self.chain = [grant('p', 1, 'owner', 'middle', ['read','write'], delegable=['read','write']),
                      grant('c', 2, 'middle', 'worker', ['read','write'], parent='p')]

    def test_partial_revocation(self):
        p=packet([self.root,revoke('r',2,'owner','g1',['write'])])
        self.assertEqual(statuses(p),{'read':'RECORDED_IN_SCOPE','write':'REVOKED_OR_EXPIRED'})

    def test_revocation_propagates_only_affected_atom(self):
        p=packet(self.chain+[revoke('r',3,'owner','p',['write'])])
        self.assertEqual(statuses(p),{'read':'RECORDED_IN_SCOPE','write':'REVOKED_OR_EXPIRED'})
        self.assertEqual(project(p)['results']['write']['inactive_supports'][0]['revocations'],['r'])

    def test_independent_grant_survives_parent_revocation(self):
        p=packet(self.chain+[grant('ind',3,'owner','worker',['write']),revoke('r',4,'owner','p',['write'])])
        result=project(p)['results']['write']
        self.assertEqual(result['status'],'RECORDED_IN_SCOPE')
        self.assertEqual(result['active_supports'],[['ind']])
        self.assertEqual(result['inactive_supports'][0]['chain'],['c','p'])

    def test_revoked_grant_not_revived_by_new_parent(self):
        p=packet(self.chain+[revoke('r',3,'owner','p',['write']),grant('new',4,'owner','middle',['write'],delegable=['write'])])
        self.assertEqual(statuses(p)['write'],'REVOKED_OR_EXPIRED')

    def test_new_child_can_use_new_parent(self):
        p=packet(self.chain+[revoke('r',3,'owner','p',['write']),grant('new',4,'owner','middle',['write'],delegable=['write']),grant('child2',5,'middle','worker',['write'],parent='new')])
        self.assertEqual(project(p)['results']['write']['active_supports'],[['child2','new']])

    def test_future_revocation_does_not_change_past_projection(self):
        self.assertEqual(statuses(packet(self.chain+[revoke('r',9,'owner','p',['write'])],cutoff=8))['write'],'RECORDED_IN_SCOPE')

    def test_expiry_is_exclusive(self):
        g=grant('g',1,'owner','worker',['write'],expires=10)
        self.assertEqual(statuses(packet([g],cutoff=9))['write'],'RECORDED_IN_SCOPE')
        self.assertEqual(statuses(packet([g],cutoff=10))['write'],'REVOKED_OR_EXPIRED')

    def test_parent_expiry_propagates(self):
        p=copy.deepcopy(self.chain);p[0]['expires_at']=5
        self.assertEqual(statuses(packet(p))['read'],'REVOKED_OR_EXPIRED')

    def test_scope_is_exact_no_cross_account(self):
        p=packet([self.root],requested=['other'])
        self.assertEqual(statuses(p)['other'],'NO_MATCHING_RECORD')

    def test_different_subject_is_not_granted(self):
        self.assertEqual(statuses(packet([self.root],subject='other-worker'))['read'],'NO_MATCHING_RECORD')

    def test_missing_review_does_not_clear_scope(self):
        p=packet([self.root]);del p['reviews']['write']
        self.assertEqual(statuses(p),{'read':'RECORDED_IN_SCOPE','write':'UNRESOLVED'})

    def test_stale_review_affects_only_one_action(self):
        p=packet([self.root]);p['reviews']['write']['as_of']=9
        self.assertEqual(statuses(p),{'read':'RECORDED_IN_SCOPE','write':'UNRESOLVED'})

    def test_wrong_subject_review_is_unresolved(self):
        p=packet([self.root]);p['reviews']['write']['subject']='other-worker'
        self.assertEqual(statuses(p)['write'],'UNRESOLVED')

    def test_explicit_exclusion_not_overridden_by_positive_support(self):
        p=packet([self.root]);p['reviews']['write']['state']='EXCLUDED'
        self.assertEqual(statuses(p)['write'],'EXPLICITLY_EXCLUDED')

    def test_unresolved_conflict_not_overridden_by_positive_support(self):
        p=packet([self.root]);p['reviews']['write']['state']='UNRESOLVED'
        self.assertEqual(statuses(p)['write'],'UNRESOLVED')

    def test_unknown_inherited_condition(self):
        g=copy.deepcopy(self.chain);g[0]['requires']=['check'];p=packet(g)
        self.assertEqual(statuses(p)['write'],'UNRESOLVED')

    def test_condition_observation_is_action_subject_time_bound(self):
        g=copy.deepcopy(self.chain);g[0]['requires']=['check'];p=packet(g)
        obs=dict(grant='p',action='read',condition='check',subject='worker',as_of=10,state='SATISFIED',source='synthetic:check',context_sha256=fixture_binding(p,'read'))
        p['conditions']=[obs]
        self.assertEqual(statuses(p),{'read':'RECORDED_IN_SCOPE','write':'UNRESOLVED'})
        for key,value in [('as_of',9),('subject','another')]:
            q=copy.deepcopy(p);q['conditions'][0][key]=value
            self.assertEqual(statuses(q)['read'],'UNRESOLVED')

    def test_condition_false_is_not_revocation(self):
        g=grant('g',1,'owner','worker',['write'],requires=['check']);p=packet([g])
        p['conditions']=[dict(grant='g',action='write',condition='check',subject='worker',as_of=10,state='UNSATISFIED',source='synthetic:check',context_sha256=fixture_binding(p,'write'))]
        self.assertEqual(statuses(p)['write'],'UNRESOLVED')

    def test_independent_unconditional_support_survives_unknown_condition(self):
        g=grant('g',1,'owner','worker',['write'],requires=['check']);p=packet([g,grant('h',2,'owner','worker',['write'])])
        self.assertEqual(project(p)['results']['write']['active_supports'],[['h']])
        self.assertEqual(statuses(p)['write'],'RECORDED_IN_SCOPE')

    def test_grant_without_delegation_not_admissible(self):
        g=copy.deepcopy(self.chain);g[0]['delegable']=[]
        with self.assertRaises(ValueError):project(packet(g))

    def test_no_child_after_parent_revoked(self):
        g=[self.chain[0],revoke('r',2,'owner','p',['write']),grant('c',3,'middle','worker',['write'],parent='p')]
        with self.assertRaises(ValueError):project(packet(g))

    def test_wrong_issuer_revocation_rejected(self):
        with self.assertRaises(ValueError):project(packet([self.root,revoke('r',2,'stranger','g1',['write'])]))

    def test_duplicate_event_and_ambiguous_order_rejected(self):
        for g in (grant('g1',2,'owner','worker',['read']),grant('g2',1,'owner','worker',['read'])):
            with self.assertRaises(ValueError):project(packet([self.root,g]))

    def test_duplicate_atom_identity_rejected(self):
        p=packet([self.root]);p['actions']['other']=dict(p['actions']['write'])
        with self.assertRaises(ValueError):project(p)

    def test_unknown_fields_not_silently_ignored(self):
        p=packet([self.root]);p['events'][0]['deny_all']=True
        with self.assertRaises(ValueError):project(p)

    def test_duplicate_json_keys_rejected(self):
        with self.assertRaises(ValueError):strict_loads('{"a":1,"a":2}')

    def test_no_permission_or_execution_claim(self):
        r=project(packet([self.root]))
        self.assertEqual(r['host_permission_state'],'NOT_CHECKED')
        self.assertEqual(r['execution_state'],'NOT_EXECUTED')

    def test_exhaustive_two_support_two_atom_cases(self):
        # Independent finite oracle: each atom survives iff at least one original support survives.
        atoms=['read','write']; checked=0
        for bits in itertools.product([False,True],repeat=4):
            events=[grant('a',1,'owner','worker',atoms),grant('b',2,'owner','worker',atoms)]
            for i,(g,atom) in enumerate(itertools.product(['a','b'],atoms)):
                if bits[i]:events.append(revoke('r'+str(i),3+i,'owner',g,[atom]))
            got=statuses(packet(events))
            expected={atom:('REVOKED_OR_EXPIRED' if bits[j] and bits[j+2] else 'RECORDED_IN_SCOPE') for j,atom in enumerate(atoms)}
            self.assertEqual(got,expected);checked+=1
        self.assertEqual(checked,16)

    def test_context_revision_change_invalidates_review(self):
        p=packet([self.root]);p['actions']['write']['revision']='rev-2'
        self.assertEqual(statuses(p)['write'],'UNRESOLVED')
        self.assertEqual(statuses(p)['read'],'RECORDED_IN_SCOPE')

    def test_appended_relevant_event_requires_review_rebinding(self):
        p=packet([self.root]);p['events'].append(revoke('r',2,'owner','g1',['write']))
        self.assertEqual(statuses(p),{'read':'RECORDED_IN_SCOPE','write':'UNRESOLVED'})

    def test_future_event_does_not_invalidate_review(self):
        p=packet([self.root],cutoff=2);p['events'].append(revoke('r',3,'owner','g1',['write']))
        self.assertEqual(statuses(p)['write'],'RECORDED_IN_SCOPE')

    def test_review_is_not_portable_across_action_aliases(self):
        p=packet([self.root]);p['reviews']['write']=dict(p['reviews']['read'])
        self.assertEqual(statuses(p)['write'],'UNRESOLVED')

    def test_old_condition_does_not_satisfy_new_context(self):
        p=packet([grant('g',1,'owner','worker',['write'],requires=['check'])])
        p['conditions']=[dict(grant='g',action='write',condition='check',subject='worker',as_of=10,
                              state='SATISFIED',source='synthetic:check',context_sha256=fixture_binding(p,'write'))]
        self.assertEqual(statuses(p)['write'],'RECORDED_IN_SCOPE')
        p['actions']['write']['revision']='rev-2'
        p['reviews']['write']['context_sha256']=fixture_binding(p,'write')
        self.assertEqual(statuses(p)['write'],'UNRESOLVED')

    def test_unrelated_event_preserves_existing_review(self):
        p=packet([self.root]);p['events'].append(grant('other',2,'owner','worker',['other']))
        self.assertEqual(statuses(p),{'read':'RECORDED_IN_SCOPE','write':'RECORDED_IN_SCOPE'})

    def test_returned_context_matches_canonical_fixture(self):
        p=packet([self.root]);p['reviews']={}
        self.assertEqual(project(p)['results']['write']['context_sha256'],fixture_binding(p,'write'))
        self.assertEqual(statuses(p)['write'],'UNRESOLVED')

    def test_exhaustive_three_level_chain_and_independent_support(self):
        atoms=['read','write']; checked=0
        for bits in itertools.product([False,True],repeat=8):
            events=[grant('p',1,'owner','mid1',atoms,delegable=atoms),
                    grant('q',2,'mid1','mid2',atoms,parent='p',delegable=atoms),
                    grant('c',3,'mid2','worker',atoms,parent='q'),
                    grant('i',4,'owner','worker',atoms)]
            for k,((g,issuer),atom) in enumerate(itertools.product([('p','owner'),('q','mid1'),('c','mid2'),('i','owner')],atoms)):
                if bits[k]:events.append(revoke('r'+str(k),5+k,issuer,g,[atom]))
            got=statuses(packet(events,cutoff=20))
            for j,atom in enumerate(atoms):
                chain_active=not (bits[j] or bits[j+2] or bits[j+4])
                direct_active=not bits[j+6]
                self.assertEqual(got[atom],'RECORDED_IN_SCOPE' if chain_active or direct_active else 'REVOKED_OR_EXPIRED')
            checked+=1
        self.assertEqual(checked,256)

    def test_future_grant_is_not_a_past_approval(self):
        p=packet([grant('future',11,'owner','worker',['write'])],cutoff=10)
        self.assertEqual(statuses(p)['write'],'NO_MATCHING_RECORD')

    def test_cli_success_and_invalid_input(self):
        with tempfile.TemporaryDirectory() as d:
            f=pathlib.Path(d)/'packet.json';f.write_text(json.dumps(packet([self.root])))
            cmd=[sys.executable,'-B',str(ROOT/'scripts/scope_projection.py'),str(f)]
            r=subprocess.run(cmd,capture_output=True,text=True)
            self.assertEqual(r.returncode,0,r.stderr)
            self.assertEqual(json.loads(r.stdout)['results']['read']['status'],'RECORDED_IN_SCOPE')
            f.write_text('{"schema":1,"schema":2}')
            r=subprocess.run(cmd,capture_output=True,text=True)
            self.assertEqual(r.returncode,2)
            self.assertFalse(r.stdout)


if __name__=='__main__':unittest.main()
