#!/usr/bin/env python3
"""Finite-time reciprocal contrast: exact rational polynomial surrogate bounds.
No differentiation of measured traces; error must cover the continuous aperture.
"""
import json, sys, math
from fractions import Fraction as F
from itertools import zip_longest
from pathlib import Path

def rat(x):
    if isinstance(x,bool) or not isinstance(x,(int,str,F)):raise ValueError('exact rational required')
    return F(x)

def add(a,b,sign=1):
    return [x+sign*y for x,y in zip_longest(a,b,fillvalue=F(0))]

def mul(a,b):
    c=[F(0)]*(len(a)+len(b)-1)
    for i,x in enumerate(a):
        if x:
            for j,y in enumerate(b):
                if y:c[i+j]+=x*y
    return c

def conv(a,b,T):
    """Causal convolution in physical time, polynomials in t/T."""
    fa=[x*math.factorial(i) for i,x in enumerate(a)]
    fb=[x*math.factorial(i) for i,x in enumerate(b)]
    c=mul(fa,fb)
    return [F(0)]+[T*x/math.factorial(i+1) for i,x in enumerate(c)]

def derivative(a):return [i*a[i] for i in range(1,len(a))] or [F(0)]

def integral(a,l,r):
    return sum((x*(r**(i+1)-l**(i+1))/(i+1) for i,x in enumerate(a)),F(0))

def sup_bound(a):
    """Bernstein convex hull on [0,1]; exact upper bound."""
    n=len(a)-1
    coeff=[a[i]/math.comb(n,i) for i in range(n+1)]
    return max(abs(sum((coeff[j]*math.comb(k,j) for j in range(k+1)),F(0))) for k in range(n+1))

def product(seq):return math.prod(seq,start=F(1))

def convolution_error(traces,T):
    bounds=[sup_bound(p) for p,e in traces]; errors=[e for p,e in traces]
    return T**(len(traces)-1)/math.factorial(len(traces)-1)*(product([m+e for m,e in zip(bounds,errors)])-product(bounds))

def construct(d,T):
    if T<=0:raise ValueError('positive window required')
    w1,w2,v01,v02,v1q,h01q,h02q,h11q,h12q,force=[d[k] for k in ['w1','w2','v01','v02','v1q','h01q','h02q','h11q','h12q','force']]
    if any(e<0 or not p for p,e in d.values()):raise ValueError('bad trace')
    D1=(add(h01q[0],h11q[0],-1),h01q[1]+h11q[1]); D2=(add(h02q[0],h12q[0],-1),h02q[1]+h12q[1])
    X=conv(add(conv(w2[0],v01[0],T),conv(w1[0],v02[0],T),-1),v1q[0],T)
    Y=conv(force[0],add(conv(w2[0],D1[0],T),conv(w1[0],D2[0],T),-1),T)
    ex=convolution_error([w2,v01,v1q],T)+convolution_error([w1,v02,v1q],T)
    ey=convolution_error([force,w2,D1],T)+convolution_error([force,w1,D2],T)
    return X,Y,ex,ey

def cert_moments(X,Y,ex,ey,T,windows):
    if len(windows)!=3 or T<=0 or ex<0 or ey<0:raise ValueError('three windows, nonnegative error, positive T required')
    A=[];b=[];E=[];e=[]
    for l,r in windows:
        if not 0<=l<r<=1:raise ValueError('window outside aperture or empty')
        L=r-l
        z=[-l/L,1/L]; om=[1+l/L,-1/L]
        p=[30*v for v in mul(mul(z,z),mul(om,om))]
        dp=derivative(p);ddp=derivative(dp)
        # normalized time integrals; physical time derivatives on test function
        A.append([integral(mul(X,p),l,r),-integral(mul(X,dp),l,r)/T,integral(mul(X,ddp),l,r)/T**2]);b.append(integral(mul(Y,p),l,r))
        # exact/safe L1 norms: L, 15/4, <24/L for p,p',p''
        E.append([ex*L,ex*F(15,4)/T,ex*24/(L*T**2)]);e.append(ey*L)
    return A,b,E,e

def inverse(A):
    n=len(A); aug=[list(row)+[F(int(i==j)) for j in range(n)] for i,row in enumerate(A)]
    for j in range(n):
        k=next((i for i in range(j,n) if aug[i][j]),None)
        if k is None:raise ZeroDivisionError('singular')
        aug[j],aug[k]=aug[k],aug[j];v=aug[j][j];aug[j]=[x/v for x in aug[j]]
        for i in range(n):
            if i!=j:
                v=aug[i][j];aug[i]=[x-v*y for x,y in zip(aug[i],aug[j])]
    return [r[n:] for r in aug]

def mv(A,b):return [sum((x*y for x,y in zip(row,b)),F(0)) for row in A]
def mm(A,B):return [mv(list(zip(*B)),row) for row in A]

def certify(A,b,E,e,scale):
    if len(A)!=3 or len(b)!=3 or len(E)!=3 or len(e)!=3 or len(scale)!=3 or any(len(r)!=3 for r in A+E) or min(scale)<=0 or min(e+[v for r in E for v in r])<0:raise ValueError('invalid moment system or scale')
    try:I=inverse(A)
    except ZeroDivisionError:return {'status':'UNRESOLVED_RANK'}
    Iabs=[[abs(v) for v in r] for r in I];B=mm(Iabs,E);estimate=mv(I,b)
    rho=max(v/s for v,s in zip(mv(B,scale),scale))
    if rho>=1:return {'status':'UNRESOLVED_PERTURBATION','estimate':estimate,'rho':rho}
    c=mv(Iabs,add(e,mv(E,[abs(v) for v in estimate])))
    radii=mv(inverse([[F(int(i==j))-B[i][j] for j in range(3)] for i in range(3)]),c)
    assert min(radii)>=0
    return {'status':'CONDITIONAL_OUTER','estimate':estimate,'rho':rho,'radii':radii,'intervals':[[v-r,v+r] for v,r in zip(estimate,radii)]}

def run(data):
    T=rat(data['T']);scale=list(map(rat,data['scale']));windows=[tuple(map(rat,w)) for w in data['windows']]
    if data.get('mode')=='moments':
        A=[[rat(v) for v in r] for r in data['A']];b=list(map(rat,data['b']));E=[[rat(v) for v in r] for r in data['E']];e=list(map(rat,data['e']))
        return certify(A,b,E,e,scale)
    if data.get('mode')!='traces':raise ValueError('unsupported mode')
    d={k:(list(map(rat,v['coefficients'])),rat(v['radius'])) for k,v in data['traces'].items()}
    if any(not p or len(p)>241 for p,e in d.values()):raise ValueError('polynomial degree limit 240')
    X,Y,ex,ey=construct(d,T);A,b,E,e=cert_moments(X,Y,ex,ey,T,windows)
    result=certify(A,b,E,e,scale);result.update({'X_error':ex,'Y_error':ey})
    return result

def compact_result(result,places=30):
    """Keep exact arithmetic internally; avoid enormous rational CLI strings.
    Round displayed bounds outward when a result would exceed safe text size.
    """
    def large(x):
        if isinstance(x,F):return max(abs(x.numerator).bit_length(),x.denominator.bit_length())>12000
        if isinstance(x,list):return any(large(v) for v in x)
        if isinstance(x,dict):return any(large(v) for v in x.values())
        return False
    if not large(result):return result
    d=10**places;up=lambda x:F(math.ceil(x*d),d);near=lambda x:F(round(x*d),d)
    out=dict(result);out['output_rounding']='outward bounds; exact internal rational calculation; estimates rounded to nearest'
    if 'estimate' in out:
        original=out['estimate'];out['estimate']=[near(v) for v in original]
        if 'radii' in out:
            out['radii']=[up(r+abs(a-b)) for r,a,b in zip(out['radii'],original,out['estimate'])]
            out['intervals']=[[v-r,v+r] for v,r in zip(out['estimate'],out['radii'])]
    for key in ['rho','X_error','Y_error']:
        if key in out:out[key]=up(out[key])
    return out

def encode(obj):
    if isinstance(obj,F):return str(obj)
    raise TypeError(type(obj).__name__)

if __name__=='__main__':
    try:print(json.dumps(compact_result(run(json.loads(Path(sys.argv[1]).read_text()))),default=encode,indent=2))
    except (ValueError,KeyError,IndexError,TypeError,ZeroDivisionError) as e:
        print(json.dumps({'status':'INVALID_INPUT','reason':str(e)}));sys.exit(2)
