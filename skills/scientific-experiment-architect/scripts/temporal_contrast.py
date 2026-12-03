"""Finite-window design formulas and exact discrete contrast certificates.
Window calculations are floating point, not certified interval arithmetic.
The discrete recurrence is an explicit model, not a continuous sensor solver.
"""
from fractions import Fraction as F
import math
import json
import sys


def rat(x):
    if isinstance(x,bool) or not isinstance(x,(int,str,F)):
        raise ValueError('use integer or rational string for exact certificate')
    try:return F(x)
    except (ValueError,ZeroDivisionError) as exc:raise ValueError('invalid rational') from exc


def ideal_radius(D,S,K,eps,prior=None):
    D,S,K,eps=map(rat,(D,S,K,eps))
    if D<=0 or S<=0 or min(K,eps)<0:raise ValueError('invalid amplitude, slew or error')
    r=K/S+2*eps/D
    if prior is not None:
        prior=rat(prior)
        if prior<0:raise ValueError('negative prior radius')
        r=min(r,prior)
    return r


def _positive(*x):
    if any(isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v) or v<=0 for v in x):
        raise ValueError('expected positive finite numbers')


def _nonnegative(*x):
    if any(isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v) or v<0 for v in x):
        raise ValueError('expected nonnegative finite numbers')


def _primitive(t,tau,order):
    # A(t) (order 2) and its integral B(t) (order 3), zero for t<=0.
    if t<=0:return 0.
    x=t/tau
    if x<.1:
        term=x**order/math.factorial(order);total=term
        for i in range(order+1,order+16):
            term*=-x/i;total+=term
        return tau**(order-1)*total
    if order==2:return t+tau*math.expm1(-x)
    return t*t/2-tau*t-tau*tau*math.expm1(-x)


def _avg(T,W,shift,tau,order=3):
    return (_primitive(T-shift,tau,order)-_primitive(T-W-shift,tau,order))/W


def ramp_gain(T,W,tau,D,S):
    _positive(T,W,tau,D,S)
    if W>T:raise ValueError('aperture extends before onset')
    # Integrate the filtered fastest ramp, saturated at D.
    p=S*(_avg(T,W,0,tau)-_avg(T,W,D/S,tau))
    if not math.isfinite(p) or p<=0:raise ValueError('unresolved or zero floating-point sensitivity')
    return p


def window_bound(T,W,tau,D,S,delay,K0,K1,eps,initial_mismatch=0):
    """Sharp two-reading radius for stated independent bounded initial/rate/read errors.
    y0 measures actual initial sensor state; final y averages [T-W,T].
    """
    _nonnegative(delay,K0,K1,eps,initial_mismatch)
    p=ramp_gain(T,W,tau,D,S)
    a=K0*_avg(T,W,0,tau);b=K1*_avg(T,W,delay,tau)
    c=initial_mismatch*_avg(T,W,0,tau,2)
    r=(a+b+c+2*eps)/p
    if not math.isfinite(r):raise ValueError('nonfinite computed radius')
    return dict(contrast=p,drift_error=a,delayed_error=b,initial_error=c,reading_error=2*eps,radius=r)


def balance_bound(T,tau,D,S,K,eps_avg,eps_end):
    """Two adjacent windows of duration T, centered saturated ramp, known tau.
    No initial equilibration. Bounds refer to true averages and endpoint readings.
    """
    _positive(T,tau,D,S);_nonnegative(K,eps_avg,eps_end)
    p=S*T if T<=D/(2*S) else D-D*D/(4*S*T)
    err=K*T+2*eps_avg+4*tau*eps_end/T
    if not math.isfinite(err/p):raise ValueError('nonfinite computed radius')
    return dict(contrast=p,radius=err/p,drift_error=K*T,average_error=2*eps_avg,endpoint_error=4*tau*eps_end/T)


def finite_certificate(u,rho,increments,errors,weights,witness=None):
    """Exact upper certificate; optional matching centered-record lower witness.
    z_i=rho*z_(i-1)+(1-rho)*(G*u_i+n_i), n_i=n_(i-1)+v_i.
    z0=G*u0+n0, |v_i|<=increments[i-1], |e_i|<=errors[i].
    """
    rho=rat(rho);u=list(map(rat,u));B=list(map(rat,increments));E=list(map(rat,errors));w=list(map(rat,weights));n=len(u)
    if not 0<=rho<1 or n<2 or len(B)!=n-1 or len(E)!=n or len(w)!=n or min(B+E)<0:
        raise ValueError('invalid recurrence or dimensions')
    p=[u[0]];H=[[F(0)]*(n-1)]
    for i in range(1,n):
        p.append(rho*p[-1]+(1-rho)*u[i]);H.append([rho*h+(1-rho)*(j<i) for j,h in enumerate(H[-1])])
    if sum(w)!=0 or sum(a*b for a,b in zip(w,p))!=1:raise ValueError('weights do not cancel offset and normalize target')
    h=[sum(w[i]*H[i][j] for i in range(n)) for j in range(n-1)]
    r=sum(b*abs(x) for b,x in zip(B,h))+sum(e*abs(x) for e,x in zip(E,w))
    pair=min((sum(b*abs(x-y) for b,x,y in zip(B,H[i],H[j]))+E[i]+E[j])/abs(p[i]-p[j]) for i in range(n) for j in range(i+1,n) if p[i]!=p[j])
    certified=False
    if witness is not None:
        if set(witness)!={'offset','increments','errors'}:raise ValueError('invalid witness keys')
        c=rat(witness['offset']);v=list(map(rat,witness['increments']));e=list(map(rat,witness['errors']))
        if len(v)!=n-1 or len(e)!=n or any(abs(x)>b for x,b in zip(v,B)) or any(abs(x)>b for x,b in zip(e,E)):
            raise ValueError('witness exceeds admitted bounds')
        if any(c+sum(a*b for a,b in zip(row,v))+err!=r*pi for row,err,pi in zip(H,e,p)):
            raise ValueError('witness does not reproduce centered record')
        certified=True
    return dict(radius=str(r),best_pair_radius=str(pair),optimality_certified=certified,signal=list(map(str,p)),nuisance_coefficients=list(map(str,h)))


def _unique(pairs):
    d={}
    for k,v in pairs:
        if k in d:raise ValueError('duplicate key')
        d[k]=v
    return d


def main():
    if len(sys.argv)!=2:raise ValueError('usage: temporal_contrast.py EXAMPLE.json')
    with open(sys.argv[1],encoding='utf-8') as f:d=json.load(f,object_pairs_hook=_unique)
    if set(d)!={'mode','parameters'}:raise ValueError('expected mode and parameters')
    mode=d['mode'];p=d['parameters']
    if mode=='window':out=window_bound(**p)
    elif mode=='balance':out=balance_bound(**p)
    elif mode=='certificate':out=finite_certificate(**p)
    else:raise ValueError('unknown mode')
    print(json.dumps(out,indent=2,allow_nan=False))

if __name__=='__main__':
    try:main()
    except (ValueError,TypeError,KeyError,OverflowError,OSError) as exc:
        print(f'error: {exc}',file=sys.stderr);sys.exit(2)
