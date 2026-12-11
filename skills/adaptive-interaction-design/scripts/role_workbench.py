"""Optional bounded role-aware evidence planning and preview recheck.

Inputs are a domain-reviewed finite menu, not inferred evidence, permissions,
statistical independence or a promise of acquisition. All operations are pure.
The caller must supply an independently established current role selection and
retain the expected preview independently of its submission.
"""
import argparse
import copy
import itertools
import json
import math
from pathlib import Path

MAX_SEARCH = 200_000
MAX_ROLES = 12
MAX_UNITS = 128


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def _text(x):
    return isinstance(x, str) and bool(x.strip())


def _strings(x, nonempty=False):
    return (isinstance(x, list) and (not nonempty or bool(x))
            and all(_text(v) for v in x) and len(set(x)) == len(x))


def _nonnegative(x):
    return type(x) is int and x >= 0


def _keys(x, required):
    return isinstance(x, dict) and set(x) == set(required)


def _mapping(x):
    return isinstance(x, dict) and all(_text(k) for k in x)


def _result(status, **values):
    return {'status': status, 'execution_authorized': False,
            'external_effects': 'NONE', **values}


def _validate(c, active):
    _require(_keys(c, ('schema','contract_id','as_of','history_complete',
                       'evidence','history','roles','exclusive','locked')), 'case fields')
    _require(type(c['schema']) is int and c['schema'] == 1
             and _text(c['contract_id']) and _nonnegative(c['as_of'])
             and type(c['history_complete']) is bool, 'case identity/clock/history')
    _require(_mapping(c['evidence']) and _mapping(c['roles']) and _mapping(c['locked']), 'record maps')
    _require(isinstance(active, (list, tuple)) and _strings(list(active), True)
             and set(active) <= set(c['roles']), 'active roles')
    for key, e in c['evidence'].items():
        _require(_keys(e, ('revision','roots','state','available_at'))
                 and _text(e['revision']) and _strings(e['roots'], True)
                 and e['state'] in ('held','offered','unavailable')
                 and (e['available_at'] is None or _nonnegative(e['available_at'])),
                 'evidence record: '+key)
    for key, r in c['roles'].items():
        _require(_keys(r, ('quota','eligible','blocked_tags','emits_tags','phase','kind','distinct_roots'))
                 and _nonnegative(r['quota']) and r['quota'] > 0
                 and _mapping(r['eligible']) and all(_text(v) for v in r['eligible'].values())
                 and _strings(r['blocked_tags']) and _strings(r['emits_tags'])
                 and r['phase'] in ('now','future') and r['kind'] in ('use','reserve')
                 and type(r['distinct_roots']) is bool
                 and not (r['kind']=='reserve' and r['emits_tags']), 'role record: '+key)
    _require(isinstance(c['history'], list), 'history list')
    for h in c['history']:
        _require(_keys(h, ('evidence_id','roots','tag','at')) and _text(h['evidence_id'])
                 and _strings(h['roots'], True) and _text(h['tag'])
                 and _nonnegative(h['at']) and h['at'] <= c['as_of'], 'history event')
    _require(isinstance(c['exclusive'], list), 'exclusive list')
    pairs = []
    for p in c['exclusive']:
        _require(_strings(p, True) and len(p)==2 and set(p)<=set(c['roles']), 'exclusive pair')
        pairs.append(tuple(sorted(p)))
    _require(len(pairs)==len(set(pairs)), 'duplicate exclusive pair')
    for r, ids in c['locked'].items():
        _require(r in c['roles'] and _strings(ids, True) and len(ids)<=c['roles'][r]['quota'], 'protected allocation')
    return sorted(active)


def _overlap(c, a, b):
    return a == b or bool(set(c['evidence'][a]['roots']) & set(c['evidence'][b]['roots']))


def _history_overlap(e, key, h):
    return h['evidence_id'] == key or bool(set(e['roots']) & set(h['roots']))


def _exclusion(c, r, key):
    spec=c['roles'][r]; e=c['evidence'].get(key)
    if e is None: return 'MISSING_RECORD'
    if spec['eligible'].get(key) != e['revision']: return 'ROLE_PIN_NOT_ADMITTED'
    if e['state']=='unavailable' or e['available_at'] is None: return 'AVAILABILITY_UNESTABLISHED'
    if e['state']=='held' and e['available_at']>c['as_of']: return 'NOT_AVAILABLE_AT_CUTOFF'
    if e['state']=='offered' and spec['phase']!='future': return 'PROSPECTIVE_NOT_HELD'
    if spec['blocked_tags'] and not c['history_complete']: return 'HISTORY_INCOMPLETE'
    if any(h['tag'] in spec['blocked_tags'] and _history_overlap(e,key,h) for h in c['history']):
        return 'PRIOR_EXPOSURE'
    return None


def _pair_constraint(c, a, b):
    x,y=c['roles'][a],c['roles'][b]
    return ([a,b] in c['exclusive'] or [b,a] in c['exclusive']
            or bool(set(x['emits_tags'])&set(y['blocked_tags']))
            or bool(set(y['emits_tags'])&set(x['blocked_tags'])))


def _within(c, r, ids):
    return not (c['roles'][r]['distinct_roots'] and any(_overlap(c,a,b) for a,b in itertools.combinations(ids,2)))


def _between(c, r, ids, allocation):
    return not any(_pair_constraint(c,r,s) and any(_overlap(c,a,b) for a in ids for b in other)
                   for s,other in allocation.items() if s!=r)


def _precondition(c, active):
    if set(c['locked'])-set(active):
        return _result('HOLD_PROTECTED_ROLE', omitted_protected_roles=sorted(set(c['locked'])-set(active)))
    if not c['history_complete'] and any(c['roles'][r]['blocked_tags'] for r in active):
        return _result('HOLD_HISTORY_INCOMPLETE', affected_roles=[r for r in active if c['roles'][r]['blocked_tags']])
    return None


def check_allocation(case, active, allocation):
    """Check one witness, without a minimum or feasibility search."""
    try:
        active=_validate(case,active)
        held=_precondition(case,active)
        if held: return {**held,'valid':False}
        _require(_mapping(allocation) and set(allocation)==set(active),'allocation roles')
        reasons=[]
        for r in active:
            ids=allocation[r]
            _require(_strings(ids,True),'allocation IDs')
            if len(ids)!=case['roles'][r]['quota']: reasons.append({'role':r,'reason':'QUOTA'})
            if not set(case['locked'].get(r,[]))<=set(ids): reasons.append({'role':r,'reason':'PROTECTED_ALLOCATION_CHANGED'})
            for key in ids:
                why=_exclusion(case,r,key)
                if why: reasons.append({'role':r,'evidence':key,'reason':why})
            if all(k in case['evidence'] for k in ids) and not _within(case,r,ids):
                reasons.append({'role':r,'reason':'WITHIN_ROLE_ROOT_OVERLAP'})
        if not reasons:
            for a,b in itertools.combinations(active,2):
                if not _between(case,a,allocation[a],{b:allocation[b]}):
                    reasons.append({'roles':[a,b],'reason':'JOINT_ROLE_CONFLICT'})
        if reasons:return _result('ALLOCATION_INELIGIBLE', valid=False,reasons=reasons)
        units=set(itertools.chain.from_iterable(allocation.values()))
        offered=sorted(k for k in units if case['evidence'][k]['state']=='offered')
        # Future roles remain prospective even if all records are already held.
        return _result('VALID_DECLARED_ALLOCATION',valid=True,offered_units=offered,
                       future_roles=[r for r in active if case['roles'][r]['phase']=='future'],
                       reserved_roles=[r for r in active if case['roles'][r]['kind']=='reserve'],
                       minimum_claim=False)
    except (ValueError,TypeError,KeyError,AttributeError) as e:
        return _result('INVALID_INPUT',valid=False,detail=str(e))


def compile_roles(case, active):
    """Exact bounded joint witness; minimize distinct offered units, not cost.

    An infeasibility statement concerns the declared finite menu only. The
    search cap is explicitly distinct from infeasibility. No mutation or actual
    reservation is performed. No inference of independence from root separation.
    """
    try:
        active=_validate(case,active)
        hold=_precondition(case,active)
        if hold: return hold
        if len(active)>MAX_ROLES or len(case['evidence'])>MAX_UNITS:
            return _result('SEARCH_LIMIT',detail='role/unit limit')
        candidates={}; excluded={}; menus={}; bound=1
        for r in active:
            spec=case['roles'][r]; candidates[r]=[]; excluded[r]={}
            for k in sorted(spec['eligible']):
                why=_exclusion(case,r,k)
                if why:excluded[r][k]=why
                else:candidates[r].append(k)
            locks=set(case['locked'].get(r,[])); remaining=[k for k in candidates[r] if k not in locks]
            need=spec['quota']-len(locks)
            if not locks<=set(candidates[r]) or need>len(remaining):
                menus[r]=[];continue
            count=math.comb(len(remaining),need)
            if count>MAX_SEARCH:return _result('SEARCH_LIMIT',detail='per-role allocation limit',role=r)
            menus[r]=[tuple(sorted(locks|set(x))) for x in itertools.combinations(remaining,need)
                      if _within(case,r,tuple(locks|set(x)))]
            # Count partial paths too, even if a later role has no menu.
            bound*=max(1,len(menus[r]))
            if bound*len(active)>MAX_SEARCH:return _result('SEARCH_LIMIT',detail='joint allocation limit')
        individual={r:bool(menus[r]) for r in active}
        common={'individual_feasible':individual,'eligible':candidates,'excluded':excluded,
                'role_conflicts':[list(p) for p in itertools.combinations(active,2) if _pair_constraint(case,*p)],
                'scope':'DECLARED_MENU_ONLY'}
        if not all(individual.values()):return _result('NO_JOINT_ALLOCATION',minimum_new_units=None,allocation=None,**common)
        order=sorted(active,key=lambda r:(len(menus[r]),r));best=None;best_key=None;chosen=None;ties=0;tested=0
        def visit(i,partial,offered):
            nonlocal best,best_key,chosen,ties,tested
            if best is not None and len(offered)>best:return
            if i==len(order):
                tested+=1; cost=len(offered); key=tuple(tuple(partial[r]) for r in active)
                if best is None or cost<best:
                    best=cost;best_key=key;chosen={r:list(partial[r]) for r in active};ties=1
                elif cost==best:
                    ties+=1
                    if key<best_key:best_key=key;chosen={r:list(partial[r]) for r in active}
                return
            r=order[i]
            for ids in menus[r]:
                if _between(case,r,ids,partial):
                    visit(i+1,{**partial,r:ids},offered|{k for k in ids if case['evidence'][k]['state']=='offered'})
        visit(0,{},set())
        if chosen is None:return _result('NO_JOINT_ALLOCATION',minimum_new_units=None,allocation=None,**common)
        checked=check_allocation(case,active,chosen)
        _require(checked['valid'],'internal witness check')
        return _result('CONDITIONAL_ACQUISITION_PLAN' if best else 'FEASIBLE_HELD_ALLOCATION',
                       minimum_new_units=best,allocation=chosen,optimal_allocation_count=ties,
                       examined_complete_allocations=tested,offered_units=checked['offered_units'],
                       future_roles=checked['future_roles'],reserved_roles=checked['reserved_roles'],**common)
    except (ValueError,TypeError,KeyError,AttributeError) as e:
        return _result('INVALID_INPUT',detail=str(e))


def _scope(c, active):
    # Eligibility of the chosen records is rechecked below; unrelated menu
    # additions do not invalidate a still-feasible witness. No optimality reuse.
    return {'contract_id':c['contract_id'], 'roles':{
        r:{k:(sorted(v) if k in ('blocked_tags','emits_tags') else v)
           for k,v in c['roles'][r].items() if k!='eligible'} for r in active},
        'exclusive':sorted(sorted(p) for p in c['exclusive'] if set(p)<=set(active)),
        'locked':{r:sorted(ids) for r,ids in sorted(c['locked'].items())}}


def _events(c, units):
    return [dict(h,roots=sorted(h['roots'])) for h in c['history']
            if any(_history_overlap(c['evidence'][k],k,h) for k in units)]


def _canon(o):
    return json.dumps(o,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False)


def make_preview(case, active):
    """Return a plan preview for separate trusted retention, not execution."""
    plan=compile_roles(case,active)
    if not plan.get('allocation'):return _result('NO_PREVIEW',planning_status=plan['status'])
    active=sorted(active); allocation=plan['allocation']; units=sorted(set(itertools.chain.from_iterable(allocation.values())))
    return _result('ROLE_PREVIEW',schema=1,active_roles=active,as_of=case['as_of'],
                   scope=_scope(case,active),allocation=copy.deepcopy(allocation),
                   unit_bindings={k:dict(copy.deepcopy(case['evidence'][k]),roots=sorted(case['evidence'][k]['roots'])) for k in units},
                   prior_relevant_history=sorted(_events(case,units),key=_canon),
                   new_units_at_preview=plan['minimum_new_units'])


def receive_preview(expected, submitted, current, active_roles):
    """Review the same chosen witness against current roles/history/identity.

    Requires independently retained expected preview and current intent. Even
    REVIEWABLE does not authorize reading, acquiring, or reserving evidence.
    """
    try:
        if not isinstance(active_roles,(tuple,list)) or not _strings(list(active_roles),True):
            return _result('HOLD_CURRENT_INTENT')
        if not isinstance(expected,dict) or expected.get('status')!='ROLE_PREVIEW' or expected.get('schema')!=1:
            return _result('HOLD_EXPECTED_PREVIEW_UNAVAILABLE')
        if sorted(active_roles)!=expected.get('active_roles'):return _result('HOLD_CURRENT_INTENT')
        if _canon(expected)!=_canon(submitted):return _result('HOLD_SUBMISSION_MISMATCH')
        active=_validate(current,active_roles)
        if current['as_of']<expected['as_of']:return _result('HOLD_HISTORY_REGRESSION')
        if _scope(current,active)!=expected['scope']:return _result('HOLD_CONTRACT_CHANGED')
        units=expected['unit_bindings']
        if set(units)!=set(itertools.chain.from_iterable(expected['allocation'].values())):
            return _result('HOLD_EXPECTED_PREVIEW_UNAVAILABLE')
        for k,old in units.items():
            new=current['evidence'].get(k)
            if new is None or old['revision']!=new['revision'] or old['roots']!=sorted(new['roots']):
                return _result('HOLD_EVIDENCE_IDENTITY_CHANGED',evidence=k)
            if old['state']=='held' and (new['state']!='held' or old['available_at']!=new['available_at']):
                return _result('HOLD_EVIDENCE_IDENTITY_CHANGED',evidence=k)
            if old['state']=='offered' and new['state']=='offered' and old['available_at']!=new['available_at']:
                return _result('HOLD_EVIDENCE_IDENTITY_CHANGED',evidence=k)
        earlier={_canon(h) for h in expected['prior_relevant_history']}
        observed={_canon(h) for h in _events(current,units)}
        if not earlier<=observed:return _result('HOLD_HISTORY_REGRESSION')
        checked=check_allocation(current,active,expected['allocation'])
        if not checked['valid']:return _result('HOLD_ALLOCATION_CHANGED',witness_check=checked)
        return _result('REVIEWABLE_CONDITIONAL_ACQUISITION' if checked['offered_units'] else 'REVIEWABLE_CURRENT_PLAN',
                       allocation=copy.deepcopy(expected['allocation']),witness_check=checked,
                       new_units_now=len(checked['offered_units']),minimum_rechecked=False)
    except (ValueError,TypeError,KeyError,AttributeError) as e:
        return _result('INVALID_INPUT',detail=str(e))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('case',type=Path);p.add_argument('--roles',nargs='+',required=True)
    p.add_argument('--preview',action='store_true')
    args=p.parse_args();case=json.loads(args.case.read_text())
    print(json.dumps((make_preview if args.preview else compile_roles)(case,args.roles),indent=2,ensure_ascii=False))
