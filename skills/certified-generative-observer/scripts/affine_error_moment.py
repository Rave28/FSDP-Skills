"""Exact next raw reading under ONE bounded affine correction, closed decay support.
No general noisy moment solver, no open endpoints, no inferred calibration.
All signs and root comparisons must be decided symbolically; otherwise fail closed.
"""
import json,sys
from math import comb
from functools import cmp_to_key
import sympy as sp
from positive_moment_envelope import exact

H=sp.Symbol('h',real=True)
def simp(x):return sp.simplify(x)
def rat(x):
    a=exact(x);return sp.Rational(a.numerator,a.denominator)
def sg(x):
    x=simp(x)
    if x.is_zero is True:return 0
    if x.is_positive is True:return 1
    if x.is_negative is True:return -1
    raise ArithmeticError('unresolved exact sign: '+str(x))
def cmp(a,b):return sg(a-b)
def ordered(seq):
    out=[]
    for x in sorted(seq,key=cmp_to_key(cmp)):
        if not out or cmp(out[-1],x):out.append(x)
    return out

def roots(p):
    a=sp.Poly(sp.expand(p),H)
    if a.is_zero or a.degree()==0:return []
    if a.degree()>2:raise ArithmeticError('unexpected degree')
    return a.real_roots(radicals=True)

def interval_set(pred,lo,hi):
    points=ordered([lo,hi]+[r for p in pred for r in roots(p) if sg(r-lo)>=0 and sg(hi-r)>=0])
    valid=lambda t:all(sg(p.subs(H,t))>=0 for p in pred)
    intervals=[]
    for t in points:
        if valid(t):intervals.append((t,t))
    for a,b in zip(points,points[1:]):
        if valid((a+b)/2):
            if not (valid(a) and valid(b)):raise ArithmeticError('closed feasible set violated')
            intervals.append((a,b))
    out=[]
    for a,b in sorted(intervals,key=cmp_to_key(lambda p,q:cmp(p[0],q[0]))):
        if out and sg(a-out[-1][1])<=0:
            if sg(b-out[-1][1])>0:out[-1]=(out[-1][0],b)
        else:out.append((a,b))
    return out

def profile(s,l,u,side):
    a,b,c=s;mu=simp(b/a);v=simp(c/a-mu**2)
    if sg(v)==0:return [(mu,a)]
    if side=='lo':
        t=simp(mu+v/(mu-l));return [(l,simp(a*(t-mu)/(t-l))),(t,simp(a*(mu-l)/(t-l)))]
    r=simp(mu-v/(u-mu));return [(r,simp(a*(u-mu)/(u-r))),(u,simp(a*(mu-r)/(u-r)))]

def moment(nodes,k):return simp(sum(w*q**k for q,w in nodes))
def lift(raw,nodes,m):
    amplitudes=[(q,simp(w/(1-q)**m)) for q,w in nodes]
    residual=[simp(raw[i]-moment(amplitudes,i)) for i in range(m)]
    coeff=[simp(sum((-1)**(j-i)*comb(j,i)*residual[i] for i in range(j+1))) for j in range(m)]
    pred=lambda i:simp(sum(comb(i,j)*c for j,c in enumerate(coeff) if j<=i)+moment(amplitudes,i))
    for i,v in enumerate(raw):
        if sg(pred(i)-v):raise ArithmeticError('raw lift failed')
    return {'polynomial_newton':list(map(str,coeff)),'components':[[str(q),str(w)] for q,w in amplitudes]},pred

def solve(data):
    required={'order','readings','correction_coefficients','support','h_interval'}
    if type(data)!=dict or set(data)!=required:raise ValueError('exact schema; no open or multidimensional errors')
    m=data['order']
    if type(m)!=int or not 0<=m<=16:raise ValueError('order 0..16')
    for k,n in [('readings',m+3),('correction_coefficients',m+3),('support',2),('h_interval',2)]:
        if type(data[k])!=list or len(data[k])!=n:raise ValueError(k+' length')
    z=list(map(rat,data['readings']));p=list(map(rat,data['correction_coefficients']));l,u=map(rat,data['support']);hl,hu=map(rat,data['h_interval'])
    if not 0<l<u<1 or hl>hu:raise ValueError('closed support strictly inside (0,1), ordered h interval')
    y=[a+b*H for a,b in zip(z,p)];a,b,c=[sp.expand(sum((-1)**j*comb(m,j)*y[i+j] for j in range(m+1))) for i in range(3)]
    if any(sg(a.subs(H,t))<=0 for t in (hl,hu)):raise ValueError('require strictly positive transformed mass throughout declared h interval')
    predicates=[b-l*a,u*a-b,a*c-b*b,(l+u)*b-l*u*a-c]
    feasible=interval_set(predicates,hl,hu)
    result={'scope':'one bounded affine correction; closed interior support; exact next raw reading only','moments_in_h':[str(a),str(b),str(c)],'feasible_h':[[str(x),str(y)] for x,y in feasible]}
    if not feasible:return dict(result,status='INCONSISTENT')
    if len(feasible)!=1:raise ArithmeticError('convex moment preimage must be connected')
    left,right=feasible[0];tail=sum((-1)**j*comb(m,j)*y[3+j] for j in range(m))
    lower=sp.cancel(l*c+(c-l*b)**2/(b-l*a)) if sp.expand(b-l*a)!=0 else l**3*a
    upper=sp.cancel(u*c-(u*b-c)**2/(u*a-b)) if sp.expand(u*a-b)!=0 else u**3*a
    for name,side in [('lower','hi' if m%2 else 'lo'),('upper','lo' if m%2 else 'hi')]:
        obj=sp.cancel((-1)**m*((lower if side=='lo' else upper)-tail))
        pnum=sp.cancel(sp.diff(obj,H)).as_numer_denom()[0]
        cand=ordered([left,right]+[r for r in roots(pnum) if sg(r-left)>=0 and sg(right-r)>=0])
        records=[]
        for h in cand:
            s=tuple(simp(v.subs(H,h)) for v in (a,b,c));nodes=profile(s,l,u,side)
            nodes=[(q,w) for q,w in nodes if sg(w)!=0]
            if any(sg(q-l)<0 or sg(u-q)<0 or sg(w)<=0 for q,w in nodes):raise ArithmeticError('inadmissible profile')
            if any(sg(moment(nodes,i)-s[i]) for i in range(3)):raise ArithmeticError('moment lift failed')
            target=simp((-1)**m*(moment(nodes,3)-sp.sympify(tail).subs(H,h)))
            # At regular points check exact rational objective; use moment expression at singular endpoints.
            den=obj.as_numer_denom()[1]
            if sg(den.subs(H,h)) and sg(obj.subs(H,h)-target):raise ArithmeticError('objective/profile mismatch')
            records.append((target,h,nodes))
        best=records[0]
        for r in records[1:]:
            if sg(r[0]-best[0])*(-1 if name=='lower' else 1)>0:best=r
        target,h,nodes=best;raw=[simp(v.subs(H,h)) for v in y];model,pred=lift(raw,nodes,m)
        if sg(pred(m+3)-target):raise ArithmeticError('target lift failed')
        result[name]={'value':str(target),'h':str(h),'corrected_readings':list(map(str,raw)),'attained':True,'model':model,'candidate_values':[[str(hh),str(v)] for v,hh,n in records]}
    return dict(result,status='COMPATIBLE_CLOSED')

if __name__=='__main__':
    if len(sys.argv)!=2:raise SystemExit('Usage: affine_error_moment.py INPUT.json')
    try:
        with open(sys.argv[1],encoding='utf-8') as f:r=solve(json.load(f))
        print(json.dumps(r,indent=2,sort_keys=True))
    except (ValueError,TypeError,KeyError,ArithmeticError) as e:raise SystemExit('UNRESOLVED_OR_INVALID: '+str(e))
