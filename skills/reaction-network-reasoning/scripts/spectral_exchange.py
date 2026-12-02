#!/usr/bin/env python3
"""Finite reversible-exchange moment certificates; exact rational enclosures."""
from fractions import Fraction as F
import json
import sys


def log_interval(z):
    """Enclose -ln(z), 0<z<=1, via scaled positive atanh series."""
    z=F(z)
    if not 0<z<=1: raise ValueError('log argument outside (0,1]')
    k=0
    while z<F(1,2): z*=2; k+=1
    def small(x):
        r=(1-x)/(1+x); n=32
        l=2*sum(r**(2*j+1)/(2*j+1) for j in range(n))
        u=l+2*r**(2*n+1)/((2*n+1)*(1-r*r))
        return F(l),F(u)
    l,h=small(z); l2,h2=small(F(1,2))
    return l+k*l2,h+k*h2


def moment_nodes(a,m,q):
    """Endpoint principal representations of first and second moments."""
    a,m,q=map(F,(a,m,q))
    if not (0<a<1 and a<=m<=1 and m*m<=q<=(1+a)*m-a):
        raise ValueError('incompatible moments on [a,1]')
    if q==m*m: return [(m,F(1))],[(m,F(1))]
    l=(m-q)/(1-m); u=(q-a*m)/(m-a)
    wl=(1-m)/(1-l); wa=(u-m)/(u-a)
    return [(l,wl),(F(1),1-wl)],[(a,wa),(u,1-wa)]


def add(*xs): return sum(x[0] for x in xs),sum(x[1] for x in xs)
def scale(c,x): return (c*x[0],c*x[1]) if c>=0 else (c*x[1],c*x[0])
def exact(x): return F(x),F(x)


def eval_f(z,T,kind,k=0):
    z,T,k=F(z),F(T),F(k)
    if T<=0 or kind not in ('point','window'): raise ValueError('invalid T/kind')
    l,h=log_interval(z)
    if kind=='point': return (l/T,h/T),exact(-1/(T*z))
    if not 0<=k<=F(11,6)/T: raise ValueError('mass coefficient outside proved range')
    if z==1: return exact(-k),exact(-1/T+k/2)
    # f=L^2/[T(1-z)], f'=(L^2-2L(1-z)/z)/[T(1-z)^2]
    sq=(l*l,h*h)
    H=scale(1/(1-z),(l,h)); Hp=scale(1/(1-z)**2,add((l,h),exact(-(1-z)/z)))
    return add(scale(1/(T*(1-z)),sq),scale(-k,H)),add(scale(1/(T*(1-z)**2),add(sq,scale(-2*(1-z)/z,(l,h)))),scale(-k,Hp))


def bounds(a,m0,m1,m2,T,kind):
    """Sharp spectral moment bounds (window: tilted measure, no extra mass constraint)."""
    m0,m1,m2,T=map(F,(m0,m1,m2,T))
    if m0<=0 or T<=0: raise ValueError('nonpositive mass/time')
    lo,hi=moment_nodes(a,m1/m0,m2/m0)
    return (m0*sum(w*eval_f(z,T,kind)[0][0] for z,w in lo),
            m0*sum(w*eval_f(z,T,kind)[0][1] for z,w in hi))


def _hermite(d,e,T,kind,upper,k=0):
    fd,fp=eval_f(d,T,kind,k); fe,_=eval_f(e,T,kind,k)
    A=scale(1/(e-d)**2,add(fe,scale(-1,fd),scale(-(e-d),fp)))
    coeff=[add(fd,scale(-d,fp),scale(d*d,A)),add(fp,scale(-2*d,A)),A]
    # Coefficientwise outward rounding preserves inequality for nonnegative z.
    den=10**20
    return tuple(F(-((-c[1]*den)//1),den) if upper else F((c[0]*den)//1,den) for c in coeff)


def certificate(a,m,q,T,kind,k=0):
    """Global quadratic lower/upper certificates from feasible nominal moments."""
    a,m,q,T=map(F,(a,m,q,T))
    lo,hi=moment_nodes(a,m,q)
    d=lo[0][0]; u=hi[-1][0]
    # At endpoint-only moments use an interior anchor; validity survives, tightness need not.
    if d==1: d=(1+a)/2
    if u==a: u=(1+a)/2
    return _hermite(d,F(1),T,kind,False,k),_hermite(u,a,T,kind,True,k)


def window_correct(means,ends,tau,T):
    """First-order calibrated sensor integrated over three contiguous windows."""
    means,ends=list(map(F,means)),list(map(F,ends)); tau,T=F(tau),F(T)
    if len(means)!=3 or len(ends)!=4 or tau<0 or T<=0: raise ValueError('invalid windows')
    return [m+tau/T*(ends[i+1]-ends[i]) for i,m in enumerate(means)]


def propagate(coeff,y,eps,offset=0,tau_over_T=0,endpoint_eps=None):
    """Exact shared-box bounds for polynomial contrast on corrected records."""
    c,y,e=list(map(F,coeff)),list(map(F,y)),list(map(F,eps))
    offset,r=F(offset),F(tau_over_T)
    if not len(c)==len(y)==len(e)==3 or min(e+[offset,r])<0: raise ValueError('invalid bounds')
    v=sum(x*z for x,z in zip(c,y)); rad=sum(abs(x)*z for x,z in zip(c,e))+abs(sum(c))*offset
    if endpoint_eps is not None:
        ee=list(map(F,endpoint_eps))
        if len(ee)!=4 or min(ee)<0: raise ValueError('invalid endpoint errors')
        ce=(-c[0],c[0]-c[1],c[1]-c[2],c[2])
        rad+=r*sum(abs(x)*z for x,z in zip(ce,ee))
    elif r: raise ValueError('endpoint error budget required')
    return v-rad,v+rad


def outward(v,upper,places=12):
    d=10**places; n=-((-v*d)//1) if upper else (v*d)//1
    return str(F(n,d))


def solve(obj):
    a,T=F(obj['z_min']),F(obj['T']); kind=obj['kind']
    y=list(map(F,obj['moments'])); eps=list(map(F,obj.get('errors',['0']*3)))
    ratio=F(0); ee=None
    if 'sensor' in obj:
        if kind!='window': raise ValueError('sensor correction is for contiguous windows only')
        s=obj['sensor']; tau=F(s['tau']); ratio=tau/T; ee=s['endpoint_errors']
        y=window_correct(y,s['endpoints'],tau,T)
    if len(y)!=3 or y[0]<=0: raise ValueError('positive zeroth moment required')
    if 'anchor' in obj: m,q=map(F,obj['anchor'])
    else: m,q=y[1]/y[0],y[2]/y[0]
    pl,pu=certificate(a,m,q,T,kind)
    off=obj.get('shared_offset_error','0')
    lo=propagate(pl,y,eps,off,ratio,ee)[0]; hi=propagate(pu,y,eps,off,ratio,ee)[1]
    used_mass=False
    if 'initial_mass' in obj:
        if kind!='window': raise ValueError('initial mass refinement is for windows')
        c0=F(obj['initial_mass']); ec=F(obj.get('initial_mass_error','0')); k=F(11,6)/T
        if ec<0 or c0-ec<=0: raise ValueError('initial mass must be separated from zero')
        ml,mu=certificate(a,m,q,T,kind,k)
        lo2=propagate(ml,y,eps,off,ratio,ee)[0]+k*(c0-ec)
        hi2=propagate(mu,y,eps,off,ratio,ee)[1]+k*(c0+ec)
        lo,hi=max(lo,lo2),min(hi,hi2)
        used_mass=True
    # No complete noisy-moment feasibility claim. Inverted enclosure means inconsistency with premises.
    lo=max(F(0),lo)
    return {'kind':kind,'scope':'spectral outer enclosure; noisy full-record compatibility not certified; no claim of sharpness with extra mass data',
            'used_mass_reference':used_mass,
            'status':'INCONSISTENT_BOUNDS' if lo>hi else 'OUTER_ENCLOSURE',
            'lower':outward(lo,False),'upper':outward(hi,True),
            'lower_approx':float(lo),'upper_approx':float(hi),
            'lower_polynomial':list(map(str,pl)),'upper_polynomial':list(map(str,pu)),
            **({'mass_coefficient':str(k),'mass_lower_polynomial':list(map(str,ml)),'mass_upper_polynomial':list(map(str,mu))} if used_mass else {})}

if __name__=='__main__':
    try:
        with open(sys.argv[1]) as f: obj=json.load(f,parse_float=str)
        print(json.dumps(solve(obj),indent=2))
    except (ValueError,ZeroDivisionError,KeyError,IndexError,TypeError) as exc:
        print('INVALID_INPUT:',exc,file=sys.stderr);sys.exit(2)
