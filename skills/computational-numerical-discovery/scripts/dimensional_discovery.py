#!/usr/bin/env python3
"""Exact dimension-constrained discovery on declared positive scalar models.
No fitted laws, inferred units, experimental execution, or empirical guarantees.
"""
import argparse
import json
import re
import sys
from fractions import Fraction as Q
from functools import reduce
from itertools import combinations
from math import gcd, lcm, prod

MAX_BYTES=2*1024*1024
MAX_POWER_SUM=128
COMMON=('mode','variables','dimensions','target')
SCOPE='Exact conditional algebra on declared dimensions, variables, and model class; not physical validation.'


def require(ok,msg):
    if not ok: raise ValueError(msg)


def fields(obj,required,optional=()):
    require(type(obj) is dict and set(required)<=set(obj)<=set(required)|set(optional),
            'missing or unexpected fields: '+', '.join(required))


def seq(v,lo,hi):
    require(type(v) is list and lo<=len(v)<=hi, f'expected list of length {lo}..{hi}')
    return v


def number(v):
    require(type(v) in (int,str), 'use integer or rational string, not bool or float')
    require(type(v) is not int or abs(v)<=10**6, 'integer too large')
    t=str(v)
    require(len(t)<=24 and re.fullmatch(r'-?[0-9]+(?:/[0-9]+|\.[0-9]+)?',t) is not None,
            'use bounded integer, fraction or plain decimal without exponent')
    try: x=Q(t)
    except ZeroDivisionError as e: raise ValueError("zero denominator") from e
    require(abs(x.numerator)<=10**6 and x.denominator<=10**6, 'rational magnitude limit')
    return x


def vec(v,n): return [number(x) for x in seq(v,n,n)]
def out(v): return [str(x) for x in v]
def dot(a,b): return sum((x*y for x,y in zip(a,b)),Q(0))
def ident(v):
    require(type(v) is str and v.strip()==v and 0<len(v)<=128,'invalid identifier')
    return v


def primitive(v):
    scale=lcm(*(x.denominator for x in v))
    z=[int(x*scale) for x in v]
    g=reduce(gcd,(abs(x) for x in z),0)
    if g: z=[x//g for x in z]
    if next((x for x in z if x),0)<0: z=[-x for x in z]
    return z


def linear(A,b,n):
    """RREF with row provenance for an inconsistency certificate."""
    m=len(A); M=[list(r)+[s] for r,s in zip(A,b)]
    T=[[Q(i==j) for j in range(m)] for i in range(m)]
    piv=[];i=0
    for j in range(n):
        k=next((k for k in range(i,m) if M[k][j]),None)
        if k is None: continue
        M[i],M[k]=M[k],M[i];T[i],T[k]=T[k],T[i]
        s=M[i][j];M[i]=[v/s for v in M[i]];T[i]=[v/s for v in T[i]]
        for k in range(m):
            if k!=i and M[k][j]:
                s=M[k][j];M[k]=[u-s*v for u,v in zip(M[k],M[i])];T[k]=[u-s*v for u,v in zip(T[k],T[i])]
        piv.append(j);i+=1
    for k,r in enumerate(M):
        if not any(r[:n]) and r[n]:
            return {'rank':len(piv),'contradiction':{'multipliers':out(T[k]),'lhs':out(r[:n]),'rhs':str(r[n])}}
    a=[Q(0)]*n
    for i,j in enumerate(piv):a[j]=M[i][n]
    basis=[]
    for j in range(n):
        if j in piv: continue
        z=[Q(0)]*n;z[j]=Q(1)
        for i,k in enumerate(piv):z[k]=-M[i][j]
        basis.append([Q(v) for v in primitive(z)])
    return {'rank':len(piv),'particular':a,'basis':basis}


def rank(A,n):
    M=[list(r) for r in A];i=0
    for j in range(n):
        k=next((k for k in range(i,len(M)) if M[k][j]),None)
        if k is None:continue
        M[i],M[k]=M[k],M[i];a=M[i][j]
        for k in range(i+1,len(M)):
            if M[k][j]:
                b=M[k][j]/a;M[k]=[v-b*w for v,w in zip(M[k],M[i])]
        i+=1
    return i


def plan(queries,offered,B):
    d=len(B);q=[[dot(v,b) for b in B] for v in queries];o=[[dot(v,b) for b in B] for v in offered]
    def enough(rows):return rank(rows+q,d)==rank(rows,d)
    if enough([]):return {'status':'TARGET_ALREADY_IDENTIFIED','selected_indices':[],'remaining_dimension':d,'subsets_checked':1}
    if not enough(o):return {'status':'UNAVAILABLE_WITH_OFFERED','remaining_dimension_if_all_used':d-rank(o,d)}
    checked=1
    for k in range(1,len(o)+1):
        for idx in combinations(range(len(o)),k):
            checked+=1;rows=[o[i] for i in idx]
            if enough(rows):return {'status':'MINIMUM_FOUND','selected_indices':list(idx),'remaining_dimension':d-rank(rows,d),'subsets_checked':checked}
    raise AssertionError('all offered were sufficient')


def monomial(d,D,dy,n,dim,base):
    observations=[]
    for z in seq(d.get('observations',[]),0,32):
        fields(z,('change','response'));observations.append((vec(z['change'],n),number(z['response'])))
    queries=[vec(z,n) for z in seq(d.get('queries',[]),0,16)]
    offered=[vec(z,n) for z in seq(d['offered'],0,12)] if 'offered' in d else None
    require(offered is None or queries,'offered requires at least one query')
    if 'contradiction' in dim:return {**base,'status':'DIMENSION_CONFLICT','contradiction':dim['contradiction']}
    fit=linear(D+[v for v,w in observations],dy+[w for v,w in observations],n)
    if 'contradiction' in fit:return {**base,'status':'MONOMIAL_CONFLICT','contradiction':fit['contradiction']}
    a,B=fit['particular'],fit['basis'];rr=[]
    for q in queries:
        v=dot(q,a);w=next((b for b in B if dot(q,b)),None)
        if w is not None:
            a2=[u+z for u,z in zip(a,w)]
            rr.append({'change':out(q),'status':'AMBIGUOUS','witness_exponents':[out(a),out(a2)],'witness_responses':[str(v),str(dot(q,a2))]})
        else:
            forced=all(not dot(q,b) for b in dim['basis'])
            rr.append({'change':out(q),'status':'DIMENSIONALLY_FORCED' if forced else 'MONOMIAL_IDENTIFIED','response':str(v)})
    result={**base,'status':'COMPATIBLE_MONOMIAL_FAMILY','particular':out(a),'remaining_basis':[out(b) for b in B],'rank':fit['rank'],'queries':rr}
    if offered is not None:result['plan']=plan(queries,offered,B)
    return result


def similarity(d,D,dy,n,dim,base):
    rows=[];ids=set()
    for z in seq(d['rows'],1,128):
        fields(z,('id','x','y'));i=ident(z['id']);require(i not in ids,'duplicate row id');ids.add(i)
        x=vec(z['x'],n);y=number(z['y']);require(min(x)>0 and y>0,'similarity requires strictly positive x and y');rows.append((i,x,y))
    if 'contradiction' in dim:return {**base,'status':'DIMENSION_CONFLICT','contradiction':dim['contradiction']}
    a=dim['particular'];m=lcm(*(v.denominator for v in a));z=[int(v*m) for v in a]
    B=[[int(v) for v in b] for b in dim['basis']]
    if m+sum(map(abs,z))>MAX_POWER_SUM or any(sum(map(abs,b))>MAX_POWER_SUM for b in B):
        return {**base,'status':'RESOURCE_LIMIT','reason':'integerized power budget exceeded; no similarity verdict'}
    def pwr(x,k):return prod(v**w for v,w in zip(x,k))
    groups={};collisions=[];result=[]
    for i,x,y in rows:
        key=tuple(pwr(x,b) for b in B);value=y**m/pwr(x,z)
        if key in groups:
            first,old=groups[key]
            if old!=value:collisions.append({'ids':[first,i],'pi':out(key),'normalized_powers':[str(old),str(value)]})
        else:groups[key]=(i,value)
        result.append({'id':i,'pi':out(key),'normalized_power':str(value)})
    return {**base,'status':'SIMILARITY_CONFLICT' if collisions else 'FINITE_ORBIT_COMPATIBLE','normalization_power':m,'normalization_exponents':z,'rows':result,'distinct_orbits':len(groups),'collisions':collisions}


def library(d,D,dy,n,dim,base):
    k=d['max_degree'];require(type(k) is int and 0<=k<=6,'max_degree must be integer 0..6')
    def terms(j,left,prefix):
        if j==n:yield prefix;return
        for i in range(left+1):yield from terms(j+1,left-i,prefix+[i])
    count=0;valid=[]
    for t in terms(0,k,[]):
        count+=1
        if [dot(row,t) for row in D]==dy:valid.append(t)
    return {**base,'status':'HOMOGENEOUS_LIBRARY' if valid else 'NO_TERMS_IN_LIBRARY','max_degree':k,'total_terms':count,'terms':valid}


def solve(d):
    require(type(d) is dict,'expected object');mode=d.get('mode');require(mode in ('monomial','similarity','library'),'unknown mode')
    if mode=='monomial':fields(d,COMMON,('observations','queries','offered'))
    elif mode=='similarity':fields(d,COMMON+('rows',))
    else:fields(d,COMMON+('max_degree',))
    names=[ident(v) for v in seq(d['variables'],1,8)];require(len(set(names))==len(names),'duplicate variables');n=len(names)
    D=[vec(r,n) for r in seq(d['dimensions'],1,8)];dy=vec(d['target'],len(D))
    dim=linear(D,dy,n)
    # Nullspace is useful even if the target has no dimensionally admissible prefactor.
    ker=linear(D,[Q(0)]*len(D),n)
    base={'mode':mode,'scope':SCOPE,'variables':names,'dimension_rank':ker['rank'],'dimensionless_basis':[out(b) for b in ker['basis']]}
    if 'particular' in dim:base['dimensional_particular']=out(dim['particular'])
    return {'monomial':monomial,'similarity':similarity,'library':library}[mode](d,D,dy,n,dim,base)


def unique(pairs):
    z={}
    for k,v in pairs:
        require(k not in z,'duplicate JSON key');z[k]=v
    return z


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('input',nargs='?',help='JSON file or stdin');a=p.parse_args()
    try:
        if a.input:
            with open(a.input,'rb') as f:raw=f.read(MAX_BYTES+1)
        else:raw=sys.stdin.buffer.read(MAX_BYTES+1)
        require(len(raw)<=MAX_BYTES,'input exceeds 2 MiB')
        print(json.dumps(solve(json.loads(raw,object_pairs_hook=unique)),indent=2,allow_nan=False))
    except (ValueError,TypeError,ZeroDivisionError,OSError,RecursionError,OverflowError) as e:
        print('INPUT_ERROR: '+str(e),file=sys.stderr);return 2
    return 0
if __name__=='__main__':sys.exit(main())
