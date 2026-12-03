"""Exact attainable risk/reward frontier for finite observed-state policies."""
from fractions import Fraction as F
from functools import lru_cache
from itertools import product
from exact_io import cli, keys, arr, integer, q, obj

class Limit(Exception): pass

def solve(d):
    keys(d, ['states','initial','horizon','failure','actions','terminal_rewards','risk_limit'], ['allow_initial_mixture','search_limit'])
    names=arr(d['states']); n=len(names)
    if not 1<=n<=16 or any(type(s) is not str or not s for s in names) or len(set(names))!=n: raise ValueError('invalid states')
    ids=set(names); h=integer(d['horizon'],0,8); init=d['initial']
    if init not in ids: raise ValueError('unknown initial state')
    fl=arr(d['failure']);
    if any(s not in ids for s in fl) or len(set(fl))!=len(fl): raise ValueError('invalid failure states')
    fail=set(fl); term=obj(d['terminal_rewards']); acts=obj(d['actions'])
    if set(term)!=ids or set(acts)!=ids: raise ValueError('state keys must match exactly')
    term={s:q(v) for s,v in term.items()}; menu={}; cap=q(d['risk_limit'])
    if not 0<=cap<=1: raise ValueError('risk limit must be a probability')
    mix=d.get('allow_initial_mixture',False)
    if type(mix) is not bool: raise ValueError('allow_initial_mixture must be boolean')
    limit=integer(d.get('search_limit',100000),1,500000); examined=0
    for s in names:
        a=obj(acts[s]); menu[s]={}
        if len(a)>8 or (s in fail and a): raise ValueError('at most eight actions; failure stops')
        for k,row in a.items():
            if type(k) is not str or not k: raise ValueError('invalid action name')
            row=arr(row); seen=set(); out=[]
            for r in row:
                keys(r,['next','p','reward']); t=r['next']; p=q(r['p']); w=q(r['reward'])
                if t not in ids or t in seen or not 0<p<=1: raise ValueError('unique successors and positive probabilities required')
                seen.add(t);out.append((t,p,w))
            if sum(p for _,p,_ in out)!=1: raise ValueError('transition probabilities must sum to one')
            menu[s][k]=out
    # A node is (risk, expected reward, policy). Keep a witness for each nondominated point.
    nodes=[]
    def node(record):
        nodes.append(record);return len(nodes)-1
    @lru_cache(None)
    def frontier(s,k):
        nonlocal examined
        if s in fail or k==0 or not menu[s]:
            return [(F(s in fail),term[s],node({'state':s,'remaining':k,'stop':True}))]
        best={}
        for a,row in sorted(menu[s].items()):
            branches=[frontier(t,k-1) for t,_,_ in row]
            for choices in product(*branches):
                examined+=1
                if examined>limit: raise Limit()
                risk=sum(p*c[0] for (_,p,_),c in zip(row,choices)); value=sum(p*(w+c[1]) for (_,p,w),c in zip(row,choices))
                if risk not in best or value>best[risk][0]:
                    best[risk]=(value,{'state':s,'remaining':k,'action':a,'branches':{t:c[2] for (t,_,_),c in zip(row,choices)}})
        result=[]; vmax=None
        for r,(v,tree) in sorted(best.items()):
            if vmax is None or v>vmax:result.append((r,v,node(tree)));vmax=v
        return result
    try: fr=frontier(init,h)
    except Limit: return {'status':'SEARCH_LIMIT','combinations_examined':limit}
    def rec(x): return {'risk':x[0],'value':x[1],'policy_root':x[2]}
    feasible=[x for x in fr if x[0]<=cap]
    best=max(feasible,key=lambda x:(x[1],-x[0])) if feasible else None
    result={'status':'OPTIMAL_IN_DECLARED_CLASS' if best is not None else 'RISK_CAP_INFEASIBLE','frontier':[rec(x) for x in fr], 'deterministic':rec(best) if best is not None else None,'combinations_examined':examined,'risk_limit':cap,'scope':'finite fully observed deterministic history policies; stop at failure or horizon or empty menu'}
    if mix:
        # Concave upper hull in increasing risk; nondominated values increase.
        hull=[]
        for x in fr:
            while len(hull)>=2:
                p,q0=hull[-2:]
                if (q0[1]-p[1])*(x[0]-q0[0]) <= (x[1]-q0[1])*(q0[0]-p[0]):hull.pop()
                else:break
            hull.append(x)
        candidates=[] if best is None else [(best[1],best[0],[(F(1),best)])]
        for x,y in zip(hull,hull[1:]):
            if x[0]<=cap<=y[0]:
                a=(y[0]-cap)/(y[0]-x[0]); candidates.append((a*x[1]+(1-a)*y[1],cap,[(p,z) for p,z in ((a,x),(1-a,y)) if p>0]))
        if candidates:
            v,r,pts=max(candidates,key=lambda t:(t[0],-t[1])); result['initial_mixture']={'risk':r,'value':v,'components':[{'weight':p,**rec(x)} for p,x in pts]}
        else: result['initial_mixture']=None
    # Share subpolicies instead of expanding exponentially many histories.
    pending=[x[2] for x in fr];keep=set()
    while pending:
        i=pending.pop()
        if i in keep:continue
        keep.add(i);pending.extend(nodes[i].get('branches',{}).values())
    result['policy_nodes']={str(i):nodes[i] for i in sorted(keep)}
    return result

if __name__=='__main__': cli(solve)
