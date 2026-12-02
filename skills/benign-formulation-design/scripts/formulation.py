"""Exact finite mixture response envelopes; no physical recipe or safety claim."""
from fractions import Fraction as F
from itertools import combinations,product
from math import comb
from input_util import *

def compositions(n,k):
    if k==1:yield (n,);return
    for i in range(n+1):
        for rest in compositions(n-i,k-1):yield (i,)+rest

def solve(d):
    mode=d['mode']
    if mode=='contrast':
        # y(midpoint) = (a+b)/2 + beta/4; shared additive offset cancels.
        y=[q(d[k]) for k in ('pure_a','pure_b','midpoint')]
        e=[q(t) for t in items(d['error_bounds'],3,3)];need(min(e)>=0,'negative error bound')
        beta=4*y[2]-2*y[0]-2*y[1];rad=2*e[0]+2*e[1]+4*e[2]
        return {'status':'CONDITIONAL_CONTRAST','beta_interval':[beta-rad,beta+rad], 'center':beta,'shared_additive_offset_cancels':True,'contrast_weights':[-2,-2,4]}
    need(mode=='design','unknown mode')
    need(d['scope']=='benign_nonreactive_model','only benign nonreactive modeled mixtures')
    names=unique_text(d['components'],2,5);n=len(names);den=integer(d['denominator'],1,32)
    need(comb(den+n-1,n-1)<=50000,'lattice exceeds limit')
    bounds=[interval(v) for v in items(d.get('fraction_bounds',[[0,1]]*n),n,n)]
    need(all(0<=lo<=hi<=1 for lo,hi in bounds),'invalid fraction bounds')
    pairs=list(combinations(range(n),2));pdefs=distinct(d['properties'],lo=1,hi=6)
    props=[]
    for name,p in pdefs.items():
        lin=[interval(v) for v in items(p['pure'],n,n)]
        inter=[interval(v) for v in items(p['pair'],len(pairs),len(pairs))]
        goal=p['goal'];need(goal in ('min','max'),'unknown goal')
        limit=q(p['threshold']);props.append((name,lin+inter,goal,limit))
    feasible=[];nvalid=0;best_failure=None
    for counts in compositions(den,n):
        x=[F(c,den) for c in counts]
        if not all(lo<=v<=hi for v,(lo,hi) in zip(x,bounds)):continue
        nvalid+=1;w=x+[x[i]*x[j] for i,j in pairs]
        vals={};guarantee=[];fail=[]
        for name,c,goal,limit in props:
            lo=sum((a*v for (a,b),v in zip(c,w)),F(0));hi=sum((b*v for (a,b),v in zip(c,w)),F(0))
            vals[name]=[lo,hi];g=lo if goal=='max' else -hi;target=limit if goal=='max' else -limit
            guarantee.append(g)
            if g<target:fail.append({'property':name,'bound':lo if goal=='max' else hi,'threshold':limit,'coefficient_corner':'all_lower' if goal=='max' else 'all_upper'})
        row={'fractions':dict(zip(names,x)),'response_intervals':vals,'guarantee_vector':tuple(guarantee)}
        if not fail:feasible.append(row)
        elif best_failure is None:best_failure={**row,'violations':fail}
    # Distinct worst-case guarantee vectors; do not claim actual response dominance.
    # Bound comparison work rather than misleadingly reporting exhaustion.
    front=[];checks=0
    for row in feasible:
        v=row['guarantee_vector'];dom=False;new=[]
        for other in front:
            checks+=1
            if checks>2_000_000:return {'status':'SEARCH_LIMIT','lattice_points':nvalid,'robust_feasible_count':len(feasible),'feasible_witness':feasible[0] if feasible else None,'frontier_complete':False}
            u=other['guarantee_vector']
            if all(a>=b for a,b in zip(u,v)):dom=True;break
            if not all(a>=b for a,b in zip(v,u)):new.append(other)
        if not dom:front=new+[row]
    return {'status':'ROBUST_FEASIBLE' if feasible else 'NO_FEASIBLE_LATTICE_POINT','lattice_points':nvalid,'robust_feasible_count':len(feasible),'guarantee_frontier':front,'first_rejected':best_failure,'frontier_complete':True,'scope':'exact coefficient box and finite composition grid; not physical properties'}

if __name__=='__main__':cli(solve)
