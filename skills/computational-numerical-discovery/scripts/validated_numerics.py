#!/usr/bin/env python3
"""Exact rational interval certificates for small polynomial systems and ranges."""
import itertools,json,sys
from fractions import Fraction as F
from pathlib import Path
import re
import sympy as s


def q(v):
    if isinstance(v,bool) or not isinstance(v,(str,int)) or not re.fullmatch(r"-?[0-9]{1,18}(?:/[0-9]{1,18}|\.[0-9]{1,18})?",str(v)):raise ValueError('use integer or rational string')
    return F(v)


def add(a,b):return (a[0]+b[0],a[1]+b[1])
def scale(c,a):return (c*a[0],c*a[1]) if c>=0 else (c*a[1],c*a[0])
def mul(a,b):
    v=[x*y for x in a for y in b];return min(v),max(v)
def power(a,k):
    if k==0:return F(1),F(1)
    v=[a[0]**k,a[1]**k];return (F(0) if k%2==0 and a[0]<=0<=a[1] else min(v),max(v))
def total(xs):return sum((a for a,b in xs),F(0)),sum((b for a,b in xs),F(0)) # xs must be reusable

def parse_box(raw):
    if not isinstance(raw,list) or not 1<=len(raw)<=4:raise ValueError('box dimension 1..4 required')
    out=[]
    for v in raw:
        if not isinstance(v,list) or len(v)!=2:raise ValueError('interval pair required')
        a,b=map(q,v)
        if a>b:raise ValueError('reversed interval')
        out.append((a,b))
    return out


def poly(raw,n):
    if not isinstance(raw,list) or not 1<=len(raw)<=128:raise ValueError('1..128 terms required')
    out={}
    for term in raw:
        if not isinstance(term,dict) or set(term)!= {'c','powers'}:raise ValueError('each term needs c and powers')
        e=term['powers'];c=q(term['c'])
        if not isinstance(e,list) or len(e)!=n or any(type(k)!=int or not 0<=k<=8 for k in e) or sum(e)>8:raise ValueError('invalid powers; total degree <=8')
        e=tuple(e);out[e]=out.get(e,F(0))+c
    return {e:c for e,c in out.items() if c}


def deriv(p,i):
    out={}
    for e,c in p.items():
        if e[i]:out[e[:i]+(e[i]-1,)+e[i+1:]]=c*e[i]
    return out


def enclosure(p,B):
    vals=[]
    for e,c in p.items():
        v=(c,c)
        for a,k in zip(B,e):v=mul(v,power(a,k))
        vals.append(v)
    return total(vals)


def mid(B):return [(a+b)/2 for a,b in B]
def point(p,x):return enclosure(p,[(v,v) for v in x])[0]
def inter(A,B):
    r=[(max(a,c),min(b,d)) for (a,b),(c,d) in zip(A,B)];return r if all(a<=b for a,b in r) else None
def subset(A,B):return all(c<=a<=b<=d for (a,b),(c,d) in zip(A,B))


def getC(d,ps,B):
    n=len(B)
    if 'preconditioner' in d:
        raw=d['preconditioner']
        if not isinstance(raw,list) or len(raw)!=n or any(not isinstance(r,list) or len(r)!=n for r in raw):raise ValueError('preconditioner shape mismatch')
        C=s.Matrix([[q(v) for v in r] for r in raw])
    else:
        c=mid(B);J=s.Matrix([[point(deriv(p,j),c) for j in range(n)] for p in ps]);
        if J.det()==0:return None
        C=J.inv()
    if C.det()==0:raise ValueError('preconditioner must be invertible')
    return [[F(int(v.p),int(v.q)) for v in r] for r in C.tolist()]


def image(ps,C,B):
    n=len(B);c=mid(B);f=[point(p,c) for p in ps];J=[[enclosure(deriv(p,j),B) for j in range(n)] for p in ps]
    # Matrix interval for I-C*J, with exact rational endpoints.
    H=[[add((F(i==j),F(i==j)),total([scale(-C[i][k],J[k][j]) for k in range(n)])) for j in range(n)] for i in range(n)]
    gamma=max(sum(max(abs(a),abs(b)) for a,b in r) for r in H)
    delta=[(a-v,b-v) for (a,b),v in zip(B,c)]
    Y=[]
    for i in range(n):
        v=c[i]-sum(C[i][j]*f[j] for j in range(n));Y.append(add((v,v),total([mul(h,e) for h,e in zip(H[i],delta)])))
    return Y,gamma,H


def root(d,B):
    n=len(B);raw=d['polynomials']
    if not isinstance(raw,list) or len(raw)!=n:raise ValueError('square system required')
    ps=[poly(p,n) for p in raw];Fbox=[enclosure(p,B) for p in ps]
    for i,(a,b) in enumerate(Fbox):
        if not a<=0<=b:return {'status':'NO_ROOT','component':i,'component_interval':(a,b),'scope':'natural interval exclusion on original box'}
    C=getC(d,ps,B)
    if C is None:return {'status':'INCONCLUSIVE','reason':'singular midpoint Jacobian; supply invertible preconditioner or subdivide'}
    Y,gamma,H=image(ps,C,B);I=inter(B,Y);result={'original_box':B,'image_enclosure':Y,'contraction_bound':gamma,'derivative_enclosure':H,'preconditioner':C}
    if I is None:return dict(result,status='NO_ROOT',scope='every zero would be a fixed point in both box and image')
    if not (gamma<1 and subset(Y,B)):
        return dict(result,status='INCONCLUSIVE',possible_root_box=I,scope='no existence or uniqueness claim; every original-box root lies in intersection')
    refinements=d.get('refinements',2)
    if type(refinements)!=int or not 0<=refinements<=4:raise ValueError('refinements must be 0..4')
    for _ in range(refinements):
        Z,_,_=image(ps,C,I);I=inter(I,Z)
        if I is None:raise ArithmeticError('unexpected empty refinement of certified root')
    return dict(result,status='UNIQUE_ROOT_CERTIFIED',root_box=I,scope='exact rational contraction and self-map on original closed box; refinements preserve root')


def range_bound(d,B):
    p=poly(d['polynomial'],len(B));cap=d.get('max_boxes',64)
    if type(cap)!=int or not 1<=cap<=256:raise ValueError('max_boxes must be 1..256')
    leaves=[(B,enclosure(p,B))];x=mid(B);v=point(p,x);low=high=v;xl=xh=x
    for _ in range(cap-1):
        # Split the leaf with widest enclosure, then widest physical coordinate.
        i=max(range(len(leaves)),key=lambda j:leaves[j][1][1]-leaves[j][1][0]);X,_=leaves[i]
        k=max(range(len(X)),key=lambda j:X[j][1]-X[j][0]);a,b=X[k]
        if a==b:break
        leaves.pop(i);c=(a+b)/2
        for z in [(a,c),(c,b)]:
            Y=X[:k]+[z]+X[k+1:];leaves.append((Y,enclosure(p,Y)))
            y=mid(Y);v=point(p,y)
            if v<low:low,xl=v,y
            if v>high:high,xh=v,y
    # Corners of original box supply additional exact feasible points.
    for x in itertools.product(*B):
        v=point(p,x)
        if v<low:low,xl=v,list(x)
        if v>high:high,xh=v,list(x)
    a=min(r[0] for _,r in leaves);b=max(r[1] for _,r in leaves)
    assert a<=low<=high<=b
    return {'status':'CERTIFIED_RANGE_ENCLOSURE','outer_range':(a,b),'attained_inner_range':(low,high),'min_witness':xl,'max_witness':xh,'exact_extrema':a==low and b==high,'leaf_count':len(leaves),'leaves':[{'box':X,'enclosure':Y} for X,Y in leaves],'scope':'continuous polynomial on original box; outer extrema are bounds, sampled witnesses are attained'}


def solve(d):
    if not isinstance(d,dict):raise ValueError('expected object')
    mode=d.get('mode')
    if mode=='root':required={'mode','box','polynomials'};optional={'preconditioner','refinements'}
    elif mode=='range':required={'mode','box','polynomial'};optional={'max_boxes'}
    else:raise ValueError('unknown mode')
    if not required<=set(d)<=required|optional:
        raise ValueError('missing or unsupported fields for polynomial box certificate')
    B=parse_box(d['box']);return {'root':root,'range':range_bound}[mode](d,B)

def unique(pairs):
    d={}
    for k,v in pairs:
        if k in d:raise ValueError('duplicate JSON key: '+k)
        d[k]=v
    return d

if __name__=='__main__':
    try:
        if len(sys.argv)>2:raise ValueError('one JSON path or stdin expected')
        if len(sys.argv)==2:
            with Path(sys.argv[1]).open('rb') as fh:raw=fh.read(1000001)
        else:raw=sys.stdin.buffer.read(1000001)
        if len(raw)>1000000:raise ValueError('input too large')
        print(json.dumps(solve(json.loads(raw,object_pairs_hook=unique)),default=str,indent=2))
    except (ValueError,KeyError,TypeError,IndexError,ZeroDivisionError,OSError,UnicodeError,RecursionError,OverflowError) as e:
        print(json.dumps({'status':'INVALID_INPUT','reason':str(e)}));sys.exit(2)
