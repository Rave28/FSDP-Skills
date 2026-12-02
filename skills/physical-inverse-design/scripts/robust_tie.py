#!/usr/bin/env python3
"""Exact small passive linear toy-network sizing; no real network safety or cascade certification."""
from fractions import Fraction as F
from itertools import product
import argparse, json, sys
from inverse_design import require, fields, rat, nonnegative, ident, listed, unique_pairs


def solve(A, rhs):
    """Exact Gaussian elimination with multiple right-hand sides."""
    n=len(A); m=[list(row)+[v[i] for v in rhs] for i,row in enumerate(A)]
    for j in range(n):
        p=next((i for i in range(j,n) if m[i][j]),None)
        require(p is not None,'disconnected or singular base: outside connected-model scope')
        m[j],m[p]=m[p],m[j]
        a=m[j][j]; m[j]=[x/a for x in m[j]]
        for i in range(n):
            if i!=j and m[i][j]:
                a=m[i][j];m[i]=[x-a*y for x,y in zip(m[i],m[j])]
    return [[m[i][n+k] for i in range(n)]+[F(0)] for k in range(len(rhs))]


def laplacian(n, edges):
    A=[[F(0) for _ in range(n-1)] for _ in range(n-1)]
    for _,u,v,g,_ in edges:
        if u<n-1:A[u][u]+=g
        if v<n-1:A[v][v]+=g
        if u<n-1 and v<n-1:A[u][v]-=g;A[v][u]-=g
    return A


def parse(d):
    fields(d,('mode','nodes','tie','scenarios'));require(d['mode']=='tie','unknown mode')
    names=[ident(s) for s in listed(d['nodes'],2,12,'need 2..12 nodes')];n=len(names)
    require(len(set(names))==n,'duplicate node')
    def endpoints(e):
        u,v=e['u'],e['v'];require(type(u) is str and type(v) is str and u in names and v in names and u!=v,'invalid endpoints')
        return names.index(u),names.index(v)
    def spec(e):
        fields(e,('id','u','v','lo','hi','cap'));u,v=endpoints(e)
        l,h=nonnegative(e['lo']),nonnegative(e['hi']);require(l<=h,'reversed conductance interval')
        return (ident(e['id']),u,v,l,h,nonnegative(e['cap']))
    tie=spec(d['tie']);tid,tu,tv,gl,gh,tc=tie
    cases=[];caseids=set();nc=0
    for c in listed(d['scenarios'],1,32,'need 1..32 scenarios'):
        fields(c,('id','edges','injections'),('drops',));cid=ident(c['id']);require(cid not in caseids,'duplicate scenario');caseids.add(cid)
        es=[spec(e) for e in listed(c['edges'],1,40,'need 1..40 base edges')]
        ids=[e[0] for e in es];require(len(set(ids))==len(ids) and tid not in ids,'duplicate edge identity')
        # All-low connectivity ensures every corner and intermediate graph is anchored.
        seen={0}
        for _ in range(n):
            for _,u,v,l,h,cap in es:
                if l>0 and (u in seen or v in seen):seen.update((u,v))
        require(len(seen)==n,'disconnected all-low base: outside connected-model scope')
        p=[rat(x) for x in listed(c['injections'],n,n,'injection dimension mismatch')];require(sum(p)==0,'injections must balance')
        ds=[];dids=set()
        for b in listed(c.get('drops',[]),0,40,'too many drops'):
            fields(b,('id','u','v','lo','hi'));u,v=endpoints(b);l,h=rat(b['lo']),rat(b['hi']);bid=ident(b['id'])
            require(l<=h and bid not in dids,'reversed bounds or duplicate drop identity');dids.add(bid);ds.append((bid,u,v,l,h))
        k=sum(l!=h for _,u,v,l,h,cap in es);require(k<=8,'too many uncertain edges per scenario');nc+=2**k
        require(nc<=4096,'corner limit exceeded')
        cases.append((cid,es,p,ds))
    return n,tie,cases,nc


def corners(es):
    for vals in product(*[(l,) if l==h else (l,h) for _,u,v,l,h,cap in es]):
        yield [(eid,u,v,g,cap) for (eid,u,v,l,h,cap),g in zip(es,vals)]


def affine_data(n, es, p, ds, tie):
    tid,u,v,gl,gh,cap=tie
    b=[F(int(i==u)-int(i==v)) for i in range(n-1)]
    theta,z=solve(laplacian(n,es),[p[:-1],b]);r=z[u]-z[v];d=theta[u]-theta[v]
    require(r>0,'nonpositive effective resistance')
    rows=[]
    for eid,a,c,g,k in es:
        rows.append(('flux',eid,g*(theta[a]-theta[c]),-g*d*(z[a]-z[c]),-k,k))
    rows.append(('flux',tid,F(0),d,-cap,cap))
    for did,a,c,l,h in ds:rows.append(('drop',did,theta[a]-theta[c],-d*(z[a]-z[c]),l,h))
    return r,d,rows


def to_t(g,r):return g/(1+g*r)
def to_g(t,r):return t/(1-r*t)


def run(d):
    n,tie,cases,nc=parse(d);tid,u,v,gl,gh,cap=tie
    low,high=gl,gh;low_w={'kind':'design_lower'};high_w={'kind':'design_upper'};neutral=[];failures=[];checks=0
    for cid,spec,p,ds in cases:
        allzero=True
        for es in corners(spec):
            r,delta,rows=affine_data(n,es,p,ds,tie);allzero &= delta==0
            tl,th=to_t(gl,r),to_t(gh,r)
            for kind,key,a,b,l,h in rows:
                checks+=1
                w={'scenario':cid,'corner':{eid:str(g) for eid,_,_,g,_ in es},'kind':kind,'id':key,'a':str(a),'b':str(b),'r':str(r),'allowed':[str(l),str(h)]}
                if b==0:
                    if not l<=a<=h:failures.append(dict(w,reason='constant_outside'))
                    continue
                x,y=sorted(((l-a)/b,(h-a)/b));x=max(x,tl);y=min(y,th)
                if x>y:
                    failures.append(dict(w,reason='no_value_in_design_range'));continue
                L,H=to_g(x,r),to_g(y,r)
                if L>low:low,low_w=L,dict(w,bound=str(L))
                if H<high:high,high_w=H,dict(w,bound=str(H))
        if allzero:neutral.append(cid)
    result={'mode':'tie','corner_count':nc,'constraint_checks':checks,'neutral_scenarios':neutral,'binding_lower':low_w,'binding_upper':high_w}
    if failures or low>high:
        return dict(result,status='INFEASIBLE_IN_MODEL',interval=None,first_empty_constraint=failures[0] if failures else None,combined_bounds=[str(low),str(high)])
    return dict(result,status='FEASIBLE_IN_MODEL',interval=[str(low),str(high)],witness=str((low+high)/2))


def evaluate(d,g):
    """Direct exact rebuild at every corner; no rank-one interval computation."""
    n,tie,cases,nc=parse(d);tid,u,v,gl,gh,cap=tie
    g=g if type(g) is F else rat(g);require(gl<=g<=gh,'design outside supplied interval')
    bad=[];out=[]
    for cid,spec,p,ds in cases:
        for es0 in corners(spec):
            es=es0+[(tid,u,v,g,cap)];theta=solve(laplacian(n,es),[p[:-1]])[0]
            flux={eid:k*(theta[a]-theta[b]) for eid,a,b,k,_ in es};drops={did:theta[a]-theta[b] for did,a,b,_,_ in ds}
            for eid,_,_,_,k in es:
                if abs(flux[eid])>k:bad.append({'scenario':cid,'kind':'flux','id':eid,'value':str(flux[eid]),'corner':{eid:str(k) for eid,_,_,k,_ in es0}})
            for did,_,_,l,h in ds:
                if not l<=drops[did]<=h:bad.append({'scenario':cid,'kind':'drop','id':did,'value':str(drops[did])})
            out.append({'scenario':cid,'corner':{eid:str(k) for eid,_,_,k,_ in es0},'flux':{i:str(x) for i,x in flux.items()},'drops':{i:str(x) for i,x in drops.items()}})
    return {'safe_all_corners':not bad,'corner_count':nc,'violations':bad,'corners':out}


def parallel_survival(g,c,P):
    """Independent parallel branches, fixed positive total load; overload strictly > capacity.
    Input exact rational values; return greatest surviving set under irreversible overload removal.
    No probabilities or real cascade prediction."""
    require(type(g) is list and type(c) is list and 1<=len(g)==len(c)<=1000,'bad branch count')
    require(all(type(x) in (int,F) and x>0 for x in g) and all(type(x) in (int,F) and x>=0 for x in c) and type(P) in (int,F) and P>=0,'invalid branch or load')
    g=list(map(F,g));c=list(map(F,c));P=F(P);r=[a/b for a,b in zip(c,g)]
    crit=max(t*sum(g[i] for i in range(len(g)) if r[i]>=t) for t in set(r))
    S=list(range(len(g)));trace=[S.copy()]
    while S:
        G=sum(g[i] for i in S);T=[i for i in S if P*g[i]<=c[i]*G]
        if S==T:break
        S=T;trace.append(S.copy())
    return {'survivors':S,'critical_load':crit,'initial_no_overload_load':min(r)*sum(g),'trace':trace}


def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('input',nargs='?');ap.add_argument('--evaluate');a=ap.parse_args()
    try:
        if a.input:
            with open(a.input,'rb') as f:raw=f.read(2**20+1)
        else:raw=sys.stdin.buffer.read(2**20+1)
        require(len(raw)<=2**20,'input too large');d=json.loads(raw,object_pairs_hook=unique_pairs)
        print(json.dumps(evaluate(d,a.evaluate) if a.evaluate is not None else run(d),indent=2))
    except (ValueError,TypeError,KeyError,OSError,ArithmeticError,RecursionError) as e:
        print('INPUT_OR_COMPUTATION_ERROR: '+str(e),file=sys.stderr);return 2
    return 0
if __name__=='__main__':sys.exit(main())
