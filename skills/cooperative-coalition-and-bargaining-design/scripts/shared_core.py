"""Common precommitted allocation under finite jointly specified TU scenarios."""
from coalition import run as core, rat
from exact_io import arr, keys, obj, integer, cli

def run(d):
    keys(d,['players','worlds']);p=arr(d['players']);n=integer(len(p),2,4)
    if any(type(s)!=str or not s or len(s)>40 or ',' in s for s in p) or len(set(p))!=n:raise ValueError('invalid players')
    N=(1<<n)-1;names={m:','.join(p[i] for i in range(n) if m>>i&1) for m in range(N+1)}
    worlds=obj(d['worlds']);integer(len(worlds),1,8);v={}
    for label,table in worlds.items():
        if type(label)!=str or not label or set(obj(table))!=set(names.values()):raise ValueError('require full coalition tables')
        v[label]={k:rat(t) for k,t in table.items()}
        if v[label]['']!=0:raise ValueError('empty coalition value must be zero')
    world_status={label:core({'players':p,'values':{k:str(x) for k,x in t.items()}})['status'] for label,t in v.items()}
    totals={label:str(t[names[N]]) for label,t in v.items()}
    out={'world_status':world_status,'grand_totals':totals,'scope':'One allocation fixed before observing the scenario; TU, hard individual options, exact efficiency in every world. No scenario probabilities or authority.'}
    if len(set(totals.values()))!=1:return {**out,'status':'INCOMPATIBLE_GRAND_TOTALS'}
    cap={k:max(t[k] for t in v.values()) for k in names.values()};active={k:[w for w,t in v.items() if t[k]==cap[k]] for k in cap}
    out.update(worst_claims={k:str(x) for k,x in cap.items()},claim_witness_worlds=active)
    deficit=sum(cap[s] for s in p)-cap[names[N]]
    if deficit>0:return {**out,'status':'NO_COMMON_INDIVIDUAL_PARTICIPATION','outside_option_deficit':str(deficit)}
    z=core({'players':p,'values':{k:str(x) for k,x in cap.items()}});x=z['least_core']['allocation'];eps=z['epsilon']
    gaps={w:{names[m]:str(t[names[m]]-sum(rat(x[i]) for i in range(n) if m>>i&1)) for m in range(1,N)} for w,t in v.items()}
    if any(rat(g)> (0 if k in p else rat(eps)) for t in gaps.values() for k,g in t.items()):raise ArithmeticError('scenario certificate failure')
    return {**out,'status':'COMMON_CORE' if rat(eps)==0 else 'COMMON_LEAST_CORE','epsilon':eps,'allocation':x,'scenario_excesses':gaps,'certificate':z['certificate']}

if __name__=='__main__':cli(run)
