#!/usr/bin/env python3
"""Exact rational finite-state additive path tilt; given positive eigenpair, not an eigensolver."""
import argparse
import json
from fractions import Fraction as F
from pathlib import Path

def require(ok,msg):
    if not ok:raise ValueError(msg)
def rational(x):
    require(type(x) in (int,str),'use exact integer or rational string')
    return F(x)

def compile_model(data):
    require(isinstance(data,dict) and set(data)=={'P','rewards','z','h','lambda'},'invalid model fields')
    n=len(data['P']);require(1<=n<=16 and len(data['h'])==n and len(data['rewards'])==n,'bounded dimensions')
    require(all(len(row)==n for row in data['P']) and all(len(row)==n for row in data['rewards']),'square matrices required')
    P=tuple(tuple(rational(x) for x in row) for row in data['P']);r=tuple(tuple(row) for row in data['rewards'])
    require(all(x>=0 for row in P for x in row) and all(sum(row)==1 for row in P),'not stochastic')
    require(all(type(x) is int and abs(x)<=16 for row in r for x in row),'bounded integer transition rewards required')
    z=rational(data['z']);h=tuple(rational(x) for x in data['h']);lam=rational(data['lambda'])
    require(z>0 and lam>0 and all(x>0 for x in h),'positive eigenpair and tilt required')
    a=tuple(tuple(P[i][j]*z**r[i][j]*h[j] for j in range(n)) for i in range(n))
    require(all(sum(a[i])==lam*h[i] for i in range(n)),'not an eigenpair')
    Q=tuple(tuple(a[i][j]/(lam*h[i]) for j in range(n)) for i in range(n))
    return P,r,z,h,lam,Q

def path(model,start,steps):
    P,r,z,h,lam,Q=model;n=len(P)
    require(type(start) is int and 0<=start<n and isinstance(steps,list) and len(steps)<=128,'invalid bounded path')
    p=q=F(1);i=start;s=0
    for j in steps:
        require(type(j) is int and 0<=j<n,'invalid state')
        p*=P[i][j];q*=Q[i][j];s+=r[i][j];i=j
    L=lam**len(steps)*z**(-s)*h[start]/h[i]
    return {'P':p,'Q':q,'L':L,'reward':s,'endpoint':i,'in_support':p>0}

def distributions(model,start,steps):
    P,r,z,h,lam,Q=model;n=len(P)
    require(type(start) is int and 0<=start<n and type(steps) is int and 0<=steps<=64,'invalid horizon')
    def propagate(kernel):
        counts={(start,0):F(1)}
        for _ in range(steps):
            next_counts={}
            for (i,s),mass in counts.items():
                for j,p in enumerate(kernel[i]):
                    if p:
                        key=(j,s+r[i][j]);next_counts[key]=next_counts.get(key,F(0))+mass*p
            counts=next_counts
        return counts
    direct=propagate(P);tilted=propagate(Q)
    lifted={key:mass*lam**steps*z**(-key[1])*h[start]/h[key[0]] for key,mass in tilted.items()}
    require(direct==lifted and sum(direct.values())==1,'path-law discrepancy')
    omit=sum(mass*lam**steps*z**(-key[1]) for key,mass in tilted.items())
    return {'joint':[[j,s,str(p)] for (j,s),p in sorted(direct.items())],'exact_mass':str(sum(lifted.values())),'omitting_terminal_factor_mass':str(omit),'scope':'exact finite rational model, no estimate of physical or asymptotic performance'}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('model',type=Path);p.add_argument('--start',type=int,default=0);p.add_argument('--steps',type=int,default=1);a=p.parse_args()
    try:
        require(a.model.stat().st_size<=1_000_000,'input too large');m=compile_model(json.loads(a.model.read_text()));out=distributions(m,a.start,a.steps);out['Q']=[[str(x) for x in row] for row in m[-1]];print(json.dumps(out,indent=2));return 0
    except (ValueError,TypeError,KeyError,OSError,ZeroDivisionError,RecursionError) as e:print(json.dumps({'status':'INVALID_INPUT','reason':str(e)}));return 2
if __name__=='__main__':raise SystemExit(main())
