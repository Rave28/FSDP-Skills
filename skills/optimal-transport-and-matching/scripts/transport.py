"""Exact small rational transportation, dual potentials, and Hall mass cuts."""
from exact import F,q,need,arr,count,main

def model(d):
    a=[q(x) for x in arr(d['supply'],1,16,'supply')]; b=[q(x) for x in arr(d['demand'],1,16,'demand')]
    need(min(a+b)>=0 and sum(a)==sum(b)>0,'nonnegative equal positive marginal mass required')
    c=[[None if x is None else q(x) for x in arr(row,len(b),len(b),'cost row')] for row in arr(d['cost'],len(a),len(a),'cost')]
    return a,b,c

def optimum(a,b,c):
    m,n=len(a),len(b); t=m+n+1; N=t+1; total=sum(a); g=[[] for _ in range(N)]
    def edge(u,v,cap,cost):
        i,j=len(g[u]),len(g[v]);g[u].append([v,j,cap,cost]);g[v].append([u,i,F(0),-cost]); return i
    for i,x in enumerate(a):edge(0,1+i,x,F(0))
    idx={}
    for i in range(m):
        for j in range(n):
            if c[i][j] is not None: idx[i,j]=edge(1+i,1+m+j,total+1,c[i][j])
    for j,x in enumerate(b):edge(1+m+j,t,x,F(0))
    def distances(source):
        dist=[F(0) if source is None or k==source else None for k in range(N)];pred=[None]*N
        for _ in range(N-1):
            changed=False
            for u in range(N):
                if dist[u] is None:continue
                for k,(v,_,cap,cost) in enumerate(g[u]):
                    if cap>0 and (dist[v] is None or dist[u]+cost<dist[v]):
                        dist[v]=dist[u]+cost;pred[v]=(u,k);changed=True
            if not changed:break
        # A negative residual cycle would violate the SSP invariant.
        for u in range(N):
            if dist[u] is not None:
                for v,_,cap,cost in g[u]:
                    assert not (cap>0 and (dist[v] is None or dist[u]+cost<dist[v]))
        return dist,pred
    sent=F(0); iterations=0
    while sent<total:
        if iterations>=10000:return {'status':'SEARCH_LIMIT','sent':sent}
        dist,pred=distances(0)
        if dist[t] is None:
            rows=[i for i in range(m) if dist[1+i] is not None]
            cols=[j for j in range(n) if any(c[i][j] is not None for i in rows)]
            deficit=sum(a[i] for i in rows)-sum(b[j] for j in cols)
            assert deficit>0
            return {'status':'INFEASIBLE','rows':rows,'neighbor_columns':cols,'mass_deficit':deficit}
        path=[];v=t;seen=set()
        while v!=0:
            assert v not in seen and pred[v] is not None;seen.add(v);u,k=pred[v];path.append((u,k));v=u
        f=min(total-sent,*(g[u][k][2] for u,k in path))
        for u,k in path:
            v,j,_,_=g[u][k];g[u][k][2]-=f;g[v][j][2]+=f
        sent+=f;iterations+=1
    X=[[F(0) for _ in b] for _ in a]
    for (i,j),k in idx.items():
        v,r,_,_=g[1+i][k];X[i][j]=g[v][r][2]
    dist,_=distances(None);u=[-dist[1+i] for i in range(m)];v=[dist[1+m+j] for j in range(n)]
    val=verify(a,b,c,X,u,v)
    return {'status':'OPTIMAL','plan':X,'row_potential':u,'column_potential':v,'objective':val,'augmentations':iterations}

def verify(a,b,c,X,u,v):
    m,n=len(a),len(b)
    need(len(X)==len(u)==m and len(v)==n and all(len(row)==n for row in X),'certificate dimensions')
    need(all(x>=0 for row in X for x in row),'negative mass')
    need([sum(row) for row in X]==a and [sum(X[i][j] for i in range(m)) for j in range(n)]==b,'marginal mismatch')
    for i in range(m):
        for j in range(n):
            if c[i][j] is None: need(X[i][j]==0,'forbidden pair')
            else:need(u[i]+v[j]<=c[i][j],'dual inequality violated')
    p=sum(c[i][j]*X[i][j] for i in range(m) for j in range(n) if c[i][j] is not None); dual=sum(x*y for x,y in zip(a,u))+sum(x*y for x,y in zip(b,v))
    need(p==dual,'nonzero primal-dual gap'); return p

def solve(d):
    a,b,c=model(d);mode=d.get('mode','min')
    if mode=='verify':
        e=d['certificate'];return {'status':'CERTIFICATE_VALID','objective':verify(a,b,c,[[q(x) for x in row] for row in e['plan']],[q(x) for x in e['row_potential']],[q(x) for x in e['column_potential']])}
    if mode=='min':return optimum(a,b,c)
    if mode=='range':
        lo=optimum(a,b,c)
        if lo['status']!='OPTIMAL':return lo
        hi=optimum(a,b,[[None if x is None else -x for x in row] for row in c])
        if hi['status']!='OPTIMAL': return hi
        return {'status':'SHARP_RANGE','range':[lo['objective'],-hi['objective']],'minimum_certificate':lo,'negated_maximum_certificate':hi}
    raise ValueError('unknown mode')
if __name__=='__main__':main(solve)
