"""Compose explicit V2.16 support routes with FDL19 exposure/lock eligibility.
Both reviewed models must refer to the same goals and evidence identities.
No new source admission, history inference, actual reservation or execution.
"""
import copy
import itertools
from collections import Counter
import role_workbench as roles
import role_workfront as wf
from cognitive_workspace import digest, need


def _hold(status, **detail):
    return {'status':status,'valid':False,'external_effects':'NONE',**detail}


def _with_effects(result,m):
    # Report independently valid outstanding effect records even on a role hold.
    try:
        wf.validate(m)
        unresolved=sorted(k for k,v in m['effects'].items() if v['status'] in wf.UNRESOLVED)
    except (ValueError,TypeError,KeyError,AttributeError,OverflowError):
        unresolved=None  # unavailable, not an empty effect ledger
    return {**result,'unresolved_effects':unresolved}


def _context(m,c,links,active):
    routes=wf.validate(m); selected=wf._selection(m,active)
    roles._validate(c,selected)
    need(set(c['roles'])==set(m['goals']),'same reviewed goal/role identities required')
    need(isinstance(links,dict) and set(links)==set(c['evidence']) and set(links.values())<=set(m['items']),'complete explicit evidence-item links required')
    hold=roles._precondition(c,selected)
    if hold:return routes,selected,hold
    offered=[]
    for k,e in c['evidence'].items():
        r=m['records'].get(k); item=m['items'][links[k]]
        need(r is not None and r['pin']==e['revision'] and set(r['groups'])==set(e['roots']),'record revision/lineage mismatch: '+k)
        # A held observation and a future offer are not interchangeable.
        need((e['state']=='held' and item['state']=='verified') or
             (e['state']=='offered' and item['state']=='prospective') or
             (e['state']=='unavailable' and item['state'] in ('unknown','unavailable')),'evidence/item availability mismatch: '+k)
        if e['state']=='offered':offered.append(links[k])
    need(len(offered)==len(set(offered)),'separate offered units require separate item contracts')
    return routes,selected,None


def _check(m,c,links,rs):
    allocation={g:sorted(x['id'] for x in r['records']) for g,r in rs.items()}
    for g,r in rs.items():
        if not r['lineage_complete']:return _hold('HOLD_ROUTE_LINEAGE',role=g)
        for ref in r['records']:
            k=ref['id']; e=c['evidence'].get(k)
            if e is None or ref['pin']!=e['revision'] or links[k] not in {i['id'] for i in r['items']}:
                return _hold('HOLD_ROUTE_BINDING',role=g,evidence=k)
    return roles.check_allocation(c,sorted(rs),allocation)


def analyze(m,c,links,active,budget):
    """Filter original joint panels, then reuse the original cost compiler.
    Do not derive role sufficiency from counts or drop locked obligations.
    """
    try:
        routes,selected,hold=_context(m,c,links,active)
        if hold:return _with_effects(hold,m)
        need(wf.nat(budget),'current budget')
        bound=1
        for g in selected:bound*=1+len(m['goals'][g]['routes'])
        if bound>wf.LIMIT:return _with_effects(_hold('SEARCH_LIMIT',detail='joint role/workfront tuple cap'),m)
        panels=set();rejections=Counter();examples={};locked=set(c['locked'])
        for choice in itertools.product(*([None]+m['goals'][g]['routes'] for g in selected)):
            rs={g:r for g,r in zip(selected,choice) if r is not None}
            if not rs or not locked<=set(rs):continue
            ids=frozenset(r['id'] for r in rs.values())
            if not any(ids<=set(p) for p in m['joint_panels']):continue
            chk=_check(m,c,links,rs)
            if chk.get('valid'):panels.add(ids)
            else:
                rejections[chk['status']]+=1;examples.setdefault(chk['status'],chk)
        maximal=[]
        for p in sorted(panels,key=lambda q:(-len(q),sorted(q))):
            if not any(p<=q for q in maximal):maximal.append(p)
        view=copy.deepcopy(m);view['joint_panels']=[sorted(p) for p in maximal] or [[]]
        result=wf.analyze(view,selected,budget)
        # Downward-closed route panels are useful to the compiler but omitted
        # protected roles are NOT acceptable alternatives for this interaction.
        for phase in result['phases'].values():
            phase['maximal_within_budget']=[p for p in phase['maximal_within_budget'] if locked<=set(p['goals'])]
            if locked:
                phase['unprotected_subset_diagnostics']={k:phase.pop(k) for k in ('individual_minimum_costs','minimal_uncovered_goal_sets')}
        return {'status':'DECLARED_PLAN_VIEW','workfront':result,'protected_roles':sorted(locked),
                'role_rejections':dict(rejections),'role_rejection_examples':examples,'external_effects':'NONE'}
    except (ValueError,TypeError,KeyError,AttributeError,OverflowError) as e:return _with_effects(_hold('HOLD_BINDING',detail=str(e)),m)


def _selected(m,c,links,active,chosen):
    routes,selected,hold=_context(m,c,links,active);need(hold is None,'protected or unknown role history')
    rs={routes[k][0]:routes[k][1] for k in chosen}
    need(len(rs)==len(chosen)==len(selected) and set(rs)==set(selected),'one route per current role')
    check=_check(m,c,links,rs);need(check.get('valid') is True,'selected role allocation ineligible: '+check['status'])
    units={r['id'] for q in rs.values() for r in q['records']}
    # Bind only selected eligibility entries, not unrelated offered alternatives.
    specs={g:{**{k:v for k,v in c['roles'][g].items() if k!='eligible'},
                 'eligible':{r['id']:c['roles'][g]['eligible'][r['id']] for r in rs[g]['records']}} for g in selected}
    body={'contract_id':c['contract_id'],'roles':specs,'locked':c['locked'],
          'exclusive':sorted(sorted(p) for p in c['exclusive'] if set(p)<=set(selected)),
          'units':{k:c['evidence'][k] for k in sorted(units)},'links':{k:links[k] for k in sorted(units)}}
    return copy.deepcopy(body)


def prepare(m,c,links,active,budget,phase,chosen):
    w=wf.prepare(m,active,budget,phase,chosen)
    selected=_selected(m,c,links,active,chosen)
    body={'schema':1,'workfront':w,'role_binding':selected,'as_of':c['as_of'],
          'history_pins':sorted({digest(h) for h in c['history']}),'admission':'PLAN_ONLY'}
    return {**body,'preview_sha256':digest(body)}


def receive(expected,submitted,m,c,links,active,budget,unit):
    """Revalidate the exact witness, not a newly optimized replacement."""
    try:
        need(isinstance(expected,dict) and expected.get('schema')==1 and digest(expected)==digest(submitted),'expected request mismatch')
        need(expected['preview_sha256']==digest({k:v for k,v in expected.items() if k!='preview_sha256'}),'preview identity')
        w=expected['workfront']; received=wf.receive(w,w,m,active,budget,unit)
        if not received['valid']:return _with_effects(received,m)
        need(c['as_of']>=expected['as_of'] and set(expected['history_pins'])<={digest(h) for h in c['history']},'observed exposure history regressed')
        selected=_selected(m,c,links,active,w['chosen_routes'])
        need(selected==expected['role_binding'],'selected role contract/evidence changed')
        return {**received,'minimum_rechecked':False,'role_rechecked':True,'preview_sha256':expected['preview_sha256']}
    except (ValueError,TypeError,KeyError,AttributeError,OverflowError) as e:return _with_effects(_hold('HOLD_ROLE_REFRESH',detail=str(e)),m)
