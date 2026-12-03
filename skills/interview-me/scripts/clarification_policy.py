#!/usr/bin/env python3
"""Optional bounded minimax clarification plan over an explicitly pinned menu."""
import argparse
from functools import lru_cache
import itertools
import json
from pathlib import Path
from intent_frontier import validate,evaluate,load,require


def plan(model,observations,pin,budget,goal='COMPLETE'):
    require(type(budget) is int and 0<=budget<=10,'question budget must be 0..10')
    require(goal in ('COMPLETE','PROGRESS'),'invalid terminal goal')
    readings,actions,probes=validate(model,observations,pin)
    result=evaluate(model,observations,pin)
    out={'scope':model['scope'],'model_sha256':pin,'goal':goal,'authorization_granted':False,'execution_performed':False,'limitations':'Static declared answer supports, one use per question, no probabilities, no actual interview or permission. Shared answer history correlations must be represented in readings.'}
    if result['decision']=='REVIEW_MODEL':return dict(out,status='REVIEW_MODEL',reason=result['reason'])
    if model['coverage']!='DECLARED_MENU':return dict(out,status='CONDITIONAL_MENU')
    initial=tuple(result['compatible_readings']);used={x['probe'] for x in observations['answers']}
    ready=tuple(sorted(k for k,a in actions.items() if a['admission']=='LOCAL_ALLOWED' and a['availability']=='READY'))
    accepted={'COMPLETE'} if goal=='COMPLETE' else {'COMPLETE','ADVANCES'}
    def common(active):return [a for a in ready if all(readings[w]['outcomes'][a] in accepted for w in active)]
    if common(initial):return dict(out,status='COMMON_ACTION',minimum_worst_case_questions=0,minimum_fixed_questions=0,root='s0',policy={'s0':{'readings':list(initial),'actions':common(initial)}})
    sources=[k for k,p in sorted(probes.items()) if p['kind']=='RECOVER_SOURCE' and p['availability']=='READY' and k not in used and any(0<len(set(initial)&set(v))<len(initial) for v in p['answers'].values())]
    if sources:return dict(out,status='RECOVER_SOURCE_FIRST',source_candidates=sources)
    questions=tuple(sorted(k for k,p in probes.items() if p['kind']=='CLARIFY_USER' and p['availability']=='READY' and k not in used))
    if len(questions)>10:return dict(out,status='SEARCH_LIMIT',reason='at most 10 available questions')
    def cases(active,q):return [(label,tuple(sorted(set(active)&set(support)))) for label,support in sorted(probes[q]['answers'].items()) if set(active)&set(support)]
    seen=0
    class Limit(Exception):pass
    @lru_cache(None)
    def solve(active,remaining,depth):
        nonlocal seen;seen+=1
        if seen>100000:raise Limit()
        if common(active):return (0,None)
        if not remaining or not depth:return (None,None)
        best=None;choice=None
        for q in remaining:
            rem=tuple(x for x in remaining if x!=q);costs=[solve(a,rem,depth-1)[0] for _,a in cases(active,q)]
            if None in costs:continue
            value=1+max(costs)
            if best is None or value<best:best=value;choice=q
        return best,choice
    try:
        cost,_=solve(initial,questions,budget)
        if cost is None:
            obstructions={}
            if budget:
                for q in questions:
                    rem=tuple(x for x in questions if x!=q)
                    obstructions[q]=next({'answer':label,'remaining_readings':list(a)} for label,a in cases(initial,q) if solve(a,rem,budget-1)[0] is None)
            return dict(out,status='NO_GUARANTEED_PLAN_WITHIN_BUDGET',budget=budget,compatible_readings=list(initial),root_obstructions=obstructions,states_checked=seen)
        # Fixed subsets must work for every possible joint answer history; compute the
        # set of attainable compatible classes without assuming answers are unique.
        fixed=None;fixed_visits=0;fixed_status='NO_FIXED_SUBSET_WITHIN_BUDGET'
        try:
            for k in range(min(budget,len(questions))+1):
                for subset in itertools.combinations(questions,k):
                    classes={initial}
                    for q in subset:
                        classes={b for a in classes for _,b in cases(a,q)};fixed_visits+=len(classes)
                        if fixed_visits>100000:raise Limit()
                    if all(common(a) for a in classes):fixed=k;fixed_status='OPTIMAL';break
                if fixed is not None:break
        except Limit:
            fixed_status='SEARCH_LIMIT'
        policy={};memo={}
        def emit(active,remaining,depth):
            state=(active,remaining,depth)
            if state in memo:return memo[state]
            if len(memo)>=100000:raise Limit()
            sid='s'+str(len(memo));memo[state]=sid;c,q=solve(*state)
            row={'readings':list(active),'remaining_budget':depth,'worst_case_questions':c};policy[sid]=row
            if q is None:row['actions']=common(active)
            else:
                row['question']=q;rem=tuple(x for x in remaining if x!=q)
                row['branches']={label:emit(a,rem,depth-1) for label,a in cases(active,q)}
            return sid
        root=emit(initial,questions,budget)
        return dict(out,status='OPTIMAL_IN_DECLARED_MENU',minimum_worst_case_questions=cost,minimum_fixed_questions=fixed,fixed_comparison_status=fixed_status,root=root,policy=policy,states_checked=seen)
    except Limit:return dict(out,status='SEARCH_LIMIT',reason='state bound reached; no optimality claimed')


def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('model',type=Path);ap.add_argument('observations',type=Path);ap.add_argument('--model-sha256',required=True);ap.add_argument('--budget',type=int,required=True);ap.add_argument('--goal',choices=['COMPLETE','PROGRESS'],default='COMPLETE');a=ap.parse_args()
    try:print(json.dumps(plan(load(a.model),load(a.observations),a.model_sha256,a.budget,a.goal),indent=2,sort_keys=True))
    except (ValueError,KeyError,TypeError,OSError,RecursionError) as e:print(json.dumps({'status':'INVALID_INPUT','reason':str(e)}));return 2
    return 0
if __name__=='__main__':raise SystemExit(main())
