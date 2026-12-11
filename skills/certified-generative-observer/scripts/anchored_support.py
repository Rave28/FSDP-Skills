"""Exact finite zero-moment support certificates; no claim of grammar completeness."""
import argparse
import hashlib
import json
from fractions import Fraction as F
from itertools import combinations as choose
from pathlib import Path


def rat(x):
    if type(x) not in (int, str, F):
        raise ValueError('use exact rational strings or integers')
    try:
        return F(x)
    except (ValueError, ZeroDivisionError, TypeError) as e:
        raise ValueError('invalid rational') from e


def vec(xs, n):
    if not isinstance(xs, (list, tuple)) or len(xs) != n:
        raise ValueError('wrong vector size')
    return tuple(map(rat, xs))


def dot(a, b):
    return sum((x*y for x,y in zip(a,b)), F(0))


def admit(m):
    if not isinstance(m, dict) or set(m) != {'domain_id','states','zero_moments','witness'}:
        raise ValueError('complete finite model required')
    d, s, rows = m['domain_id'], m['states'], m['zero_moments']
    if not isinstance(d,str) or not d or not isinstance(s,list) or not 1 <= len(s) <= 2048:
        raise ValueError('nonempty finite domain required')
    if any(not isinstance(x,str) or not x for x in s) or len(set(s)) != len(s):
        raise ValueError('unique ordered state IDs required')
    if not isinstance(rows,list) or len(rows)>32:
        raise ValueError('at most 32 exact zero-moment rows')
    rows = tuple(vec(r,len(s)) for r in rows)
    w = vec(m['witness'],len(s))
    if min(w)<0 or sum(w)!=1 or any(dot(r,w) for r in rows):
        raise ValueError('nonempty compatible class not established by witness')
    # Pin the mathematical domain and original equations, not a caller-supplied receipt.
    payload = json.dumps([d,s,[[str(x) for x in r] for r in rows]],ensure_ascii=True,separators=(',',':'))
    return s, rows, w, hashlib.sha256(payload.encode()).hexdigest()


def evaluate(rows, a, n):
    return tuple(sum((v*r[i] for v,r in zip(a,rows) if v),F(0)) for i in range(n))


def rules(k, pairs, extra):
    unit = [tuple(F(int(i==j)) for i in range(k)) for j in range(k)]
    yield from unit
    if pairs:
        for i,j in choose(range(k),2):
            for sign in (1,-1):
                yield tuple(x+sign*y for x,y in zip(unit[i],unit[j]))
    yield from extra


def compile_support(model, *, pairs=True, combinations=()):
    s, rows, w, pin = admit(model)
    if type(pairs) is not bool or not isinstance(combinations,(tuple,list)) or len(combinations)>128:
        raise ValueError('invalid grammar')
    extra = tuple(vec(a,len(rows)) for a in combinations)
    n=len(s); k=len(rows); active=list(range(n)); a=[F(0)]*k; c=[F(0)]*n; trace=[]
    while True:
        changed=False
        for rule in rules(k,pairs,extra):
            v=evaluate(rows,rule,n)
            if all(v[i]<=0 for i in active):
                v=tuple(-x for x in v); rule=tuple(-x for x in rule)
            if any(v[i]<0 for i in active):
                continue
            new=[i for i in active if not v[i]]
            if new==active:
                continue
            # Existing positive slack protects every previously removed point.
            ratios=[c[i]/(-v[i]) for i in range(n) if v[i]<0]
            eps=min(ratios)/2 if ratios else F(1)
            a=[x+eps*y for x,y in zip(a,rule)]
            c=[x+eps*y for x,y in zip(c,v)]
            trace.append({'rule':list(map(str,rule)),'epsilon':str(eps),'remaining':len(new)})
            active=new; changed=True
        if not changed:
            break
    result={'model_sha256':pin,'coefficients':list(map(str,a)),
            'support':[s[i] for i in active], 'witness':list(map(str,w)),
            'status':'EXACT_SUPPORT' if all(w[i]>0 for i in active) else 'OUTER_SUPPORT',
            'trace':trace}
    if not verify(model,result):
        raise ArithmeticError('compiled certificate failed independent sign/witness check')
    return result


def verify(model, certificate):
    """Check final certificate directly against original equations, not the derivation trace."""
    try:
        s,rows,_,pin=admit(model)
        if certificate['model_sha256']!=pin:
            return False
        a=vec(certificate['coefficients'],len(rows)); w=vec(certificate['witness'],len(s))
        c=evaluate(rows,a,len(s))
        if min(c)<0 or min(w)<0 or sum(w)!=1 or any(dot(r,w) for r in rows):
            return False
        active=[i for i,x in enumerate(c) if x==0]
        if not active or certificate['support']!=[s[i] for i in active] or any(w[i] for i,x in enumerate(c) if x>0):
            return False
        status='EXACT_SUPPORT' if all(w[i]>0 for i in active) else 'OUTER_SUPPORT'
        return certificate['status']==status
    except (KeyError,TypeError,ValueError,IndexError):
        return False


def linear_solve(rows, rhs, n):
    """One rational solution, free variables zero; None means inconsistent."""
    a=[list(map(F,r))+[F(b)] for r,b in zip(rows,rhs)]; pivots=[]; i=0
    for j in range(n):
        k=next((k for k in range(i,len(a)) if a[k][j]),None)
        if k is None: continue
        a[i],a[k]=a[k],a[i]; v=a[i][j]; a[i]=[x/v for x in a[i]]
        for k in range(len(a)):
            if k!=i and a[k][j]:
                v=a[k][j]; a[k]=[x-v*y for x,y in zip(a[k],a[i])]
        pivots.append(j); i+=1
        if i==len(a): break
    if any(not any(r[:-1]) and r[-1] for r in a): return None
    x=[F(0)]*n
    for i,j in enumerate(pivots): x[j]=a[i][-1]
    return x


def target(model, certificate, values):
    """Constant expectation proof or two original compatible laws; otherwise OPEN."""
    if not verify(model,certificate): raise ValueError('invalid or stale certificate')
    s,rows,_,_=admit(model); t=vec(values,len(s)); active=[i for i,x in enumerate(s) if x in certificate['support']]
    a=[(F(1),)*len(active)]+[tuple(r[i] for i in active) for r in rows]
    b=[t[i] for i in active]
    coef=linear_solve(list(zip(*a)),b,len(a))
    if coef is not None:
        if any(dot(col,coef)!=v for col,v in zip(zip(*a),b)): raise ArithmeticError('bad identity')
        return {'status':'CONSTANT','value':str(coef[0]),'identity_coefficients':list(map(str,coef))}
    # Even a partial outer support can yield a counterexample on the positive witness support.
    w=vec(certificate['witness'],len(s)); pos=[i for i,x in enumerate(w) if x>0]
    a=[(F(1),)*len(pos)]+[tuple(r[i] for i in pos) for r in rows]
    b=[t[i] for i in pos]
    d=linear_solve(a+[b],[0]*len(a)+[1],len(pos))
    if d is None: return {'status':'OPEN'}
    eps=min(w[i]/abs(v) for i,v in zip(pos,d) if v)/2
    lo=list(w); hi=list(w)
    for i,v in zip(pos,d): lo[i]-=eps*v; hi[i]+=eps*v
    if any(min(p)<0 or sum(p)!=1 or any(dot(r,p) for r in rows) for p in (lo,hi)) or not dot(t,lo)<dot(t,hi):
        raise ArithmeticError('bad original witness')
    return {'status':'VARIABLE','laws':[list(map(str,p)) for p in (lo,hi)],'values':[str(dot(t,p)) for p in (lo,hi)]}


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('model',type=Path);p.add_argument('--singles-only',action='store_true');args=p.parse_args()
    def unique(pairs):
        d={}
        for k,v in pairs:
            if k in d: raise ValueError('duplicate JSON key')
            d[k]=v
        return d
    try:
        m=json.loads(args.model.read_text(),object_pairs_hook=unique)
        print(json.dumps(compile_support(m,pairs=not args.singles_only),indent=2))
    except (ValueError,ArithmeticError,TypeError) as e:
        p.error(str(e))

if __name__=='__main__': main()
