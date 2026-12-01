"""Exact coprime-AP squarefree counting and Z[sqrt(-5)] lattice witnesses."""
from math import gcd, isqrt
from itertools import combinations

def mobius(n):
    mu=[1]*(n+1); mu[0]=0
    prime=[True]*(n+1)
    for p in range(2,n+1):
        if prime[p]:
            for j in range(p,n+1,p):
                prime[j]=False; mu[j]*=-1
            for j in range(p*p,n+1,p*p): mu[j]=0
    return mu

def squarefree_ap(N,q,a,D=None):
    if type(N) is not int or type(q) is not int or type(a) is not int or N<1 or q<1 or gcd(a,q)!=1:
        raise ValueError('require positive N,q and integer residue coprime to q')
    r=isqrt(N); D=r if D is None else D
    if type(D) is not int or not 1<=D<=r: raise ValueError('require 1 <= D <= isqrt(N)')
    mu=mobius(D); total=0
    for d in range(1,D+1):
        if not mu[d] or gcd(d,q)!=1: continue
        b=(a*pow(d*d,-1,q))%q if q>1 else 0
        first=b or q; M=N//(d*d)
        total+=mu[d]*max(0,1+(M-first)//q)
    err=0 if D==r else min(N//D, N//(q*D)+(r-D))
    return {'partial':total,'error_bound':err,'D':D,'exact':D==r}

def mul(v,w):
    a,b=v; c,d=w
    return (a*c-5*b*d,a*d+b*c)

def principal(v): return [v,mul(v,(0,1))]
def ideal_product(I,J): return [mul(v,w) for v in I for w in J]
def lattice_index(vs):
    vs=list(vs); k=0
    for (a,b),(c,d) in combinations(vs,2): k=gcd(k,abs(a*d-b*c))
    if k==0: raise ValueError('require full-rank integer lattice')
    return k

def same_lattice(I,J):
    I=list(I); J=list(J)
    return lattice_index(I)==lattice_index(J)==lattice_index(I+J)

def norm_solutions(n):
    if type(n) is not int or n<0: raise ValueError('nonnegative integer norm required')
    out=[]
    for b in range(-isqrt(n//5),isqrt(n//5)+1):
        r=n-5*b*b; a=isqrt(r)
        if a*a==r:
            out.extend((i,b) for i in sorted({a,-a}))
    return sorted(out)

if __name__=='__main__':
    import json
    print(json.dumps({'ap_exact':squarefree_ap(1000,5,2),'ap_truncated':squarefree_ap(1000,5,2,10),'norm2':norm_solutions(2),'norm3':norm_solutions(3),'norm6':norm_solutions(6)},indent=2))
