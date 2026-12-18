"""Construct or refute an exact class-invariant linear readout on finite worlds."""
import argparse
import itertools
import json
import math
from fractions import Fraction
from pathlib import Path

MAX_WORLDS=64
MAX_DIMENSION=12

def require(ok,msg):
    if not ok:
        raise ValueError(msg)

def atom(x):
    require(type(x) in (str,int,bool) and x!='','invalid target label')
    return type(x).__name__,x

def unique_object(pairs):
    d={}
    for k,v in pairs:
        require(k not in d,'duplicate JSON key')
        d[k]=v
    return d

def dot(a,b):
    return sum(x*y for x,y in zip(a,b))

def diff(a,b):
    return [x-y for x,y in zip(a,b)]

def kernel(rows,n):
    """Exact rational nullspace, returned as independently scaled integer columns."""
    A=[[Fraction(x) for x in r] for r in rows]
    piv=[]
    k=0
    for j in range(n):
        i=next((i for i in range(k,len(A)) if A[i][j]),None)
        if i is None:
            continue
        A[k],A[i]=A[i],A[k]
        a=A[k][j];A[k]=[x/a for x in A[k]]
        for i in range(len(A)):
            if i!=k and A[i][j]:
                a=A[i][j];A[i]=[x-a*y for x,y in zip(A[i],A[k])]
        piv.append(j);k+=1
    B=[]
    for j in range(n):
        if j in piv:
            continue
        v=[Fraction(0)]*n;v[j]=Fraction(1)
        for i,p in enumerate(piv):
            v[p]=-A[i][j]
        q=math.lcm(*(x.denominator for x in v))
        B.append([int(x*q) for x in v])
    return B,len(piv)

def analyze(data):
    require(isinstance(data,dict) and set(data)=={'worlds'},'expected worlds')
    worlds=data['worlds']
    require(isinstance(worlds,list),'worlds must be an array')
    if not worlds:
        return {'status':'INCONSISTENT_DATA'}
    vectors={};groups={};labels={};n=None
    for w in worlds:
        require(isinstance(w,dict) and set(w)=={'id','target','primitive_values'},'invalid world fields')
        i=w['id'];v=w['primitive_values'];t=atom(w['target'])
        require(isinstance(i,str) and i and i not in vectors,'unique nonempty world IDs required')
        require(isinstance(v,list) and len(v)>0 and all(type(x) is int for x in v),'primitive values must be nonempty integer vectors')
        if n is None:
            n=len(v)
        require(len(v)==n,'inconsistent dimension')
        vectors[i]=v;groups.setdefault(t,[]).append(i);labels[i]=t
    if len(worlds)>MAX_WORLDS or n>MAX_DIMENSION:
        return {'status':'SEARCH_LIMIT'}
    representatives=[g[0] for g in groups.values()]
    rows=[diff(vectors[i],vectors[g[0]]) for g in groups.values() for i in g[1:]]
    B,rank=kernel(rows,n)
    result={'scope':'EXPLICIT_FINITE_WORLDS_UNRESTRICTED_LINEAR_COEFFICIENTS','within_class_rank':rank,'kernel_basis':B}
    if len(representatives)==1:
        return result|{'status':'TARGET_ALREADY_IDENTIFIED','coefficients':[0]*n,'readings':{i:0 for i in vectors}}
    # Raw aliases are a stronger failure than linear class invariance.
    raw_alias=next(([a,b] for a,b in itertools.combinations(vectors,2) if labels[a]!=labels[b] and vectors[a]==vectors[b]),None)
    if raw_alias:
        return result|{'status':'LINEAR_INVARIANT_IMPOSSIBLE','obstruction_pair':raw_alias,'obstruction':'RAW_ALIAS'}
    polynomials=[]
    for a,b in itertools.combinations(representatives,2):
        d=diff(vectors[a],vectors[b]);p=[dot(v,d) for v in B]
        if not any(p):
            return result|{'status':'LINEAR_INVARIANT_IMPOSSIBLE','obstruction_pair':[a,b],'obstruction':'WITHIN_CLASS_SPAN'}
        polynomials.append(p)
    # Nonzero polynomials have at most degree roots. Choose one integer
    # outside the union, then map the moment vector back through the basis.
    bound=len(polynomials)*(len(B)-1)
    for t in range(bound+1):
        powers=[t**j for j in range(len(B))]
        if all(dot(p,powers) for p in polynomials):
            break
    else:
        raise AssertionError('root bound violated')
    coeff=[sum(B[j][i]*powers[j] for j in range(len(B))) for i in range(n)]
    g=math.gcd(*coeff)
    coeff=[x//g for x in coeff]
    if next(x for x in coeff if x)<0:
        coeff=[-x for x in coeff]
    readings={i:dot(coeff,v) for i,v in vectors.items()}
    gap=min(abs(readings[a]-readings[b]) for a,b in itertools.combinations(representatives,2))
    return result|{'status':'CONSTRUCTED','coefficients':coeff,'readings':readings,'minimum_class_gap':gap,'search_parameter':t,'search_bound':bound}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--input',required=True,type=Path);a=p.parse_args()
    try:
        require(a.input.stat().st_size<=8_000_000,'input too large')
        print(json.dumps(analyze(json.loads(a.input.read_text(),object_pairs_hook=unique_object)),indent=2,sort_keys=True))
    except (ValueError,TypeError,OSError) as e:
        print(json.dumps({'status':'INPUT_ERROR','message':str(e)}));return 2
    return 0

if __name__=='__main__':
    raise SystemExit(main())
