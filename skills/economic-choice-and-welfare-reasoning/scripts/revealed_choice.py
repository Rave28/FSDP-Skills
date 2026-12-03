"""Exact GARP and constructive Afriat rationalization on finite budget observations."""
from collections import deque
import re
from common import F,fields,matrix,vector,cli

def dot(a,b): return sum((x*y for x,y in zip(a,b)),F(0))
def paths(D):
    n=len(D); P=[]
    for i in range(n):
        path={i:[i]}; todo=deque([i])
        while todo:
            j=todo.popleft()
            for k in range(n):
                if D[j][k]<=0 and k not in path:
                    path[k]=path[j]+[k]; todo.append(k)
        P.append(path)
    return P

def parse(d):
    prices=matrix(d['prices'],cap=32); n,m=len(prices),len(prices[0]); bundles=matrix(d['bundles'],n,m,32)
    if any(x<=0 for row in prices for x in row) or any(x<0 for row in bundles for x in row): raise ValueError('require strictly positive prices and nonnegative bundles')
    # If budgets are given require exact exhaustion; otherwise observed expenditures define them.
    spent=[dot(p,x) for p,x in zip(prices,bundles)]
    if 'budgets' in d and vector(d['budgets'],n,32)!=spent: raise ValueError('supplied budgets must be exactly exhausted under local nonsatiation')
    D=[[dot(prices[i],bundles[j])-spent[i] for j in range(n)] for i in range(n)]
    return prices,bundles,spent,D

def cert_vector(v,n):
    # The output witness can be much larger than the original prices/quantities.
    if not isinstance(v,list) or len(v)!=n: raise ValueError('certificate vector length')
    out=[]
    for x in v:
        if isinstance(x,bool) or not isinstance(x,(int,str,F)): raise ValueError('expected rational certificate entries')
        if isinstance(x,F): y=x
        else:
            if isinstance(x,int) and x.bit_length()>13280: raise ValueError('certificate entry exceeds size cap')
            t=str(x)
            if not re.fullmatch(r'[+-]?[0-9]{1,4000}(?:/[0-9]{1,4000})?',t): raise ValueError('invalid certificate rational')
            y=F(t)
        if max(y.numerator.bit_length(),y.denominator.bit_length())>13280: raise ValueError('certificate entry exceeds size cap')
        out.append(y)
    return out

def verify(D,u,l):
    n=len(D)
    if any(z<=0 for z in l): return {'status':'INVALID_AFRIAT_CERTIFICATE','reason':'nonpositive slope'}
    for i in range(n):
        for j in range(n):
            if u[j]>u[i]+l[i]*D[i][j]: return {'status':'INVALID_AFRIAT_CERTIFICATE','violated_pair':[i,j],'slack':u[i]+l[i]*D[i][j]-u[j]}
    return {'status':'AFRIAT_CERTIFICATE_VALID','minimum_slack':min(u[i]+l[i]*D[i][j]-u[j] for i in range(n) for j in range(n))}

def construct(D,P):
    n=len(D); todo=set(range(n)); groups=[]
    while todo:
        i=min(todo); group=sorted(j for j in todo if j in P[i] and i in P[j]); groups.append(group); todo.difference_update(group)
    owner={i:k for k,g in enumerate(groups) for i in g}; edges=[set() for _ in groups]
    for i in range(n):
        for j in P[i]:
            if owner[i]!=owner[j]: edges[owner[i]].add(owner[j])
    rank={}; todo=set(range(len(groups)))
    while todo:
        ready=[i for i in sorted(todo) if not (edges[i]&todo)]
        if not ready: raise ArithmeticError('condensation cycle')
        i=ready[0]; rank[i]=len(rank); todo.remove(i)
    pos=[x for row in D for x in row if x>0]; neg=[-x for row in D for x in row if x<0]
    r=F(1,2) if not pos or not neg else min(pos)/(2*(max(neg)+min(pos)))
    u=[-r**rank[owner[i]] for i in range(n)]; l=[]
    for i in range(n):
        lower=max([F(0)]+[(u[j]-u[i])/D[i][j] for j in range(n) if D[i][j]>0])
        bounds=[(u[i]-u[j])/(-D[i][j]) for j in range(n) if D[i][j]<0]
        upper=min(bounds) if bounds else None
        if upper is not None and (upper<=0 or lower>upper): raise ArithmeticError('Afriat slope interval failure')
        l.append(lower if lower>0 else (min(F(1),upper)/2 if upper is not None else F(1)))
    if verify(D,u,l)['status']!='AFRIAT_CERTIFICATE_VALID': raise ArithmeticError('constructed Afriat inequality failure')
    return u,l,groups,rank,r

def solve(d):
    if not isinstance(d,dict): raise ValueError('expected object')
    mode=d.get('mode')
    if mode not in ('rationalize','verify'): raise ValueError('unknown mode')
    fields(d,['mode','prices','bundles']+(['utility','slopes'] if mode=='verify' else []),['budgets']+(['query_bundles'] if mode=='rationalize' else []))
    p,x,spent,D=parse(d); n=len(x)
    if mode=='verify': return verify(D,cert_vector(d['utility'],n),cert_vector(d['slopes'],n))
    query=None
    if 'query_bundles' in d:
        query=matrix(d['query_bundles'],cols=len(x[0]),cap=32)
        if any(v<0 for row in query for v in row): raise ValueError('negative query bundle')
    P=paths(D)
    for i in range(n):
        for j in sorted(P[i]):
            if D[j][i]<0:
                cycle=P[i][j]+[i]
                return {'status':'GARP_VIOLATION','revealed_cycle':cycle,'cost_differences':[D[k][l] for k,l in zip(cycle,cycle[1:])],'scope':'exact stable locally nonsatiated utility model; not behavioral diagnosis'}
    u,l,g,rank,r=construct(D,P)
    cert_vector(u,n);cert_vector(l,n)
    # Strict revealed comparisons use ANY path with at least one strictly affordable edge.
    strict=[[any(D[a][b]<0 and a in P[i] and j in P[b] for a in range(n) for b in range(n)) for j in range(n)] for i in range(n)]
    out={'status':'GARP_RATIONALIZED','utility':u,'slopes':l,'expenditures':spent,'revealed_weak':[[j in P[i] for j in range(n)] for i in range(n)],'revealed_strict':strict,'sccs':g,'utility_spacing_ratio':r,'certificate':verify(D,u,l),'utility_form':'U(z)=min_i(u_i+lambda_i*p_i dot (z-x_i)); one rationalizer, not cardinal identification'}
    if query is not None:
        out['example_rationalizer_values']=[min(u[i]+l[i]*(dot(p[i],v)-spent[i]) for i in range(n)) for v in query]
        out['query_scope']='values under constructed utility only; not identified welfare comparisons'
    return out
if __name__=='__main__': cli(solve)
