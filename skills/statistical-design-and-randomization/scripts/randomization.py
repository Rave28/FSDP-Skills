"""Exact stratified complete-randomization tests and sharp-effect inversion."""
from fractions import Fraction as F
from itertools import combinations,product
from math import comb,prod
import json,sys

def q(x):
    if type(x) not in (int,str):raise ValueError('integer or rational string required')
    return F(x)

def build(d):
    y=[q(x) for x in d['outcomes']];n=len(y);z=d['treated'];blocks=d['blocks']
    if not 2<=n<=30 or len(z)!=n or any(type(v)!=int or v not in (0,1) for v in z):raise ValueError('2..30 observations, binary treatment')
    if not isinstance(blocks,list) or any(not isinstance(b,list) or len(b)<2 or any(type(i)!=int for i in b) for b in blocks) or sorted(i for b in blocks for i in b)!=list(range(n)):raise ValueError('blocks must partition observation indices')
    counts=[sum(z[i] for i in b) for b in blocks]
    if any(k==0 or k==len(b) for b,k in zip(blocks,counts)):raise ValueError('each block requires treatment and control')
    # Observed treated counts define the explicitly admitted conditional design, not a claimed assignment history.
    total=prod(comb(len(b),k) for b,k in zip(blocks,counts))
    mode=d.get('mode','test');limit=512 if mode=='invert' else 4096
    if total>limit:raise ValueError('assignment enumeration limit exceeded')
    groups=[]
    for b,k in zip(blocks,counts):
        weight=F(len(b),n);opts=[]
        sy=sum(y[i] for i in b);sz=sum(z[i] for i in b)
        for selected in combinations(b,k):
            a=sum(y[i] for i in selected);c=sum(z[i] for i in selected)
            opts.append((weight*(a/k-(sy-a)/(len(b)-k)),weight*(F(c,k)-F(sz-c,len(b)-k))))
        groups.append(opts)
    coeff=[(sum(a for a,b in row),sum(b for a,b in row)) for row in product(*groups)]
    obs=sum(F(len(b),n)*(sum(y[i] for i in b if z[i])/k-sum(y[i] for i in b if not z[i])/(len(b)-k)) for b,k in zip(blocks,counts))
    return obs,coeff

def pvalue(obs,coeff,t):
    cutoff=abs(obs-t)
    return F(sum(abs(a-b*t)>=cutoff for a,b in coeff),len(coeff))

def run(d):
    obs,coeff=build(d);mode=d.get('mode','test');out={'assignments':len(coeff),'observed_weighted_difference':obs,'null':'sharp constant additive effect at each unit; declared uniform complete randomization within blocks'}
    if mode=='test':
        t=q(d.get('effect',0));out.update({'effect':t,'p_value':pvalue(obs,coeff,t)})
    elif mode=='invert':
        alpha=q(d.get('alpha','1/20'))
        if not 0<alpha<1:raise ValueError('alpha strictly between zero and one')
        # Exact breakpoints |a-b*t|=|obs-t|, including both equalities; no gridding.
        cuts=sorted({(a-k*obs)/(b-k) for a,b in coeff for k in (-1,1) if b!=k})
        cells=[]
        for i in range(len(cuts)+1):
            lo=cuts[i-1] if i else None;hi=cuts[i] if i<len(cuts) else None
            t=(lo+hi)/2 if lo is not None and hi is not None else hi-1 if hi is not None else lo+1 if lo is not None else F(0)
            p=pvalue(obs,coeff,t)
            if p>alpha:cells.append({'lo':lo,'hi':hi,'lo_closed':False,'hi_closed':False})
            if hi is not None and pvalue(obs,coeff,hi)>alpha:cells.append({'lo':hi,'hi':hi,'lo_closed':True,'hi_closed':True})
        # Merge adjacent cells iff their union contains the touching point.
        merged=[]
        for c in cells:
            if merged and merged[-1]['hi'] is not None and merged[-1]['hi']==c['lo'] and (merged[-1]['hi_closed'] or c['lo_closed']):
                merged[-1]['hi']=c['hi'];merged[-1]['hi_closed']=c['hi_closed']
            else:merged.append(c.copy())
        out.update({'alpha':alpha,'breakpoints':len(cuts),'accepted_effect_set':merged,'coverage_scope':'at least 1-alpha over the admitted assignment law if the constant additive effect model holds; not a heterogeneous ATE interval'})
    else:raise ValueError('mode test or invert required')
    return out

def main():
    try:print(json.dumps(run(json.load(open(sys.argv[1]))),default=str,indent=2))
    except (ValueError,TypeError,KeyError,IndexError,ZeroDivisionError) as e:print(json.dumps({'error':str(e)}));sys.exit(2)
if __name__=='__main__':main()
