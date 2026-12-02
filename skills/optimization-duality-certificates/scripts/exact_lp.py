#!/usr/bin/env python3
"""Exact small bounded rational linear programs and independent certificate checking."""
import itertools,json,sys,re,math
from fractions import Fraction
from pathlib import Path
import sympy as s


def q(v):
    if isinstance(v,bool) or not isinstance(v,(int,str)) or not re.fullmatch(r'-?[0-9]{1,18}(?:/[0-9]{1,18}|\.[0-9]{1,18})?',str(v)):raise ValueError('use bounded integer or rational string')
    f=Fraction(v);return s.Rational(f.numerator,f.denominator)


def vector(raw,n,certificate=False):
    if not isinstance(raw,list) or len(raw)!=n:raise ValueError('vector shape mismatch')
    if not certificate:return s.Matrix([q(x) for x in raw])
    # Exact derived determinants may have more digits than the admitted input coefficients.
    vals=[]
    for x in raw:
        if isinstance(x,bool) or not isinstance(x,(int,str)) or not re.fullmatch(r'-?[0-9]{1,1024}(?:/[0-9]{1,1024})?',str(x)):
            raise ValueError('certificate requires bounded exact integer or fraction')
        f=Fraction(x);vals.append(s.Rational(f.numerator,f.denominator))
    return s.Matrix(vals)


def model(d):
    bounds=d['bounds']
    if not isinstance(bounds,list) or not 1<=len(bounds)<=4:raise ValueError('1..4 bounded variables required')
    n=len(bounds);cs=d['objective'];c=vector(cs,n);sense=d.get('sense','max')
    if sense not in ('min','max'):raise ValueError('sense must be min or max')
    sign=1 if sense=='max' else -1
    rows=[];rhs=[];labels=[]
    for i,pair in enumerate(bounds):
        if not isinstance(pair,list) or len(pair)!=2:raise ValueError('bound pair required')
        lo,hi=map(q,pair)
        if lo>hi:raise ValueError('reversed variable bounds')
        row=[s.S(0)]*n;row[i]=s.S(1);rows.append(row);rhs.append(hi);labels.append(f'upper:{i}')
        rows.append([-v for v in row]);rhs.append(-lo);labels.append(f'lower:{i}')
    raw=d.get('constraints',[])
    if not isinstance(raw,list) or len(raw)+2*n>24:raise ValueError('at most 24 total inequalities')
    for i,r in enumerate(raw):
        if not isinstance(r,dict) or set(r)!= {'a','b'}:raise ValueError('constraint requires a,b')
        rows.append(list(vector(r['a'],n)));rhs.append(q(r['b']));labels.append(f'constraint:{i}')
    return s.Matrix(rows),s.Matrix(rhs),sign*c,sign,labels


def le(v):return all(x<=0 for x in v)
def nonneg(v):return all(x>=0 for x in v)


def check(A,b,c,certificate):
    m,n=A.shape;kind=certificate['kind'];y=vector(certificate['multipliers'],m,certificate=True)
    if not nonneg(y):return False,'negative multiplier'
    if kind=='infeasible':
        return (A.T*y==s.zeros(n,1) and (b.T*y)[0]<0),'Farkas equality and strict contradiction'
    if kind=='optimal':
        x=vector(certificate['x'],n,certificate=True)
        return (le(A*x-b) and A.T*y==c and (c.T*x)[0]==(b.T*y)[0]),'primal feasible, dual feasible, zero gap'
    raise ValueError('unknown certificate kind')


def nonnegative_solution(M,v,indices,max_support):
    # A conic representation has a linearly independent support of size <= rank.
    for k in range(1,min(max_support,len(indices))+1):
        for J in itertools.combinations(indices,k):
            R=M[:,list(J)]
            if R.rank()!=k:continue
            try:x,_=R.gauss_jordan_solve(v)
            except ValueError:continue
            if nonneg(x) and R*x==v:
                full=s.zeros(M.cols,1)
                for i,a in zip(J,x):full[i]=a
                yield full


def exact_solve(A,b,c,sign,labels):
    m,n=A.shape
    if math.comb(m,n)>20000 or sum(math.comb(m,k) for k in range(1,min(m,n+1)+1))>60000:raise ValueError('enumeration cap exceeded')
    best=None;value=None;vertices=set();attempts=0
    for I in itertools.combinations(range(m),n):
        attempts+=1;B=A[list(I),:]
        if B.det()==0:continue
        x=B.inv()*b[list(I),:]
        if le(A*x-b):
            vertices.add(tuple(x));v=(c.T*x)[0]
            if value is None or v>value:best=x;value=v
    if best is None:
        # Search normalized Farkas certificates. Normalization makes a compact simplex slice.
        M=A.T.col_join(s.ones(1,m));target=s.zeros(n,1).col_join(s.ones(1,1))
        for y in nonnegative_solution(M,target,range(m),n+1):
            if (b.T*y)[0]<0:
                cert={'kind':'infeasible','multipliers':[str(z) for z in y]}
                ok,_=check(A,b,c,cert);assert ok
                return {'status':'INFEASIBLE_CERTIFIED','certificate':cert,'contradiction':str((b.T*y)[0]),'row_order':labels,'active_sets_checked':attempts}
        raise ArithmeticError('bounded polytope vertex exhaustion without Farkas witness')
    active=[i for i,v in enumerate(A*best-b) if v==0]
    ys=[s.zeros(m,1)] if c==s.zeros(n,1) else nonnegative_solution(A.T,c,active,n)
    for y in ys:
        cert={'kind':'optimal','x':[str(z) for z in best],'multipliers':[str(z) for z in y]}
        ok,_=check(A,b,c,cert)
        if ok:return {'status':'OPTIMAL_CERTIFIED','value':str(sign*value),'certificate':cert,'row_order':labels,'active_sets_checked':attempts,'distinct_vertices':len(vertices),'scope':'original bounded continuous rational LP; multiplier certificate is for signed maximization objective'}
    raise ArithmeticError('optimum candidate found without dual certificate')


def solve(d):
    if not isinstance(d,dict):raise ValueError('expected object')
    mode=d.get('mode','solve')
    if mode not in ('solve','verify'):raise ValueError('unknown mode')
    required={'bounds','objective'} | ({'certificate'} if mode=='verify' else set())
    if not required<=set(d)<=required|{'mode','sense','constraints'}:
        raise ValueError('missing or unsupported LP model fields; only bounded continuous LPs are supported')
    A,b,c,sign,labels=model(d)
    if mode=='verify':
        ok,meaning=check(A,b,c,d['certificate']);return {'status':'CERTIFICATE_VALID' if ok else 'CERTIFICATE_REJECTED','check':meaning,'row_order':labels}
    if mode=='solve':return exact_solve(A,b,c,sign,labels)
    raise ValueError('unknown mode')


def unique(pairs):
    out={}
    for k,v in pairs:
        if k in out:raise ValueError('duplicate JSON key')
        out[k]=v
    return out

if __name__=='__main__':
    try:
        if len(sys.argv)>2:raise ValueError('one JSON path or stdin expected')
        if len(sys.argv)==2:
            with Path(sys.argv[1]).open('rb') as f:raw=f.read(1000001)
        else:raw=sys.stdin.buffer.read(1000001)
        if len(raw)>1000000:raise ValueError('input too large')
        print(json.dumps(solve(json.loads(raw,object_pairs_hook=unique)),indent=2))
    except (ValueError,TypeError,KeyError,IndexError,ZeroDivisionError,OSError,OverflowError,RecursionError) as e:
        print(json.dumps({'status':'INVALID_INPUT','reason':str(e)}));sys.exit(2)
