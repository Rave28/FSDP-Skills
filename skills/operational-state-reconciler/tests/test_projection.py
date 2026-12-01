import copy
import itertools
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'scripts'))
from state_projection import reconcile

SCOPE = dict(project='FSDP', item='W02C.3', branch='main', revision='r2')

def contract():
    def axis(values, sources):
        return {'values': values, 'sources': sources}
    observed = {'rank': 2, 'kind': 'OBSERVED'}
    reported = {'rank': 1, 'kind': 'REPORTED'}
    return {
        'scope': SCOPE.copy(), 'as_of': 20,
        'axes': {
            'activity': axis(['DONE','IN_PROGRESS','BLOCKED'], {'ledger': observed, 'summary': reported}),
            'merge': axis(['YES','NO'], {'repo': observed, 'summary': reported}),
            'ci': axis(['SUCCESS','FAILURE','RUNNING'], {'ci': observed, 'summary': reported}),
            'routing': axis(['CONTINUE','HOLD'], {'owner': {'rank': 2, 'kind': 'OWNER_DECISION'}}),
            'native': axis(['INSTALLED','UNKNOWN'], {'host': observed}),
        },
        'completion': {'merge':'YES', 'ci':'SUCCESS'},
        'action': {'name':'review-next-owner', 'requires': {'routing':'CONTINUE','merge':'YES','ci':'SUCCESS'},
                   'required_kinds': {'routing':'OWNER_DECISION','merge':'OBSERVED','ci':'OBSERVED'}},
    }

def rec(id, axis, value, authority, t=10, **kw):
    kind = {'owner':'OWNER_DECISION','summary':'REPORTED'}.get(authority,'OBSERVED')
    return dict(id=id, scope=SCOPE.copy(), axis=axis, value=value, authority=authority,
                kind=kind, effective_at=t, available_at=t, opened=True,
                locator='source:'+id, source_revision='s1', **{}) | kw

class StateTests(unittest.TestCase):
    def project(self,*rows,c=None): return reconcile(c or contract(),list(rows))
    def test_older_ledger_not_merge_truth(self):
        p=self.project(rec('l','activity','IN_PROGRESS','ledger'),rec('m','merge','YES','repo'))
        self.assertEqual(p['axes']['activity']['value'],'IN_PROGRESS')
        self.assertEqual(p['axes']['merge']['value'],'YES')
        self.assertEqual(p['completion']['status'],'UNESTABLISHED')
    def test_closed_criteria_do_not_install(self):
        p=self.project(rec('m','merge','YES','repo'),rec('c','ci','SUCCESS','ci'))
        self.assertEqual(p['completion']['status'],'CRITERIA_MET')
        self.assertEqual(p['axes']['native']['status'],'MISSING_EVIDENCE')
    def test_reported_done_not_completion(self):
        p=self.project(rec('s','activity','DONE','summary'))
        self.assertEqual(p['axes']['activity']['value'],'DONE')
        self.assertEqual(p['completion']['status'],'SOURCE_REPORTED_DONE')
    def test_wrong_revision_ci(self):
        p=self.project(rec('m','merge','YES','repo'),rec('c','ci','SUCCESS','ci',scope=SCOPE|{'revision':'r1'}))
        self.assertEqual(p['completion']['status'],'UNESTABLISHED')
        self.assertEqual(p['excluded']['c'],'OTHER_SCOPE')
    def test_wrong_branch(self):
        p=self.project(rec('c','ci','SUCCESS','ci',scope=SCOPE|{'branch':'pr'}))
        self.assertEqual(p['axes']['ci']['status'],'MISSING_EVIDENCE')
    def test_wrong_item(self):
        self.assertEqual(self.project(rec('c','ci','SUCCESS','ci',scope=SCOPE|{'item':'W02C.2'}))['excluded']['c'],'OTHER_SCOPE')
    def test_wrong_project(self):
        self.assertEqual(self.project(rec('c','ci','SUCCESS','ci',scope=SCOPE|{'project':'other'}))['excluded']['c'],'OTHER_SCOPE')
    def test_retroactive_publication(self):
        p=self.project(rec('c','ci','SUCCESS','ci',t=10,available_at=21))
        self.assertEqual(p['excluded']['c'],'NOT_AVAILABLE_AS_OF')
    def test_future_effective_owner_decision(self):
        p=self.project(rec('o','routing','CONTINUE','owner',t=21,available_at=10))
        self.assertEqual(p['excluded']['o'],'NOT_EFFECTIVE_AS_OF')
    def test_same_rank_later_effective_not_later_publication(self):
        p=self.project(rec('a','ci','RUNNING','ci',t=8,available_at=18),rec('b','ci','SUCCESS','ci',t=12,available_at=13))
        self.assertEqual(p['axes']['ci']['value'],'SUCCESS')
        self.assertIn('a',p['axes']['ci']['superseded'])
    def test_newer_low_rank_does_not_override(self):
        p=self.project(rec('a','ci','SUCCESS','ci',t=8),rec('b','ci','FAILURE','summary',t=19))
        self.assertEqual(p['axes']['ci']['value'],'SUCCESS')
        self.assertIn('b',p['axes']['ci']['lower_authority'])
    def test_equal_rank_time_conflict(self):
        p=self.project(rec('a','ci','SUCCESS','ci'),rec('b','ci','FAILURE','ci'))
        self.assertEqual(p['axes']['ci']['status'],'UNRESOLVED_CONFLICT')
        self.assertIsNone(p['axes']['ci']['value'])
    def test_equal_rank_same_value_retains_supports(self):
        p=self.project(rec('a','ci','SUCCESS','ci'),rec('b','ci','SUCCESS','ci'))
        self.assertEqual(p['axes']['ci']['supports'],['a','b'])
    def test_unopened_competing_new_record_blocks(self):
        p=self.project(rec('a','ci','SUCCESS','ci'),rec('b','ci','FAILURE','ci',t=15,opened=False))
        self.assertEqual(p['axes']['ci']['status'],'PROVISIONAL')
        self.assertEqual(p['axes']['ci']['value'],'SUCCESS')
    def test_older_unopened_does_not_block(self):
        p=self.project(rec('a','ci','SUCCESS','ci'),rec('b','ci','FAILURE','ci',t=5,opened=False))
        self.assertEqual(p['axes']['ci']['status'],'CURRENT_SUPPORTED')
    def test_unopened_equal_value_not_a_conflict(self):
        p=self.project(rec('a','ci','SUCCESS','ci'),rec('b','ci','SUCCESS','ci',t=15,opened=False))
        self.assertEqual(p['axes']['ci']['status'],'PROVISIONAL')
    def test_unknown_effective_time_holds(self):
        p=self.project(rec('a','ci','SUCCESS','ci'),rec('b','ci','FAILURE','ci',effective_at=None))
        self.assertEqual(p['axes']['ci']['status'],'PROVISIONAL')
    def test_unknown_available_time_holds(self):
        p=self.project(rec('a','ci','SUCCESS','ci'),rec('b','ci','FAILURE','ci',available_at=None))
        self.assertEqual(p['axes']['ci']['status'],'PROVISIONAL')
    def test_unknown_low_authority_does_not_hold(self):
        p=self.project(rec('a','ci','SUCCESS','ci'),rec('b','ci','FAILURE','summary',effective_at=None))
        self.assertEqual(p['axes']['ci']['status'],'CURRENT_SUPPORTED')
    def test_unauthorized_source_not_accepted(self):
        p=self.project(rec('s','routing','CONTINUE','summary'))
        self.assertEqual(p['excluded']['s'],'UNDECLARED_AUTHORITY')
    def test_wrong_kind_not_accepted(self):
        p=self.project(rec('s','ci','SUCCESS','ci',kind='REPORTED'))
        self.assertEqual(p['excluded']['s'],'KIND_MISMATCH')
    def test_owner_hold_retains_completion(self):
        p=self.project(rec('m','merge','YES','repo'),rec('c','ci','SUCCESS','ci'),rec('o','routing','HOLD','owner'))
        self.assertEqual(p['completion']['status'],'CRITERIA_MET')
        self.assertEqual(p['action']['status'],'HOLD')
    def test_ready_only_with_independent_requirements(self):
        p=self.project(rec('m','merge','YES','repo'),rec('c','ci','SUCCESS','ci'),rec('o','routing','CONTINUE','owner'))
        self.assertEqual(p['action']['status'],'DECLARED_PREREQUISITES_MET')
        self.assertEqual(p['action']['name'],'review-next-owner')
    def test_report_cannot_satisfy_execution_requirement(self):
        p=self.project(rec('m','merge','YES','summary'),rec('c','ci','SUCCESS','summary'),rec('o','routing','CONTINUE','owner'))
        self.assertEqual(p['completion']['status'],'UNESTABLISHED')
        self.assertEqual(p['action']['status'],'HOLD')
    def test_observed_failure(self):
        p=self.project(rec('m','merge','YES','repo'),rec('c','ci','FAILURE','ci'))
        self.assertEqual(p['completion']['status'],'CRITERIA_NOT_MET')
    def test_empty_completion_not_vacuous_success(self):
        c=contract();c['completion']={}
        self.assertEqual(self.project(c=c)['completion']['status'],'NOT_SPECIFIED')
    def test_empty_action_not_vacuous_permission(self):
        c=contract();c['action']['requires']={};c['action']['required_kinds']={}
        self.assertEqual(self.project(c=c)['action']['status'],'HOLD')
    def test_identical_duplicate_id_is_not_two_supports(self):
        r=rec('c','ci','SUCCESS','ci');p=self.project(r,copy.deepcopy(r))
        self.assertEqual(p['axes']['ci']['supports'],['c'])
    def test_conflicting_duplicate_id_rejected(self):
        with self.assertRaises(ValueError):self.project(rec('c','ci','SUCCESS','ci'),rec('c','ci','FAILURE','ci'))
    def test_bool_time_rejected(self):
        with self.assertRaises(ValueError):self.project(rec('c','ci','SUCCESS','ci',t=True))
    def test_actual_observation_cannot_predate_event(self):
        with self.assertRaises(ValueError):self.project(rec('c','ci','SUCCESS','ci',t=15,available_at=10))
    def test_bad_value_rejected(self):
        with self.assertRaises(ValueError):self.project(rec('c','ci','DONE','ci'))
    def test_unknown_axis_rejected(self):
        with self.assertRaises(ValueError):self.project(rec('c','unknown','DONE','ci'))
    def test_independent_axis_change_does_not_change_ci_binding(self):
        a=rec('c','ci','SUCCESS','ci');p=self.project(a);q=self.project(a,rec('o','routing','HOLD','owner'))
        self.assertEqual(p['axes']['ci']['binding'],q['axes']['ci']['binding'])
        self.assertNotEqual(p['binding'],q['binding'])
    def test_revised_evidence_changes_binding(self):
        a=rec('c','ci','SUCCESS','ci');p=self.project(a);q=self.project(a|{'source_revision':'s2'})
        self.assertNotEqual(p['axes']['ci']['binding'],q['axes']['ci']['binding'])
    def test_out_of_scope_does_not_change_current_binding(self):
        a=rec('c','ci','SUCCESS','ci');p=self.project(a);q=self.project(a,rec('x','ci','FAILURE','ci',scope=SCOPE|{'revision':'r1'}))
        self.assertEqual(p['binding'],q['binding'])
    def test_result_does_not_alias_input(self):
        a=rec('c','ci','SUCCESS','ci');p=self.project(a);a['scope']['revision']='changed'
        self.assertEqual(p['scope']['revision'],'r2')
    def test_permutation_invariance(self):
        rows=[rec('m','merge','YES','repo'),rec('c','ci','SUCCESS','ci'),rec('o','routing','CONTINUE','owner')]
        expected=self.project(*rows)
        for x in itertools.permutations(rows):self.assertEqual(self.project(*x),expected)
    def test_exhaustive_completion_and_action(self):
        # 3 x 4 x 3 = 36 states, compare against independent truth table.
        for merge,ci,route in itertools.product([None,'YES','NO'],[None,'SUCCESS','FAILURE','RUNNING'],[None,'CONTINUE','HOLD']):
            rows=[rec('m','merge',merge,'repo')] if merge else []
            if ci: rows.append(rec('c','ci',ci,'ci'))
            if route: rows.append(rec('r','routing',route,'owner'))
            p=self.project(*rows)
            self.assertEqual(p['completion']['status']=='CRITERIA_MET',merge=='YES' and ci=='SUCCESS')
            self.assertEqual(p['action']['status']=='DECLARED_PREREQUISITES_MET',merge=='YES' and ci=='SUCCESS' and route=='CONTINUE')

    def test_observed_route_cannot_replace_required_owner_decision(self):
        c=contract();c['axes']['routing']['sources']['host']={'rank':2,'kind':'OBSERVED'}
        p=self.project(rec('m','merge','YES','repo'),rec('c','ci','SUCCESS','ci'),rec('h','routing','CONTINUE','host'),c=c)
        self.assertEqual(p['action']['status'],'HOLD')
        self.assertEqual(p['action']['checks']['routing'],'UNESTABLISHED')
    def test_owner_decision_cannot_replace_required_observed_ci(self):
        c=contract();c['axes']['ci']['sources']['owner']={'rank':3,'kind':'OWNER_DECISION'}
        p=self.project(rec('m','merge','YES','repo'),rec('c','ci','SUCCESS','owner'),rec('o','routing','CONTINUE','owner'),c=c)
        self.assertEqual(p['action']['status'],'HOLD')
    def test_missing_kind_policy_rejected(self):
        c=contract();del c['action']['required_kinds']['routing']
        with self.assertRaises(ValueError):self.project(c=c)
    def test_reported_kind_cannot_be_action_gate(self):
        c=contract();c['action']['required_kinds']['ci']='REPORTED'
        with self.assertRaises(ValueError):self.project(c=c)
    def test_preserve_recorded_activity_and_flag_evidence_mismatch(self):
        p=self.project(rec('a','activity','IN_PROGRESS','ledger'),rec('m','merge','YES','repo'),rec('c','ci','SUCCESS','ci'))
        self.assertEqual(p['axes']['activity']['value'],'IN_PROGRESS')
        self.assertEqual(p['completion']['activity_alignment'],'CRITERIA_MET_ACTIVITY_NOT_DONE')
    def test_reported_done_with_missing_criteria(self):
        p=self.project(rec('a','activity','DONE','summary'))
        self.assertEqual(p['completion']['activity_alignment'],'ACTIVITY_DONE_CRITERIA_UNESTABLISHED')

if __name__=='__main__': unittest.main()
