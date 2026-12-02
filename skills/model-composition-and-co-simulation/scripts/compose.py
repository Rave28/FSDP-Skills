#!/usr/bin/env python3
"""Exact rational teaching helper for specified scalar coupling models.
No FMI execution, device control, unit inference, or field validation.
"""
import argparse
from fractions import Fraction as F
import json
import re
import sys
from pathlib import Path

MAX_BYTES=1024*1024


def require(condition,message):
    if not condition:raise ValueError(message)


def fields(obj,keys):
    require(type(obj) is dict and set(obj)==set(keys.split()),'wrong fields: expected '+keys)


def number(v):
    require(type(v) in (int,str) and len(str(v))<=32,'use integer or rational string')
    require(re.fullmatch(r'-?[0-9]{1,10}(?:/[0-9]{1,7}|\.[0-9]{1,6})?',str(v)) is not None,'invalid rational syntax')
    try:q=F(v)
    except (ValueError,ZeroDivisionError):raise ValueError('invalid finite rational') from None
    require(abs(q.numerator)<=10**10 and q.denominator<=10**6,'rational outside supported bounds')
    return q


def vector(v,n):
    require(type(v) is list and len(v)==n,'incorrect vector length')
    return [number(x) for x in v]


def fmt(x):return str(x)
def fs(v):return [fmt(x) for x in v]


def energy(c,x):return sum((v*v/(2*k) for k,v in zip(c,x)),F(0))


def solve_linear(A,b):
    """Exact elimination, only used on the SPD network matrix."""
    n=len(b);M=[list(row)+[v] for row,v in zip(A,b)]
    for k in range(n):
        j=next((i for i in range(k,n) if M[i][k]),None)
        if j is None:raise ArithmeticError('singular implicit system')
        M[k],M[j]=M[j],M[k];pivot=M[k][k]
        M[k]=[z/pivot for z in M[k]]
        for i in range(k+1,n):
            m=M[i][k]
            if m:M[i]=[u-m*v for u,v in zip(M[i],M[k])]
    x=[F(0)]*n
    for i in reversed(range(n)):x[i]=M[i][-1]-sum(M[i][j]*x[j] for j in range(i+1,n))
    return x


def network(d):
    fields(d,'mode capacities stocks edges step method')
    require(type(d['capacities']) is list and 1<=len(d['capacities'])<=16,'1..16 capacities required')
    n=len(d['capacities']);c=vector(d['capacities'],n);x=vector(d['stocks'],n);h=number(d['step'])
    require(all(z>0 for z in c) and all(z>=0 for z in x) and h>0,'positive capacities/step and nonnegative initial stocks required')
    method=d['method'];require(method in ('explicit','implicit','edge-split','parallel-limited'),'unknown network method')
    require(type(d['edges']) is list and len(d['edges'])<=120,'at most 120 edges')
    edges=[];seen=set();degree=[F(0)]*n
    for e in d['edges']:
        fields(e,'from to g');i,j=e['from'],e['to'];g=number(e['g'])
        require(type(i) is int and type(j) is int and 0<=i<n and 0<=j<n and i!=j,'invalid edge endpoint')
        require(g>=0,'negative conductance');key=tuple(sorted((i,j)));require(key not in seen,'duplicate undirected edge; aggregate explicitly');seen.add(key)
        edges.append((i,j,g));degree[i]+=g;degree[j]+=g
    p=[v/k for v,k in zip(x,c)];implicit_residual=None;edge_residuals=[];unlimited=None;scale=None
    if method=='implicit':
        A=[[c[i] if i==j else F(0) for j in range(n)] for i in range(n)]
        for i,j,g in edges:
            A[i][i]+=h*g;A[j][j]+=h*g;A[i][j]-=h*g;A[j][i]-=h*g
        pn=solve_linear(A,x);xn=[k*v for k,v in zip(c,pn)];q=[h*g*(pn[i]-pn[j]) for i,j,g in edges]
        implicit_residual=energy(c,xn)-energy(c,x)+h*sum(g*(pn[i]-pn[j])**2 for i,j,g in edges)+sum((u-v)**2/(2*k) for k,u,v in zip(c,xn,x))
    elif method=='parallel-limited':
        unlimited=[h*g*(p[i]-p[j])/(1+h*g*(1/c[i]+1/c[j])) for i,j,g in edges]
        delta=[F(0)]*n
        for (i,j,g),v in zip(edges,unlimited):delta[i]-=v;delta[j]+=v
        A=sum(u*v for u,v in zip(p,delta));B=sum(v*v/k for v,k in zip(delta,c))
        require(A<=0,'unexpected uphill proposal aggregate')
        limits=[F(1)]+[u/(-v) for u,v in zip(x,delta) if v<0]
        if B>0:limits.append(-2*A/B)
        scale=min(limits);q=[scale*v for v in unlimited];xn=[u+scale*v for u,v in zip(x,delta)]
    else:
        xn=x[:];q=[]
        for i,j,g in edges:
            if method=='explicit':amount=h*g*(p[i]-p[j])
            else:
                before=energy([c[i],c[j]],[xn[i],xn[j]])
                diff=xn[i]/c[i]-xn[j]/c[j];s=1/c[i]+1/c[j]
                amount=h*g*diff/(1+h*g*s)
            xn[i]-=amount;xn[j]+=amount;q.append(amount)
            if method=='edge-split':
                after=energy([c[i],c[j]],[xn[i],xn[j]])
                dn=xn[i]/c[i]-xn[j]/c[j]
                edge_residuals.append(after-before+h*g*dn**2+s*amount**2/2)
    balance=[u-v for u,v in zip(xn,x)]
    for (i,j,g),amount in zip(edges,q):balance[i]+=amount;balance[j]-=amount
    e0,e1=energy(c,x),energy(c,xn)
    limit=min((k/dg for k,dg in zip(c,degree) if dg>0),default=None)
    return {'status':'EXACT_DISCRETE_MODEL_RESULT','method':method,'stocks_after':fs(xn),'potentials_after':fs([v/k for v,k in zip(xn,c)]),'transfers':fs(q),'unlimited_transfers':None if unlimited is None else fs(unlimited),'transfer_scale':None if scale is None else fmt(scale),'mass_residual':fmt(sum(xn)-sum(x)),'balance_residual':fs(balance),'nonnegative_after':all(v>=0 for v in xn),'energy_before':fmt(e0),'energy_after':fmt(e1),'energy_change':fmt(e1-e0),'implicit_energy_identity_residual':None if implicit_residual is None else fmt(implicit_residual),'edge_energy_identity_residuals':fs(edge_residuals),'explicit_step_limit':None if limit is None else fmt(limit),'uniform_explicit_positivity':limit is None or h<=limit,'scope':'closed linear undirected exchange network, exact rational one-step map; no physical calibration or general FMU guarantee'}


def classify(x,bound):return 'ASYMPTOTICALLY_STABLE' if x<bound else 'MARGINAL' if x==bound else 'UNSTABLE'


def feedback(d):
    fields(d,'mode a b decay sign');a,b,q=map(number,(d['a'],d['b'],d['decay']))
    require(a>0 and b>=0 and 0<q<1,'a>0, b>=0, and 0<decay<1 required')
    sign=d['sign'];require(sign in ('positive','negative'),'unknown feedback sign')
    r=b/a;k=r*(1-q)
    radius2=(q+k)**2 if sign=='positive' else q*q+k*k
    boundary=(r*r-1)/(r*r+1) if sign=='negative' and r>1 else None
    return {'status':'EXACT_MODEL_STABILITY_RESULT','continuous':classify(b,a) if sign=='positive' else 'ASYMPTOTICALLY_STABLE','held_input':classify(radius2,1),'held_input_radius_squared':fmt(radius2),'negative_feedback_decay_boundary':None if boundary is None else fmt(boundary),'matrix':[[fmt(q),fmt(k)],[fmt(k if sign=='positive' else -k),fmt(q)]],'decay':fmt(q),'scope':'equal local damping; symmetric or skew-symmetric real coupling; exact subsystem integrations with held neighbor inputs; q=exp(-a*h)'}


def reconcile(d):
    fields(d,'mode capacities stocks proposals weights');c=vector(d['capacities'],2);x=vector(d['stocks'],2);v=vector(d['proposals'],2);w=vector(d['weights'],2)
    require(all(z>0 for z in c+w) and all(z>=0 for z in x),'positive capacities and weights; nonnegative stocks required')
    diff=x[0]/c[0]-x[1]/c[1];s=1/c[0]+1/c[1];eq=diff/s;lo,hi=min(F(0),eq),max(F(0),eq)
    mean=sum(a*b for a,b in zip(v,w))/sum(w);q=max(lo,min(hi,mean));xn=[x[0]-q,x[1]+q]
    return {'status':'EXACT_CONSTRAINED_TRANSFER','safe_interval':fs([lo,hi]),'weighted_proposal':fmt(mean),'shared_transfer':fmt(q),'stocks_after':fs(xn),'mass_residual':fmt(sum(xn)-sum(x)),'uncoordinated_mass_residual':fmt(v[1]-v[0]),'potential_difference_after':fmt(xn[0]/c[0]-xn[1]/c[1]),'energy_change':fmt(energy(c,xn)-energy(c,x)),'objective':fmt(sum(b*(q-a)**2 for a,b in zip(v,w))),'scope':'single pair before commit; closest shared transfer within no-reversal/no-overshoot interval; not accuracy guarantee or permission to overwrite black-box state'}


def run(d):
    require(type(d) is dict and type(d.get('mode')) is str,'declare mode')
    modes={'network':network,'feedback':feedback,'reconcile':reconcile};require(d['mode'] in modes,'unknown mode');return modes[d['mode']](d)


def unique(pairs):
    obj={}
    for k,v in pairs:require(k not in obj,'duplicate JSON key');obj[k]=v
    return obj


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('input',nargs='?');a=p.parse_args()
    try:
        if a.input:
            with Path(a.input).open('rb') as f:raw=f.read(MAX_BYTES+1)
        else:raw=sys.stdin.buffer.read(MAX_BYTES+1)
        require(len(raw)<=MAX_BYTES,'input exceeds 1 MiB')
        d=json.loads(raw,object_pairs_hook=unique,parse_constant=lambda x: (_ for _ in ()).throw(ValueError('nonfinite JSON constant')))
        print(json.dumps(run(d),indent=2,allow_nan=False));return 0
    except (ValueError,TypeError,KeyError,OSError,ArithmeticError,RecursionError) as e:
        print('INPUT_OR_COMPUTATION_ERROR: '+str(e),file=sys.stderr);return 2

if __name__=='__main__':sys.exit(main())
