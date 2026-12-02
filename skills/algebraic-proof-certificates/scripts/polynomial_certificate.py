#!/usr/bin/env python3
"""A small exact rational polynomial proof-certificate checker/constructor.
No parser for executable expressions; not a general theorem prover.
"""
from fractions import Fraction as F
from exact_io import q,arr,vec,integer,keys,cli

CAP_TERMS=4096
CAP_DEG=24

def add(a,b):
    c=a.copy()
    for k,v in b.items():
        c[k]=c.get(k,F(0))+v
        if c[k]==0: del c[k]
    if len(c)>CAP_TERMS:raise ValueError('expanded polynomial term cap')
    return c

def scale(a,s):return {k:v*s for k,v in a.items() if v*s}
def mul(a,b):
    if len(a)*len(b)>CAP_TERMS*32:raise ValueError('polynomial multiplication cap')
    c={}
    for i,v in a.items():
        for j,w in b.items():
            k=tuple(x+y for x,y in zip(i,j))
            if sum(k)>CAP_DEG:raise ValueError('expanded polynomial degree cap')
            c[k]=c.get(k,F(0))+v*w
    c={k:v for k,v in c.items() if v}
    if len(c)>CAP_TERMS:raise ValueError('expanded polynomial term cap')
    return c

def constant(v,n):return {(0,)*n:v} if v else {}
def parse(p,n):
    p=arr(p)
    if len(p)>256:raise ValueError('input polynomial term cap')
    out={}
    for t in p:
        a,e=arr(t,2);a=q(a);e=tuple(integer(x,0,12) for x in arr(e,n))
        if sum(e)>12:raise ValueError('input degree cap')
        out=add(out,{e:a} if a else {})
    return out

def poly(p):return [[str(v),list(k)] for k,v in sorted(p.items())]
def evaluate(p,x):
    ans=F(0)
    for k,v in p.items():
        for a,b in zip(x,k):v*=a**b
        ans+=v
    return ans

def check(d):
    keys(d,['mode','dimension','target','lower_bound','inequalities','equalities','squares','equality_terms'],['domain_witness'])
    n=integer(d['dimension'],1,6);p=parse(d['target'],n);L=q(d['lower_bound']);g=[parse(v,n) for v in arr(d['inequalities'])];h=[parse(v,n) for v in arr(d['equalities'])]
    if len(g)>32 or len(h)>32:raise ValueError('premise cap')
    terms=arr(d['squares']);eq=arr(d['equality_terms'])
    if len(terms)>64 or len(eq)>64:raise ValueError('certificate term cap')
    rhs={}
    for t in terms:
        keys(t,['weight','square','factors']);w=q(t['weight'])
        if w<0:raise ValueError('negative square weight')
        s=parse(t['square'],n);f=arr(t['factors'])
        if len(f)>8:raise ValueError('factor count cap')
        a=scale(mul(s,s),w)
        for i in f:a=mul(a,g[integer(i,0,len(g)-1)])
        rhs=add(rhs,a)
    for t in eq:
        keys(t,['index','multiplier']);i=integer(t['index'],0,len(h)-1);rhs=add(rhs,mul(h[i],parse(t['multiplier'],n)))
    residual=add(add(p,constant(-L,n)),scale(rhs,-1))
    nonempty='NOT_ESTABLISHED' if g or h else 'UNCONSTRAINED_NONEMPTY'
    if 'domain_witness' in d:
        x=vec(d['domain_witness'],n)
        if any(evaluate(v,x)<0 for v in g) or any(evaluate(v,x)!=0 for v in h):raise ValueError('domain witness violates declared premises')
        nonempty='EXPLICIT_RATIONAL_WITNESS'
    return {'status':'CERTIFICATE_VALID' if not residual else 'CERTIFICATE_INVALID','identity_residual':poly(residual),
        'lower_bound':L,'domain_nonemptiness':nonempty,
        'scope':'Exact polynomial identity under declared real sign/equality premises; not a general proof assistant, novelty or physical applicability certificate.'}

def quadratic(d):
    keys(d,['mode','dimension','target','lower_bound']);n=integer(d['dimension'],1,6);p=parse(d['target'],n);L=q(d['lower_bound'])
    if any(sum(k)>2 for k in p):raise ValueError('quadratic mode requires degree <=2')
    t=add(p,constant(-L,n));N=n+1;A=[[F(0)]*N for _ in range(N)]
    for e,c in t.items():
        v=[i+1 for i,a in enumerate(e) for _ in range(a)]
        i,j=([0]*(2-len(v))+v)
        if i==j:A[i][j]+=c
        else:A[i][j]+=c/2;A[j][i]+=c/2
    S=[];active=list(range(N));basis=[(0,)*n]+[tuple(int(i==j) for i in range(n)) for j in range(n)]
    while active:
        if any(A[i][i]<0 for i in active):
            return {'status':'NO_QUADRATIC_SOS_AT_DECLARED_BOUND','reason':'negative Schur pivot; no global nonnegative quadratic certificate at this bound'}
        i=next((j for j in active if A[j][j]>0),None)
        if i is None:
            if any(A[j][k]!=0 for j in active for k in active):return {'status':'NO_QUADRATIC_SOS_AT_DECLARED_BOUND','reason':'zero diagonal with nonzero off-diagonal'}
            break
        w=A[i][i];v={basis[j]:A[i][j]/w for j in active if A[i][j]!=0}
        S.append({'weight':str(w),'square':poly(v),'factors':[]})
        active.remove(i)
        for j in active:
            for k in active:A[j][k]-=A[j][i]*A[i][k]/w
    cert={'mode':'verify','dimension':n,'target':d['target'],'lower_bound':d['lower_bound'],'inequalities':[],'equalities':[],'squares':S,'equality_terms':[]}
    r=check(cert);assert r['status']=='CERTIFICATE_VALID'
    return {'status':'EXACT_QUADRATIC_SOS_CONSTRUCTED','certificate':cert,'verification':r,'square_count':len(S)}

def run(d):
    if d.get('mode')=='verify':return check(d)
    if d.get('mode')=='quadratic':return quadratic(d)
    raise ValueError('unknown mode')
if __name__=='__main__':cli(run)
