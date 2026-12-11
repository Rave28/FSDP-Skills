"""AID V2.16 candidate: purpose-bound support, joint evidence roles and recovery.

Pure planning/preview over reviewed finite offers. No acquisition, restoration,
semantic admission, authority, authentication or external effects. The original
Outcome Compiler owns route-union cost minimization. This adapter constructs its
jointly eligible menus and exposes why a current purpose is or is not supported.
"""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
from cognitive_workspace import digest, need, is_text, pin, UNRESOLVED, RESOLVED
from aid_outcome_compiler import compile_outcomes

PHASES = {'ready': {'verified'}, 'recover': {'verified', 'recoverable'},
          'prospective': {'verified', 'recoverable', 'prospective'}}
STATES = PHASES['prospective'] | {'unavailable', 'unknown'}
LIMIT = 4096


def nat(x):
    return type(x) is int and x >= 0


def shape(x, keys, message):
    need(isinstance(x, dict) and set(x) == set(keys.split()), message)


def names(x):
    need(isinstance(x, list) and all(map(is_text, x)) and len(x) == len(set(x)),
         'distinct text identities required')
    return set(x)


def refs(xs, catalog):
    need(isinstance(xs, list), 'reference list required')
    seen = set()
    for r in xs:
        shape(r, 'id pin', 'exact reference required')
        need(is_text(r['id']) and r['id'] in catalog and pin(r['pin']) and
             r['id'] not in seen, 'invalid reference')
        seen.add(r['id'])
    return seen


def inspect_artifact(expected_pin, current_bytes, offered_backup_bytes):
    """Inspect only supplied bytes. A matching backup is an offer, not restoration."""
    need(pin(expected_pin), 'expected SHA-256 required')
    def sha(b):
        need(b is None or isinstance(b, bytes), 'bytes or None required')
        return None if b is None else hashlib.sha256(b).hexdigest()
    current, backup = sha(current_bytes), sha(offered_backup_bytes)
    state = ('verified' if current == expected_pin else
             'recoverable' if backup == expected_pin else
             'unknown' if current is None and backup is None else 'unavailable')
    return {'state': state, 'expected_sha256': expected_pin,
            'current_sha256': current, 'backup_sha256': backup}


def validate(m):
    shape(m, 'schema scope branch basis unit complete_menu items records goals joint_panels separations effects', 'workfront schema')
    need(type(m['schema']) is int and m['schema'] == 1 and m['complete_menu'] is True,
         'reviewed finite complete offered menu required')
    shape(m['scope'], 'project workspace goal', 'scope')
    need(all(map(is_text, m['scope'].values())) and is_text(m['branch']) and
         is_text(m['unit']) and m['basis'] in ('actual', 'scenario'), 'scope/basis/unit')
    for k in ('items', 'records', 'goals', 'effects'):
        need(isinstance(m[k], dict) and len(m[k]) <= 512 and all(map(is_text,m[k])), k)
    for v in m['items'].values():
        shape(v, 'pin state cost source', 'item shape')
        need(pin(v['pin']) and v['state'] in STATES and nat(v['cost']) and
             is_text(v['source']) and (v['state'] != 'verified' or v['cost'] == 0), 'item')
    for v in m['records'].values():
        shape(v, 'pin groups', 'canonical record shape'); names(v['groups'])
        need(pin(v['pin']), 'canonical record revision')
    for e in m['effects'].values():
        shape(e, 'identity status', 'effect record')
        need(is_text(e['identity']) and e['status'] in UNRESOLVED | RESOLVED, 'effect record')
    allroutes = {}
    need(0 < len(m['goals']) <= 8, 'goal count limit: 1..8')
    for g, v in m['goals'].items():
        shape(v, 'contract routes', 'goal shape')
        need(is_text(v['contract']) and isinstance(v['routes'], list), 'goal contract')
        for r in v['routes']:
            shape(r, 'id contract items records lineage_complete cost effects', 'route shape')
            need(is_text(r['id']) and r['id'] not in allroutes and is_text(r['contract']) and
                 type(r['lineage_complete']) is bool and nat(r['cost']), 'route identity/contract')
            refs(r['items'], m['items']); refs(r['records'], m['records']); names(r['effects'])
            allroutes[r['id']] = (g, r)
    need(len(allroutes) <= 256, 'route limit')
    need(isinstance(m['joint_panels'], list) and 0 < len(m['joint_panels']) <= LIMIT, 'explicit joint panels')
    for p in m['joint_panels']:
        need(names(p) <= set(allroutes), 'unknown route in panel')
    need(isinstance(m['separations'], list), 'separations')
    seen = set()
    for q in m['separations']:
        shape(q, 'goals mode', 'separation shape'); pair = frozenset(names(q['goals']))
        need(len(pair) == 2 and pair <= set(m['goals']) and pair not in seen and
             q['mode'] in ('record', 'group'), 'separation rule'); seen.add(pair)
    digest(m)
    return allroutes


def _selection(m, selected):
    need(bool(names(selected)) and set(selected) <= set(m['goals']), 'nonempty current goal set')
    return sorted(selected)


def _route_issues(m, r):
    out = []
    for ref in r['items']:
        k = ref['id']; v = m['items'][k]
        if v['pin'] != ref['pin']: out.append({'id':k,'reason':'ITEM_REVISION_CHANGED'})
        elif v['state'] not in PHASES['prospective']: out.append({'id':k,'reason':'ITEM_'+v['state'].upper()})
    for ref in r['records']:
        if m['records'][ref['id']]['pin'] != ref['pin']:
            out.append({'id':ref['id'],'reason':'RECORD_REVISION_CHANGED'})
    for e in r['effects']:
        if m['effects'].get(e, {}).get('status') not in RESOLVED:
            out.append({'id':e,'reason':'EFFECT_UNRESOLVED'})
    return out


def _joint_issue(m, rs):
    """Return one sufficient exclusion witness; never confuse it with physical cause."""
    ids = {r['id'] for r in rs.values()}
    if not any(ids <= set(p) for p in m['joint_panels']):
        return {'reason':'NOT_JOINTLY_OFFERED','routes':sorted(ids)}
    for q in m['separations']:
        a,b = sorted(q['goals'])
        if a not in rs or b not in rs: continue
        u,v = rs[a],rs[b]
        if not u['lineage_complete'] or not v['lineage_complete']:
            return {'reason':'ROLE_LINEAGE_UNKNOWN','goals':[a,b]}
        x,y = ({t['id'] for t in r['records']} for r in (u,v))
        if q['mode'] == 'group':
            if any(not m['records'][i]['groups'] for i in x|y):
                return {'reason':'GROUP_LINEAGE_UNKNOWN','goals':[a,b]}
            x,y = ({g for i in z for g in m['records'][i]['groups']} for z in (x,y))
        if x & y:
            return {'reason':q['mode'].upper()+'_ROLE_CONFLICT','goals':[a,b], 'overlap':sorted(x&y)}
    return None


def _operations(r):
    return {'route:'+r['id']} | {'item:'+i['id'] for i in r['items']}


def _describe(m, ops):
    ids = sorted(x[5:] for x in ops if x.startswith('item:'))
    return {'routes':sorted(x[6:] for x in ops if x.startswith('route:')),
            'verified':[i for i in ids if m['items'][i]['state']=='verified'],
            'recover':[i for i in ids if m['items'][i]['state']=='recoverable'],
            'acquire':[i for i in ids if m['items'][i]['state']=='prospective']}


def _phase(m, goals, cap, phase, issues):
    offered = {g:[r for r in m['goals'][g]['routes'] if not issues[r['id']] and
                   all(m['items'][i['id']]['state'] in PHASES[phase] for i in r['items'])]
               for g in goals}
    panels = set(); feasible = set(); rejected = {}; examples = {}
    for choice in itertools.product(*([None]+offered[g] for g in goals)):
        rs = {g:r for g,r in zip(goals,choice) if r is not None}
        why = _joint_issue(m, rs)
        if why:
            if len(rs)==len(goals):
                reason=why['reason'];rejected[reason]=rejected.get(reason,0)+1;examples.setdefault(reason,why)
            continue
        feasible.add(frozenset(rs)); panels.add(frozenset().union(*(_operations(r) for r in rs.values())))
    # Route markers preserve role assignment. A subset of an admitted panel is
    # eligible only for the declared downward-closed model; no inferred Cartesian product.
    maximal = []
    for p in sorted(panels,key=lambda p:(-len(p),sorted(p))):
        if not any(p <= q for q in maximal): maximal.append(p)
    costs = {'item:'+i:v['cost'] for i,v in m['items'].items()}
    costs.update({'route:'+r['id']:r['cost'] for rs in offered.values() for r in rs})
    model = {'costs':costs, 'routes':{g:[sorted(_operations(r)) for r in offered[g]] for g in goals},
             'panels':[sorted(p) for p in maximal]}
    comp=compile_outcomes(model,goals,cap)
    cores=[]
    for n in range(1,len(goals)+1):
        for c in itertools.combinations(goals,n):
            s=frozenset(c)
            if s not in feasible and not any(set(q)<=s for q in cores):cores.append(list(c))
    return {'minimum_full_cost':comp['minimum_full_cost'],
            'full_within_budget':comp['full_within_budget'],
            'individual_minimum_costs':comp['individual_minimum_costs'],
            'optimal_full_plans':[_describe(m,p) for p in comp['optimal_full_plans']],
            'maximal_within_budget':[{**r,'plans':[_describe(m,p) for p in r['plans']]} for r in comp['maximal_within_budget']],
            'minimal_uncovered_goal_sets':cores,
            'full_tuple_rejection_counts':rejected,'rejection_examples':examples,
            'offered_route_counts':{g:len(v) for g,v in offered.items()}}


def analyze(m, selected, budget):
    routes=validate(m); goals=_selection(m,selected);need(nat(budget),'nonnegative integer cap')
    bound=1
    for g in goals:bound*=1+len(m['goals'][g]['routes'])
    need(bound<=LIMIT,'search limit exceeded, not infeasibility')
    issues={k:_route_issues(m,r) for k,(g,r) in routes.items() if g in goals}
    return {'scope':m['scope'],'branch':m['branch'],'basis':m['basis'],'unit':m['unit'],
            'selected':goals,'budget':budget,'model_sha256':digest(m),
            'phases':{p:_phase(m,goals,budget,p,issues) for p in PHASES},'route_issues':issues,
            'unresolved_effects':sorted(k for k,v in m['effects'].items() if v['status'] in UNRESOLVED),
            'admission':'PLAN_ONLY','external_effects':'NONE'}


def prepare(m, selected, budget, phase, chosen_routes):
    routes=validate(m);goals=_selection(m,selected);need(nat(budget) and phase in PHASES,'preview constraints')
    ids=names(chosen_routes);need(ids<=set(routes),'unknown chosen route')
    rs={routes[k][0]:routes[k][1] for k in ids}
    need(len(ids)==len(goals)==len(rs) and set(rs)==set(goals),'one route per current goal')
    for r in rs.values():
        need(not _route_issues(m,r),'route support changed or unavailable')
        need(all(m['items'][i['id']]['state'] in PHASES[phase] for i in r['items']),'phase support unavailable')
    need(_joint_issue(m,rs) is None,'joint route no longer eligible')
    items={i['id'] for r in rs.values() for i in r['items']}
    records={i['id'] for r in rs.values() for i in r['records']}
    effects={e for r in rs.values() for e in r['effects']}
    cost=sum(m['items'][i]['cost'] for i in items)+sum(r['cost'] for r in rs.values())
    need(cost<=budget,'preview exceeds cap')
    # Only material selected projection is pinned; changing unused evidence need
    # not invalidate an eligible old request. This is not global optimality.
    body={'schema':1,'scope':m['scope'],'branch':m['branch'],'basis':m['basis'],'unit':m['unit'],
          'goals':goals,'budget':budget,'phase':phase,'cost':cost,'chosen_routes':sorted(ids),
          'goal_contracts':{g:m['goals'][g]['contract'] for g in goals},'routes':rs,
          'items':{i:m['items'][i] for i in sorted(items)},'records':{i:m['records'][i] for i in sorted(records)},
          'required_effects':{e:m['effects'][e] for e in sorted(effects)},
          'separations':sorted([{'goals':sorted(q['goals']),'mode':q['mode']} for q in m['separations'] if set(q['goals'])<=set(goals)],key=lambda q:q['goals']),
          'effect':'PREVIEW_PLAN_ONLY'}
    # Detach all mutable data from caller.
    body=json.loads(json.dumps(body)); return {**body,'preview_sha256':digest(body)}


def receive(expected, submitted, current, active_goals, active_budget, active_unit):
    def hold(status, reason=None):return {'valid':False,'status':status,'reason':reason,'external_effects':'NONE'}
    try:
        need(isinstance(expected,dict),'expected preview required')
        if digest(expected)!=digest(submitted):return hold('REQUEST_NOT_EXPECTED')
        body={k:v for k,v in expected.items() if k!='preview_sha256'}
        need(expected.get('preview_sha256')==digest(body),'preview pin mismatch')
        if names(active_goals)!=set(expected['goals']):return hold('CURRENT_GOALS_CHANGED')
        if not nat(active_budget) or not is_text(active_unit):return hold('CURRENT_CONSTRAINTS_UNAVAILABLE')
        if active_unit!=expected['unit']:return hold('CURRENT_UNIT_CHANGED')
        now=prepare(current,expected['goals'],expected['budget'],expected['phase'],expected['chosen_routes'])
        if now!=expected:return hold('REVIEW_OR_REFRESH_REQUIRED','selected support or contract changed')
        if now['cost']>active_budget:return hold('CURRENT_BUDGET_INSUFFICIENT')
        return {'valid':True,'status':'PLAN_STILL_ELIGIBLE_LOCALLY','preview_sha256':expected['preview_sha256'],
                'remaining_headroom':active_budget-now['cost'],'admission':'PLAN_ONLY','external_effects':'NONE',
                'unresolved_effects':sorted(k for k,v in current['effects'].items() if v['status'] in UNRESOLVED)}
    except (ValueError,TypeError,KeyError,AttributeError,OverflowError) as e:
        return hold('REVIEW_OR_REFRESH_REQUIRED',str(e))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('model',type=Path);p.add_argument('--goals',nargs='+',required=True);p.add_argument('--budget',type=int,required=True)
    a=p.parse_args();print(json.dumps(analyze(json.loads(a.model.read_text()),a.goals,a.budget),ensure_ascii=False,indent=2,sort_keys=True))
