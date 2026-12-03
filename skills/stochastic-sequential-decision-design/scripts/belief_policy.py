"""Exact finite observation-history risk/reward policies; absorbing hidden failure."""
from fractions import Fraction as F
from functools import lru_cache
from itertools import product,combinations
from exact_io import cli,keys,arr,obj,integer,q,vec

class Limit(Exception):pass

def solve(d):
    keys(d,['states','belief','horizon','failure','actions','risk_limit'],['terminal_rewards','allow_initial_mixture','search_limit'])
    names=arr(d['states']);n=len(names)
    if not 1<=n<=8 or any(type(s) is not str or not s for s in names) or len(set(names))!=n:raise ValueError('invalid states')
    ix={s:i for i,s in enumerate(names)};h=integer(d['horizon'],0,5);b0=tuple(vec(d['belief'],n,True));fail=set(arr(d['failure']));cap=q(d['risk_limit']);mix=d.get('allow_initial_mixture',False)
    if sum(b0)!=1 or not fail.issubset(ix) or not 0<=cap<=1 or type(mix) is not bool:raise ValueError('invalid belief, failure, cap or mixture')
    fs={ix[s] for s in fail};tr=vec(d.get('terminal_rewards',[0]*n),n);A=obj(d['actions']);limit=integer(d.get('search_limit',100000),1,300000)
    if not 1<=len(A)<=8 or any(not a for a in A):raise ValueError('action count or name')
    model={};obs=set()
    for a,rows in A.items():
        rows=arr(rows,n);table=[]
        for i,row in enumerate(rows):
            if row is None:table.append(None);continue
            rs=[];seen=set()
            for r in arr(row):
                keys(r,['next','observation','p','reward']);j=ix[r['next']];o=r['observation'];p=q(r['p']);w=q(r['reward'])
                if type(o) is not str or not o or (j,o) in seen or not 0<p<=1:raise ValueError('invalid joint outcome')
                if i in fs and (j not in fs or w!=0):raise ValueError('failure must be absorbing with zero subsequent reward')
                seen.add((j,o));obs.add(o);rs.append((j,o,p,w))
            if sum(t[2] for t in rs)!=1:raise ValueError('joint transition row not normalized')
            table.append(rs)
        model[a]=table
    if len(obs)>8:raise ValueError('observation alphabet cap')
    nodes=[];examined=0
    def node(x):nodes.append(x);return len(nodes)-1
    @lru_cache(None)
    def fr(b,k):
        nonlocal examined
        examined+=1
        if examined>limit:raise Limit()
        if k==0:
            return [(sum(b[i] for i in fs),sum(p*t for p,t in zip(b,tr)),node({'belief':b,'remaining':0,'stop':True}))]
        candidates={}
        for a,rows in sorted(model.items()):
            if any(p and rows[i] is None for i,p in enumerate(b)):continue
            by={};im=F(0)
            for i,p in enumerate(b):
                if not p:continue
                for j,o,t,w in rows[i]:
                    z=p*t;by.setdefault(o,[F(0)]*n)[j]+=z;im+=z*w
            branches=[]
            for o,v in sorted(by.items()):
                z=sum(v);post=tuple(x/z for x in v);branches.append((o,z,fr(post,k-1)))
            for choices in product(*(u[2] for u in branches)):
                examined+=1
                if examined>limit:raise Limit()
                r=sum(t*c[0] for (_,t,_),c in zip(branches,choices));v=im+sum(t*c[1] for (_,t,_),c in zip(branches,choices))
                if r not in candidates or v>candidates[r][0]:candidates[r]=(v,{'belief':b,'remaining':k,'action':a,'branches':{o:{'p':z,'node':c[2]} for (o,z,_),c in zip(branches,choices)}})
        out=[];best=None
        for r,(v,tree) in sorted(candidates.items()):
            if best is None or v>best:out.append((r,v,node(tree)));best=v
        return out
    try:f=fr(b0,h)
    except Limit:return {'status':'SEARCH_LIMIT','limit':limit}
    def rec(t):return {'risk':t[0],'value':t[1],'policy_root':t[2]}
    feasible=[x for x in f if x[0]<=cap];best=max(feasible,key=lambda x:(x[1],-x[0])) if feasible else None
    out={'status':'OPTIMAL_IN_DECLARED_CLASS' if best is not None else ('RISK_CAP_INFEASIBLE' if f else 'NO_PATHWISE_FEASIBLE_POLICY'),'frontier':[rec(x) for x in f],'deterministic':rec(best) if best is not None else None,'risk_limit':cap,'examined':examined,'scope':'known finite joint next-state/observation law; deterministic history policies; fixed horizon; absorbing failure; support-wide action eligibility'}
    if mix:
        hull=[]
        for x in f:
            while len(hull)>=2 and (hull[-1][1]-hull[-2][1])*(x[0]-hull[-1][0])<=(x[1]-hull[-1][1])*(hull[-1][0]-hull[-2][0]):hull.pop()
            hull.append(x)
        C=[] if best is None else [(best[1],best[0],[(F(1),best)])]
        for x,y in zip(hull,hull[1:]):
            if x[0]<=cap<=y[0]:
                a=(y[0]-cap)/(y[0]-x[0]);C.append((a*x[1]+(1-a)*y[1],cap,[(a,x),(1-a,y)]))
        if C:
            v,r,pts=max(C,key=lambda a:(a[0],-a[1]));out['initial_mixture']={'risk':r,'value':v,'components':[{'weight':p,**rec(x)} for p,x in pts if p]}
        else:out['initial_mixture']=None
    keep=set();pending=[x[2] for x in f]
    while pending:
        i=pending.pop()
        if i in keep:continue
        keep.add(i);pending.extend(t['node'] for t in nodes[i].get('branches',{}).values())
    out['policy_nodes']={str(i):nodes[i] for i in sorted(keep)}
    return out

if __name__=='__main__':cli(solve)
