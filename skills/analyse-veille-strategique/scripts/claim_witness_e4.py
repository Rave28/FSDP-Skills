"""Check a minimum against a declared finite route menu, not its completeness."""
from decision_math import rational

def check_minimum(rows, policy_ids, asserted, *, complete):
    if type(complete) is not bool: raise ValueError('explicit completeness required')
    table={}
    for k,v,feasible in rows:
        if k in table or not isinstance(k,str) or not k or type(feasible) is not bool: raise ValueError('route identity/feasibility')
        table[k]=(rational(v),feasible)
    if not policy_ids or len(set(policy_ids))!=len(policy_ids) or any(k not in table for k in policy_ids): raise ValueError('unknown/duplicate policy class')
    feasible=[(table[k][0],k) for k in policy_ids if table[k][1]]
    if not feasible: return {'status':'NO_FEASIBLE_DECLARED_ROUTE' if complete else 'UNRESOLVED','best':None,'witnesses':[]}
    best=min(v for v,k in feasible); a=rational(asserted)
    if a>best or (complete and a!=best): status='CONTRADICTED'
    elif not complete: status='UPPER_BOUND_ONLY' if a==best else 'UNRESOLVED'
    else: status='MATCH_DECLARED_COMPLETE_MENU'
    return {'status':status,'best':str(best),'witnesses':[k for v,k in feasible if v==best]}
