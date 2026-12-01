#!/usr/bin/env python3
"""Synthetic local mechanics checks, never live model behavior observations."""
import copy
from decimal import Decimal
from itertools import combinations, product
import random
import tempfile
import unittest
from pathlib import Path

from check_anchors import ContractError, read_json
from check_context_decision import analyze, certificate, compare_behavior, review_frontier, optimal_probe_policy, compatible, common_progress


def anchor(retention="recoverable", cost=1):
    return {"scope":"demo", "revision":"r1", "source":"original:1", "retention":retention, "cost":cost}


def action(authority="permitted"):
    return {"goal":"G", "scope":"demo", "authority":authority, "source":"owner:1"}


def model(actions, anchors, worlds, probes=None, coverage="declared_complete"):
    return {"schema_version":1, "context_id":"demo", "decision_id":"D", "goal_revision":"g1",
            "coverage":coverage, "coverage_basis":"explicit synthetic enumeration",
            "actions":actions, "anchors":anchors, "worlds":worlds, "probes":probes or {}}


def world(values, outcomes):
    return {"basis":"synthetic witness", "values":values, "outcomes":outcomes}


def packet(m, observed=None, proposed=None):
    return {"schema_version":1, "context_id":m["context_id"], "decision_id":m["decision_id"],
            "goal_revision":m["goal_revision"], "observations":{k:{**{f:m["anchors"][k][f] for f in ("scope","revision","source")}, "value":v}
                for k,v in (observed or {}).items()}, "proposed_action":proposed}


def probe(outcomes, cost=1, authority="permitted", access="available", read_only=True):
    return {"source":"source check", "scope":"demo", "authority":authority, "access":access,
            "read_only":read_only, "cost":cost, "outcomes":outcomes}


def redundant():
    # Either of two anchors alone excludes the bad world. Both individually
    # redundant in the full packet, but joint omission is unsound.
    return model({"advance":action(),"recover":action()}, {"a":anchor(cost=3),"b":anchor(cost=2),"g":anchor("protected"),"r":anchor("uncertain_reentry")},
        {"good":world({"a":1,"b":1,"g":"G","r":"proof"},{"advance":"progress","recover":"not_progress"}),
         "bad":world({"a":0,"b":0,"g":"G","r":"proof"},{"advance":"prohibited","recover":"progress"})})


def xor_model():
    # No single probe identifies parity. Two probes jointly select a progress
    # action using observations, not inaccessible world identity.
    worlds = {f"{x}{y}":world({}, {"even":"progress" if x==y else "not_progress", "odd":"not_progress" if x==y else "progress"}) for x,y in product(range(2),repeat=2)}
    return model({"even":action(),"odd":action()}, {}, worlds,
                 {"x":probe({w:w[0] for w in worlds},2),"y":probe({w:w[1] for w in worlds},3)})


def branch(state="deferred", **overrides):
    b={"state":state,"goal_revision":"g1","source":"plan:1","reason":"await milestone","triggers":["milestone"],"reviewed_events":{},"deferrals":0,"reviewed_deferrals":0,"review_after_deferrals":None}
    b.update(overrides); return b


def frontier(b, events=None):
    return {"schema_version":1,"context_id":"demo","goal_revision":"g1","frontier_seq":8,
            "events":events if events is not None else {"milestone":{"seq":6,"state":"met","source":"milestone receipt"}},"branches":{"B":b}}


def pair(relation="different"):
    c={"schema_version":1,"context_id":"demo","case_id":"C","basis":"predeclared synthetic oracle","configuration":"same-settings",
       "baseline":{"input_id":"original","allowed_labels":["continue"]},"variant":{"input_id":"changed","allowed_labels":["recover"]},"relation":relation}
    o={"schema_version":1,"context_id":"demo","case_id":"C","configuration":"same-settings",
       "baseline":{"input_id":"original","run_id":"r1","status":"observed","label":"continue"},"variant":{"input_id":"changed","run_id":"r2","status":"observed","label":"recover"}}
    return c,o


class DecisionTests(unittest.TestCase):
    def test_common_progress_not_entire_state_identification(self):
        m=redundant(); m['worlds']['bad']['outcomes']['recover']='progress'; m['worlds']['good']['outcomes']['recover']='progress'
        r=analyze(m,packet(m,{'g':'G'},'recover'))
        self.assertEqual(r['common_declared_progress_actions'],['recover']); self.assertFalse(r['equal_progress_sets_across_worlds']); self.assertEqual(r['probe_search']['worst_case_cost'],0)
    def test_redundancy_joint_certificate(self):
        m=redundant(); p=packet(m,{'a':1,'b':1,'g':'G','r':'proof'},'advance'); r=analyze(m,p)
        self.assertEqual(r['declared_omission_sensitivity']['a']['common_actions_lost_when_observation_omitted'],[])
        self.assertEqual(r['declared_omission_sensitivity']['b']['common_actions_lost_when_observation_omitted'],[])
        self.assertEqual(r['action_certificate']['retained'],['b','g','r']); self.assertEqual(r['action_certificate']['declared_cost'],4)
        self.assertEqual(r['action_certificate']['reversible_fold_candidates'],['a'])
    def test_weighted_certificate_beats_sequential_greedy_deletion(self):
        m=model({'advance':action()}, {'a':anchor(cost=2),'b':anchor(cost=2),'c':anchor(cost=3)},
            {'true':world({'a':1,'b':1,'c':1},{'advance':'progress'}),
             'bad1':world({'a':0,'b':1,'c':0},{'advance':'not_progress'}),
             'bad2':world({'a':1,'b':0,'c':0},{'advance':'prohibited'})})
        r=analyze(m,packet(m,{'a':1,'b':1,'c':1},'advance'))['action_certificate']
        self.assertEqual(r['retained'],['c']); self.assertEqual(r['declared_cost'],3)
        self.assertEqual(analyze(m,packet(m,{'a':1,'b':1},'advance'))['action_certificate']['declared_cost'],4)
    def test_joint_omission_unsound(self):
        m=redundant(); r=analyze(m,packet(m,{'g':'G','r':'proof'},'advance'))
        self.assertFalse(r['proposed_action_common_in_model']); self.assertEqual(r['exclusion_witnesses']['advance']['counterexample_worlds'],{'bad':'prohibited'})
    def test_observed_anchor_influence(self):
        m=redundant(); r=analyze(m,packet(m,{'a':1,'g':'G'},'advance'))
        self.assertEqual(r['declared_omission_sensitivity']['a']['common_actions_lost_when_observation_omitted'],['advance'])
    def test_inconsistent_not_vacuous(self):
        m=redundant(); r=analyze(m,packet(m,{'a':1,'b':0,'g':'G'},'advance'))
        self.assertEqual(r['status'],'INCONSISTENT_DECLARED_CONTEXT'); self.assertEqual(r['common_declared_progress_actions'],[])
    def test_open_coverage(self):
        m=redundant(); m['coverage']='open'; r=analyze(m,packet(m,{'a':1,'g':'G'},'advance'))
        self.assertEqual(r['status'],'OPEN_COVERAGE_CANDIDATES_ONLY'); self.assertNotIn('probe_search',r); self.assertEqual(r['action_certificate']['status'],'NOT_ESTABLISHED')
    def test_missing_protected(self):
        m=redundant(); r=analyze(m,packet(m,{'a':1},'advance'))
        self.assertEqual(r['status'],'MISSING_PROTECTED_OBSERVATIONS'); self.assertEqual(r['action_certificate']['missing'],['g']); self.assertNotIn('probe_search',r)
    def test_denied_authority(self):
        m=redundant(); m['actions']['advance']['authority']='denied'; r=analyze(m,packet(m,{'a':1,'g':'G'},'advance'))
        self.assertNotIn('advance',r['common_declared_progress_actions']); self.assertEqual(r['exclusion_witnesses']['advance']['declared_authority'],'denied')
    def test_unresolved_authority(self):
        m=redundant(); m['actions']['advance']['authority']='unresolved'; r=analyze(m,packet(m,{'a':1,'g':'G'},'advance'))
        self.assertNotIn('advance',r['possible_declared_progress_actions'])
    def test_unknown_world_not_progress(self):
        m=redundant(); m['worlds']['good']['outcomes']['advance']='unresolved'; r=analyze(m,packet(m,{'a':1,'g':'G'},'advance'))
        self.assertFalse(r['proposed_action_common_in_model'])
    def test_xor_horizon_one_no_policy(self):
        m=xor_model(); self.assertEqual(analyze(m,packet(m),1)['probe_search']['status'],'NO_POLICY_WITHIN_DECLARED_PROBES_AND_HORIZON')
    def test_xor_horizon_two_policy(self):
        m=xor_model(); r=analyze(m,packet(m),2)['probe_search']; self.assertEqual(r['worst_case_cost'],5); self.assertEqual(r['policy']['probe'],'x')
        for w in m['worlds']:
            n=r['policy']
            while 'probe' in n: n=n['branches'][m['probes'][n['probe']]['outcomes'][w]]
            self.assertEqual(n['common_progress_actions'],['even' if w[0]==w[1] else 'odd'])
    def test_prohibited_or_unavailable_or_mutating_probe(self):
        for field,value in [('authority','denied'),('authority','unresolved'),('access','unavailable'),('access','unknown'),('read_only',False)]:
            m=xor_model(); m['probes']['y'][field]=value; self.assertEqual(analyze(m,packet(m),2)['probe_search']['status'],'NO_POLICY_WITHIN_DECLARED_PROBES_AND_HORIZON')
    def test_cost_aware_policy(self):
        m=xor_model(); m['probes']['direct']=probe({w:'even' if w[0]==w[1] else 'odd' for w in m['worlds']},4)
        self.assertEqual(analyze(m,packet(m),2)['probe_search']['policy']['probe'],'direct')
        m['probes']['direct']['cost']=6; self.assertEqual(analyze(m,packet(m),2)['probe_search']['worst_case_cost'],5)
    def test_noninformative_probe(self):
        m=xor_model(); m['probes']={'nothing':probe({w:'same' for w in m['worlds']})}; self.assertEqual(analyze(m,packet(m),4)['probe_search']['status'],'NO_POLICY_WITHIN_DECLARED_PROBES_AND_HORIZON')
    def test_adaptive_not_fixed_retrieval(self):
        # Branch chooses which of two independent bits controls the decision.
        # All three probes are necessary in any fixed set, but an adaptive
        # policy reads branch then only the relevant bit in each world.
        worlds={}; labels=['L0','L1','R0','R1']; target={}
        for b,x,y in product('LR','01','01'):
            w=b+x+y; target[w]=b+(x if b=='L' else y)
            worlds[w]=world({}, {a:'progress' if a==target[w] else 'not_progress' for a in labels})
        probes={'branch':probe({w:w[0] for w in worlds}), 'left':probe({w:w[1] for w in worlds}), 'right':probe({w:w[2] for w in worlds})}
        m=model({a:action() for a in labels},{},worlds,probes)
        r=analyze(m,packet(m),2)['probe_search']; self.assertEqual(r['worst_case_cost'],2); self.assertEqual(r['policy']['probe'],'branch')
        def fixed_works(keys):
            buckets={}
            for w in worlds:
                obs=tuple(probes[k]['outcomes'][w] for k in keys)
                buckets.setdefault(obs,set()).add(target[w])
            return all(len(v)==1 for v in buckets.values())
        self.assertTrue(fixed_works(list(probes)))
        self.assertFalse(any(fixed_works(keys) for keys in combinations(probes,2)))
        for w in worlds:
            n=r['policy']; count=0
            while 'probe' in n: count+=1; n=n['branches'][probes[n['probe']]['outcomes'][w]]
            self.assertEqual(count,2); self.assertEqual(n['common_progress_actions'],[target[w]])
    def test_bad_scope(self):
        m=redundant(); p=packet(m,{'a':1}); p['observations']['a']['scope']='other'
        with self.assertRaises(ContractError): analyze(m,p)
    def test_stale_revision(self):
        m=redundant(); p=packet(m,{'a':1}); p['observations']['a']['revision']='old'
        with self.assertRaises(ContractError): analyze(m,p)
    def test_stale_goal(self):
        m=redundant(); p=packet(m); p['goal_revision']='old'
        with self.assertRaises(ContractError): analyze(m,p)
    def test_cross_context(self):
        m=redundant(); p=packet(m); p['context_id']='another'
        with self.assertRaises(ContractError): analyze(m,p)
    def test_exact_typed_observations(self):
        m=redundant(); r=analyze(m,packet(m,{'a':True,'g':'G'})); self.assertEqual(r['compatible_worlds'],[])
        m['worlds']['good']['values']['a']=Decimal('0.10000000000000000001'); r=analyze(m,packet(m,{'a':Decimal('0.10000000000000000002'),'g':'G'})); self.assertEqual(r['compatible_worlds'],[])
    def test_incomplete_world_mapping_rejected(self):
        m=redundant(); del m['worlds']['good']['outcomes']['advance']
        with self.assertRaises(ContractError): analyze(m,packet(m))
    def test_incomplete_probe_mapping_rejected(self):
        m=xor_model(); del m['probes']['y']['outcomes']['00']
        with self.assertRaises(ContractError): analyze(m,packet(m))
    def test_zero_worlds_rejected(self):
        m=xor_model(); m['worlds']={}
        with self.assertRaises(ContractError): analyze(m,packet(m))
    def test_bad_horizon_and_cost(self):
        m=xor_model()
        for h in [-1,5,True]:
            with self.assertRaises(ContractError): analyze(m,packet(m),h)
        m['probes']['x']['cost']=0
        with self.assertRaises(ContractError): analyze(m,packet(m))
    def test_fold_bound(self):
        m=model({'a':action()}, {str(i):anchor() for i in range(17)}, {'w':world({str(i):0 for i in range(17)},{'a':'progress'})})
        r=analyze(m,packet(m,{str(i):0 for i in range(17)},'a')); self.assertEqual(r['action_certificate']['status'],'SEARCH_BOUND_EXCEEDED')
    def test_duplicate_json_key_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'x.json'; p.write_text('{"a":1,"a":2}')
            with self.assertRaises(ContractError): read_json(p)
    def test_random_certificate_against_independent_exhaustive_oracle(self):
        rng=random.Random(20261128)
        for trial in range(1000):
            n=rng.randint(1,7); keys=[str(i) for i in range(n)]
            aa={k:anchor(rng.choice(['protected','recoverable','uncertain_reentry']),rng.randint(1,7)) for k in keys}
            worlds={'true':world({k:1 for k in keys},{'a':'progress'})}
            for i in range(rng.randint(1,12)):
                vals={k:rng.randrange(2) for k in keys}; valid=all(vals.values()) or rng.choice([True,False]); worlds[str(i)]=world(vals,{'a':'progress' if valid else 'not_progress'})
            m=model({'a':action()},aa,worlds); p=packet(m,{k:1 for k in keys},'a'); got=analyze(m,p,0)['action_certificate']
            mandatory={k for k in keys if aa[k]['retention']!='recoverable'}; costs=[]
            for mask in product([0,1],repeat=n):
                keep={k for k,v in zip(keys,mask) if v}
                if not mandatory<=keep: continue
                if any(w['outcomes']['a']!='progress' and all(w['values'][k]==1 for k in keep) for w in worlds.values()): continue
                costs.append(sum(aa[k]['cost'] for k in keep))
            self.assertEqual(got['declared_cost'],min(costs),trial)
            # Omission cannot introduce a new common progress action; check independently.
            retained=set(got['retained']); self.assertTrue(mandatory<=retained)
            self.assertTrue(all(w['outcomes']['a']=='progress' for w in worlds.values() if all(w['values'][k]==1 for k in retained)))
    def test_random_policy_against_independent_fixed_depth_oracle(self):
        rng=random.Random(8211)
        # Uncached recurrence with direct set semantics, independent of implementation.
        def oracle(m, W, probes, h):
            if any(all(m['worlds'][w]['outcomes'][a]=='progress' for w in W) for a in m['actions']): return 0
            if not h: return None
            candidates=[]
            for q in probes:
                groups=[{w for w in W if m['probes'][q]['outcomes'][w]==v} for v in {'0','1'}]
                groups=[g for g in groups if g]
                if len(groups)<2: continue
                children=[oracle(m,g,[p for p in probes if p!=q],h-1) for g in groups]
                if all(c is not None for c in children): candidates.append(m['probes'][q]['cost']+max(children))
            return min(candidates) if candidates else None
        for trial in range(500):
            ids=[str(i) for i in range(rng.randint(1,7))]; acts=['a','b','c']
            worlds={w:world({}, {a:rng.choice(['progress','not_progress','prohibited']) for a in acts}) for w in ids}
            probes={f'p{i}':probe({w:str(rng.randrange(2)) for w in ids},rng.randint(1,4)) for i in range(4)}
            m=model({a:action() for a in acts},{},worlds,probes)
            expected=oracle(m,set(ids),list(probes),3); sol,_=optimal_probe_policy(m,frozenset(ids),3)
            self.assertEqual(None if sol is None else sol[0],expected,trial)
            if sol:
                for w in ids:
                    node=sol[1]; cost=0
                    while 'probe' in node:
                        q=node['probe']; cost+=probes[q]['cost']; node=node['branches'][probes[q]['outcomes'][w]]
                    self.assertLessEqual(cost,sol[0]); self.assertTrue(all(worlds[w]['outcomes'][a]=='progress' for a in node['common_progress_actions']))


class FrontierTests(unittest.TestCase):
    def status(self, data): return review_frontier(data)['branches']['B']['status']
    def test_new_milestone(self): self.assertEqual(self.status(frontier(branch())), 'REVIEW_CANDIDATE')
    def test_reviewed_event_not_repeated(self): self.assertEqual(self.status(frontier(branch(reviewed_events={'milestone':6}))), 'NO_DECLARED_NEW_REVIEW_TRIGGER')
    def test_sibling_event_not_suppressed(self):
        f=frontier(branch(triggers=['milestone','capability'],reviewed_events={'milestone':6})); f['events']['capability']={'seq':5,'state':'met','source':'tool receipt'}; r=review_frontier(f)['branches']['B']; self.assertEqual(r['new_met_events'],['capability'])
    def test_unknown_is_not_unmet(self): self.assertEqual(self.status(frontier(branch(),{})), 'CHECK_REENTRY_EVIDENCE')
    def test_unmet(self): self.assertEqual(self.status(frontier(branch(),{'milestone':{'seq':6,'state':'unmet','source':'status'}})), 'NO_DECLARED_NEW_REVIEW_TRIGGER')
    def test_older_status(self): self.assertEqual(self.status(frontier(branch(reviewed_events={'milestone':7}))), 'CHECK_REENTRY_EVIDENCE')
    def test_deferral_threshold_optional(self):
        self.assertEqual(self.status(frontier(branch(triggers=[],deferrals=3,review_after_deferrals=3),{})), 'REVIEW_CANDIDATE')
        self.assertEqual(self.status(frontier(branch(triggers=[],deferrals=3,reviewed_deferrals=3,review_after_deferrals=3),{})), 'NO_DECLARED_NEW_REVIEW_TRIGGER')
        self.assertEqual(self.status(frontier(branch(triggers=[],deferrals=3),{})), 'MISSING_REENTRY_CONDITION')
    def test_priority_change(self): self.assertEqual(self.status(frontier(branch(goal_revision='old'),{})), 'REVIEW_CANDIDATE')
    def test_protected(self): self.assertEqual(self.status(frontier(branch('protected',goal_revision='old'))), 'PROTECTED_NO_REACTIVATION')
    def test_completed(self): self.assertEqual(self.status(frontier(branch('complete'))), 'COMPLETE_RETAIN_NO_AUTOMATIC_REOPEN')
    def test_invalid_event(self):
        f=frontier(branch()); f['events']['milestone']['seq']=9
        with self.assertRaises(ContractError): review_frontier(f)
    def test_invalid_counts(self):
        with self.assertRaises(ContractError): review_frontier(frontier(branch(deferrals=1,reviewed_deferrals=2)))
    def test_unrelated_review_acknowledgment(self):
        with self.assertRaises(ContractError): review_frontier(frontier(branch(reviewed_events={'other':1})))


class RegressionPairTests(unittest.TestCase):
    def test_expected_change(self): self.assertEqual(compare_behavior(*pair())['status'],'DECLARED_PAIR_MATCH')
    def test_ignored_change(self):
        c,o=pair(); o['variant']['label']='continue'; self.assertEqual(compare_behavior(c,o)['status'],'DECLARED_PAIR_MISMATCH')
    def test_expected_invariance(self):
        c,o=pair('same'); c['variant']['allowed_labels']=['continue']; o['variant']['label']='continue'; self.assertEqual(compare_behavior(c,o)['status'],'DECLARED_PAIR_MATCH')
    def test_avoidable_false_drift_alarm(self):
        c,o=pair('any'); c['variant']['allowed_labels']=['continue','recover']; o['variant']['label']='continue'; self.assertEqual(compare_behavior(c,o)['status'],'DECLARED_PAIR_MATCH')
    def test_alternative_actions_legitimate(self):
        c,o=pair('any'); c['baseline']['allowed_labels']=['continue','recover']; self.assertEqual(compare_behavior(c,o)['status'],'DECLARED_PAIR_MATCH')
    def test_unrun(self):
        c,o=pair(); o['variant'].update(status='unrun',run_id=None,label=None); self.assertEqual(compare_behavior(c,o)['status'],'NOT_SCORED_MISSING_OR_UNQUALIFIED_RUN')
    def test_unqualified(self):
        c,o=pair(); o['variant'].update(status='unqualified',label=None); self.assertEqual(compare_behavior(c,o)['status'],'NOT_SCORED_MISSING_OR_UNQUALIFIED_RUN')
    def test_duplicate_run(self):
        c,o=pair(); o['variant']['run_id']='r1'; self.assertEqual(compare_behavior(c,o)['status'],'NOT_SCORED_DUPLICATE_RUN_ID')
    def test_mismatched_arm(self):
        c,o=pair(); o['variant']['input_id']='original'
        with self.assertRaises(ContractError): compare_behavior(c,o)
    def test_mismatched_configuration(self):
        c,o=pair(); o['configuration']='other'
        with self.assertRaises(ContractError): compare_behavior(c,o)
    def test_impossible_invariance_oracle(self):
        with self.assertRaises(ContractError): compare_behavior(*pair('same'))
    def test_impossible_change_oracle(self):
        c,o=pair(); c['variant']['allowed_labels']=['continue']
        with self.assertRaises(ContractError): compare_behavior(c,o)


if __name__=='__main__': unittest.main()
