"""Exact robust affine tolerance budgets with shared primitives and finite tier design."""
from itertools import product
from fractions import Fraction as F
from math import prod
from exact_io import arr,vec,keys,integer,q,cli

def run(d):
    keys(d,['design_interval','nominal','adjustment','sensitivity','limits','tiers'],['weights'])
    lo,hi=vec(d['design_interval'],2)
    if lo>hi:raise ValueError('reversed design interval')
    n=integer(len(arr(d['tiers'])),1,12); opts=[]
    for t in d['tiers']:
        t=sorted(set(vec(t,nonnegative=True)));integer(len(t),1,12);opts.append(t)
    if prod(map(len,opts))>100000:raise ValueError('tier combination limit exceeded')
    m=integer(len(arr(d['nominal'])),1,32);b=vec(d['nominal'],m);c=vec(d['adjustment'],m)
    A=[vec(t,n) for t in arr(d['sensitivity'],m)];lim=[vec(t,2) for t in arr(d['limits'],m)]
    if any(l>u for l,u in lim):raise ValueError('reversed functional limit')
    w=vec(d.get('weights',[1]*n),n,True)
    if not any(w):raise ValueError('at least one positive weight')
    best=None;ties=0;feasible=0;total=0
    for t in product(*opts):
        total+=1;rad=[sum(abs(a)*r for a,r in zip(row,t)) for row in A]; l,u=lo,hi;ok=True
        for i in range(m):
            # lower <= nominal+adjustment*s-rad; upper >= nominal+adjustment*s+rad
            L,U=lim[i][0]+rad[i]-b[i],lim[i][1]-rad[i]-b[i]
            if c[i]==0:
                if not L<=0<=U:ok=False;break
            else:
                r1,r2=(L/c[i],U/c[i]) if c[i]>0 else (U/c[i],L/c[i]);l=max(l,r1);u=min(u,r2)
                if l>u:ok=False;break
        if not ok:continue
        feasible+=1;score=sum(a*r for a,r in zip(w,t))
        if best is None or score>best[0]:best=(score,t,l,u,rad);ties=1
        elif score==best[0]:ties+=1
    result={'status':'OPTIMAL_OFFERED_TIERS' if best is not None else 'NO_FEASIBLE_OFFERED_TIERS','evaluated':total,'feasible_tier_combinations':feasible,'scope':'affine functionals; each shared independent primitive ranges over its symmetric interval; objective weighted sum of tolerance halfwidths'}
    if best is None:return result
    score,t,l,u,rad=best;s=(l+u)/2;bounds=[]
    for i,row in enumerate(A):
        upper=[r if a>=0 else -r for a,r in zip(row,t)];lower=[-v for v in upper];center=b[i]+c[i]*s
        assert center+sum(a*v for a,v in zip(row,upper))==center+rad[i]
        assert lim[i][0]<=center-rad[i]<=center+rad[i]<=lim[i][1]
        bounds.append({'interval':[center-rad[i],center+rad[i]],'lower_primitive_witness':lower,'upper_primitive_witness':upper,'slack':[center-rad[i]-lim[i][0],lim[i][1]-center-rad[i]]})
    result.update(objective=score,selected_halfwidths=t,nominal_adjustment_interval=[l,u],witness_adjustment=s,functional_bounds=bounds,optimal_tier_combinations=ties)
    return result
if __name__=='__main__':cli(run)
