"""Development checks for new role-workbench operations, not model/UI trials."""
import copy
import itertools
import random
import unittest
from role_workbench import compile_roles, make_preview, receive_preview, check_allocation


def unit(root, state='held', revision='r1', at=0):
    return {'revision': revision, 'roots': [root], 'state': state, 'available_at': at}


def role(ids, count=1, blocked=(), emits=(), phase='now', distinct=True, kind='use'):
    return {'quota': count, 'eligible': {x:'r1' for x in ids}, 'blocked_tags': list(blocked),
            'emits_tags': list(emits), 'phase': phase, 'kind': kind, 'distinct_roots': distinct}


def example():
    return {'schema': 1, 'contract_id': 'study-v1', 'as_of': 5, 'history_complete': True,
            'evidence': {'a':unit('A'), 'alias':unit('A'), 'b':unit('B'),
                         'c':unit('C','offered',at=6)},
            'history': [], 'roles': {
                'analysis':role(['a'], emits=['development']),
                'holdout':role(['alias','b','c'], blocked=['development','opened'],
                               phase='future',kind='reserve')},
            'exclusive':[], 'locked':{}}


def direct(case, active):
    """Strong direct exhaustive allocation over all role subsets. No helper reuse."""
    active=sorted(active)
    rows=case['evidence']; roles=case['roles']; hist=case['history']; menus=[]
    for r in active:
        spec=roles[r]; choices=[]
        for ids in itertools.combinations(rows,spec['quota']):
            if not set(case['locked'].get(r,[])) <= set(ids): continue
            ok=True
            for a in ids:
                u=rows[a]
                if spec['eligible'].get(a)!=u['revision']: ok=False
                if u['state']=='held' and (u['available_at'] is None or u['available_at']>case['as_of']):ok=False
                if u['state']=='offered' and (spec['phase']!='future' or u['available_at'] is None):ok=False
                if u['state'] not in ('held','offered'):ok=False
                if spec['blocked_tags'] and not case['history_complete']:ok=False
                for event in hist:
                    if event['tag'] in spec['blocked_tags'] and (a==event['evidence_id'] or set(u['roots'])&set(event['roots'])):ok=False
            if spec['distinct_roots'] and any(set(rows[a]['roots'])&set(rows[b]['roots']) for a,b in itertools.combinations(ids,2)):ok=False
            if ok:choices.append(ids)
        menus.append(choices)
    best=None
    for groups in itertools.product(*menus):
        feasible=True
        for i,j in itertools.combinations(range(len(active)),2):
            x,y=active[i],active[j]; a,b=roles[x],roles[y]
            disjoint=(set(a['emits_tags'])&set(b['blocked_tags']) or set(b['emits_tags'])&set(a['blocked_tags']) or [x,y] in case['exclusive'] or [y,x] in case['exclusive'])
            if disjoint and any(set(rows[u]['roots'])&set(rows[v]['roots']) or u==v for u in groups[i] for v in groups[j]):feasible=False
        if feasible:
            n=sum(rows[u]['state']=='offered' for u in set(itertools.chain.from_iterable(groups)))
            best=n if best is None else min(best,n)
    return best


class RoleWorkbenchTests(unittest.TestCase):
    def test_shared_source_cannot_be_reserved_after_planned_exposure(self):
        c=example(); p=compile_roles(c,['analysis','holdout'])
        self.assertEqual(p['minimum_new_units'],0)
        self.assertEqual(p['allocation'],{'analysis':['a'],'holdout':['b']})
        self.assertFalse(check_allocation(c,['analysis','holdout'],{'analysis':['a'],'holdout':['alias']})['valid'])

    def test_unknown_history_holds_protected_role(self):
        c=example();c['history_complete']=False
        p=compile_roles(c,['analysis','holdout'])
        self.assertEqual(p['status'],'HOLD_HISTORY_INCOMPLETE')
        self.assertEqual(compile_roles(c,['analysis'])['minimum_new_units'],0)

    def test_joint_count_and_future_offers_are_conditional(self):
        c=example(); c['history']=[{'evidence_id':'b','roots':['B'],'tag':'opened','at':4}]
        p=compile_roles(c,['analysis','holdout'])
        self.assertEqual(p['allocation']['holdout'],['c'])
        self.assertEqual(p['minimum_new_units'],1)
        self.assertEqual(p['status'],'CONDITIONAL_ACQUISITION_PLAN')
        c['roles']['holdout']['phase']='now'
        self.assertEqual(compile_roles(c,['analysis','holdout'])['status'],'NO_JOINT_ALLOCATION')

    def test_distinct_ids_are_not_distinct_roots(self):
        c=example();c['roles']={'check':role(['a','alias'],count=2)}
        p=compile_roles(c,['check']);self.assertEqual(p['status'],'NO_JOINT_ALLOCATION')
        c['roles']['check']['distinct_roots']=False
        self.assertEqual(compile_roles(c,['check'])['minimum_new_units'],0)

    def test_missing_joint_feasibility_despite_individual_feasibility(self):
        c=example();c['roles']['holdout']=role(['alias'],kind='reserve',blocked=['development'])
        p=compile_roles(c,['analysis','holdout'])
        self.assertEqual(p['status'],'NO_JOINT_ALLOCATION')
        self.assertEqual(p['individual_feasible'],{'analysis':True,'holdout':True})

    def test_protected_lock_cannot_be_silently_dropped(self):
        c=example();c['locked']={'holdout':['b']}
        self.assertEqual(compile_roles(c,['analysis'])['status'],'HOLD_PROTECTED_ROLE')
        c['history']=[{'evidence_id':'b','roots':['B'],'tag':'opened','at':4}]
        self.assertEqual(compile_roles(c,['analysis','holdout'])['status'],'NO_JOINT_ALLOCATION')

    def test_pinned_revision_and_time(self):
        c=example();c['evidence']['a']['revision']='r2'
        self.assertEqual(compile_roles(c,['analysis'])['status'],'NO_JOINT_ALLOCATION')
        c['roles']['analysis']['eligible']['a']='r2';c['evidence']['a']['available_at']=6
        self.assertEqual(compile_roles(c,['analysis'])['status'],'NO_JOINT_ALLOCATION')

    def test_exposure_survives_revision_and_alias(self):
        c=example();c['history']=[{'evidence_id':'b-old','roots':['B'],'tag':'opened','at':4}]
        c['evidence']['b']['revision']='r2';c['roles']['holdout']['eligible']['b']='r2'
        self.assertEqual(compile_roles(c,['analysis','holdout'])['allocation']['holdout'],['c'])

    def test_current_preview_holds_when_new_relevant_exposure(self):
        c=example();p=make_preview(c,['analysis','holdout']); d=copy.deepcopy(c)
        d['history'].append({'evidence_id':'b','roots':['B'],'tag':'opened','at':5})
        self.assertEqual(receive_preview(p,p,d,['analysis','holdout'])['status'],'HOLD_ALLOCATION_CHANGED')
        self.assertEqual(receive_preview(p,p,c,['analysis'])['status'],'HOLD_CURRENT_INTENT')
        self.assertEqual(receive_preview(p,p,c,None)['status'],'HOLD_CURRENT_INTENT')

    def test_unrelated_change_does_not_block_valid_plan(self):
        c=example();p=make_preview(c,['analysis','holdout']);d=copy.deepcopy(c)
        d['evidence']['other']=unit('D');d['as_of']=6
        d['history'].append({'evidence_id':'other','roots':['D'],'tag':'opened','at':6})
        out=receive_preview(p,p,d,['holdout','analysis'])
        self.assertEqual(out['status'],'REVIEWABLE_CURRENT_PLAN')
        self.assertFalse(out['execution_authorized'])
        self.assertEqual(out['external_effects'],'NONE')

    def test_history_removal_cannot_launder_exposure(self):
        c=example(); c['history']=[{'evidence_id':'a','roots':['A'],'tag':'reviewed','at':4}]
        p=make_preview(c,['analysis','holdout']);d=copy.deepcopy(c);d['history']=[]
        self.assertEqual(receive_preview(p,p,d,['analysis','holdout'])['status'],'HOLD_HISTORY_REGRESSION')

    def test_preview_tamper_and_contract_change(self):
        c=example();p=make_preview(c,['analysis','holdout']);s=copy.deepcopy(p);s['allocation']['holdout']=['c']
        self.assertEqual(receive_preview(p,s,c,['analysis','holdout'])['status'],'HOLD_SUBMISSION_MISMATCH')
        d=copy.deepcopy(c);d['roles']['holdout']['blocked_tags'].append('new')
        self.assertEqual(receive_preview(p,p,d,['analysis','holdout'])['status'],'HOLD_CONTRACT_CHANGED')

    def test_shared_future_unit_counted_once_only_when_compatible(self):
        c=example();c['roles']={'a':role(['c'],phase='future'),'b':role(['c'],phase='future')}
        self.assertEqual(compile_roles(c,['a','b'])['minimum_new_units'],1)
        c['exclusive']=[['a','b']]
        self.assertEqual(compile_roles(c,['a','b'])['status'],'NO_JOINT_ALLOCATION')

    def test_strict_unknown_and_bound(self):
        c=example();c['roles']['analysis']['ignored_constraint']=True
        self.assertEqual(compile_roles(c,['analysis'])['status'],'INVALID_INPUT')
        c=example();c['evidence']={str(i):unit(str(i)) for i in range(40)}
        c['roles']={'r':role(list(c['evidence']),count=20)}
        self.assertEqual(compile_roles(c,['r'])['status'],'SEARCH_LIMIT')

    def test_multiparent_record_cannot_hide_exposed_ancestor(self):
        c=example(); c['evidence']['b']['roots']=['B','X']
        c['history']=[{'evidence_id':'parent-x','roots':['X'],'tag':'opened','at':4}]
        self.assertEqual(compile_roles(c,['analysis','holdout'])['allocation']['holdout'],['c'])

    def test_current_eligibility_rechecked_without_requiring_unchanged_menu(self):
        c=example();p=make_preview(c,['analysis','holdout']);d=copy.deepcopy(c)
        d['evidence']['new']=unit('N');d['roles']['holdout']['eligible']['new']='r1'
        self.assertEqual(receive_preview(p,p,d,['analysis','holdout'])['status'],'REVIEWABLE_CURRENT_PLAN')
        del d['roles']['holdout']['eligible']['b']
        self.assertEqual(receive_preview(p,p,d,['analysis','holdout'])['status'],'HOLD_ALLOCATION_CHANGED')

    def test_offer_to_held_transition_requires_current_observed_record(self):
        c=example();c['history']=[{'evidence_id':'b','roots':['B'],'tag':'opened','at':4}]
        p=make_preview(c,['analysis','holdout'])
        self.assertEqual(receive_preview(p,p,c,['analysis','holdout'])['status'],'REVIEWABLE_CONDITIONAL_ACQUISITION')
        d=copy.deepcopy(c);d['as_of']=6;d['evidence']['c']['state']='held'
        out=receive_preview(p,p,d,['analysis','holdout'])
        self.assertEqual(out['status'],'REVIEWABLE_CURRENT_PLAN')
        self.assertEqual(out['new_units_now'],0)
        self.assertFalse(out['execution_authorized'])
        self.assertFalse(out['minimum_rechecked'])

    def test_future_availability_without_held_receipt_is_not_current_evidence(self):
        c=example();c['as_of']=10;c['roles']={'now':role(['c'])}
        self.assertEqual(compile_roles(c,['now'])['status'],'NO_JOINT_ALLOCATION')

    def test_same_id_cannot_launder_prior_use_by_revision_and_root_change(self):
        c=example();c['history']=[{'evidence_id':'b','roots':['B'],'tag':'opened','at':4}]
        c['evidence']['b']=unit('NEW',revision='r2');c['roles']['holdout']['eligible']['b']='r2'
        self.assertEqual(compile_roles(c,['analysis','holdout'])['allocation']['holdout'],['c'])

    def test_read_only_studio_composition_retains_prior_claim_and_effect(self):
        from cognitive_workspace import fact_ref, project
        from aid_outcome_compiler import compile_outcomes
        w={'schema':1,'scope':{'project':'development','workspace':'role-example','goal':'work'},
           'branch':'main','mode':'actual','parent':None,'facts':{'receipt':{'value':'analysis completed',
           'source':'synthetic-fixture','revision':'r1','status':'admitted','kind':'local_observation'}},
           'claims':{},'effects':{'earlier':{'identity':'earlier-request','status':'unknown'}},
           'rules':[],'planning':{}}
        w['claims']['historical']={'contract':'previous analysis receipt','value':'completed',
                                  'level':'reviewed','supports':[[fact_ref(w,'receipt')]]}
        before=copy.deepcopy(w); c=example();p=make_preview(c,['analysis','holdout'])
        d=copy.deepcopy(c);d['history'].append({'evidence_id':'b','roots':['B'],'tag':'opened','at':5})
        self.assertEqual(receive_preview(p,p,d,['analysis','holdout'])['status'],'HOLD_ALLOCATION_CHANGED')
        replanned=compile_roles(d,['analysis','holdout']); self.assertEqual(replanned['minimum_new_units'],1)
        # The domain-reviewed prospective operation costs one offered unit. It is
        # NOT a retained operation or proof of validation. The existing compiler
        # can keep an independent result route when the acquisition budget is zero.
        menu={'costs':{'reuse_analysis':0,'acquire_c':1},
              'routes':{'analysis_result':[['reuse_analysis']], 'new_validation_plan':[['acquire_c']]},
              'panels':[['reuse_analysis','acquire_c']]}
        current=compile_outcomes(menu,['analysis_result','new_validation_plan'],0)
        self.assertFalse(current['full_within_budget'])
        self.assertEqual(current['maximal_within_budget'][0]['goals'],['analysis_result'])
        self.assertEqual(project(w)['historical']['status'],'SUPPORTED')
        self.assertEqual(w,before)
        self.assertEqual(w['effects']['earlier']['status'],'unknown')

    def test_seeded_direct_comparison(self):
        rng=random.Random(20261211)
        for i in range(300):
            n=rng.randint(2,6); names=[str(j) for j in range(n)]
            c=example(); c['evidence']={x:unit(str(rng.randrange(3)),rng.choice(['held','held','offered']),at=rng.choice([0,4])) for x in names}
            c['roles']={f'r{j}':role([x for x in names if rng.random()<.8],count=rng.randint(1,2),blocked=['opened'] if rng.random()<.5 else [],emits=['opened'] if rng.random()<.5 else [],phase=rng.choice(['now','future']),distinct=rng.random()<.8) for j in range(rng.randint(1,3))}
            c['history']=[]
            if rng.random()<.6:
                u=rng.choice(names);c['history']=[{'evidence_id':u,'roots':c['evidence'][u]['roots'],'tag':'opened','at':2}]
            c['exclusive']=[list(p) for p in itertools.combinations(c['roles'],2) if rng.random()<.4]
            active=list(c['roles']); r=compile_roles(c,active)
            self.assertEqual(r.get('minimum_new_units'),direct(c,active),msg=f'case {i}')
            if r.get('allocation') is not None:
                self.assertTrue(check_allocation(c,active,r['allocation'])['valid'],msg=f'case {i}')
                pinned=copy.deepcopy(c); pinned['locked']=copy.deepcopy(r['allocation'])
                self.assertEqual(direct(pinned,active),r['minimum_new_units'],msg=f'independent witness {i}')

if __name__=='__main__': unittest.main(verbosity=2)
