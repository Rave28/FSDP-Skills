#!/usr/bin/env python3
"""Bounded exact review of a recorded deletion using fresh declared binary randomized blocks.
Only tests sharp no-effect, never identifies a direct causal edge or validates the assignment law.
"""
import argparse,hashlib,json
from fractions import Fraction as F
from math import comb
from pathlib import Path

def require(b,m):
    if not b:raise ValueError(m)
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()
def ident(x):return isinstance(x,str) and 0<len(x)<=200 and bool(x.strip())
def fisher(table):
    require(isinstance(table,list) and len(table)==4 and all(type(x) is int and 0<=x<=2000 for x in table),'invalid counts')
    a,b,c,d=table;n=a+b+c+d;k=a+b;m=a+c
    require(0<k<n<=2000,'both assignment arms and bounded total required')
    lo,hi=max(0,k-(n-m)),min(k,m)
    # Under the sharp null and complete randomization within this block,
    # treated successes are hypergeometric with fixed outcome margin.
    weights=[comb(m,x)*comb(n-m,k-x) for x in range(lo,hi+1)]
    obs=weights[a-lo]
    return F(sum(w for w in weights if w<=obs),comb(n,k))

def evaluate(plan,observed,pin):
    require(isinstance(plan,dict) and set(plan)=={'discovery_id','confirmation_id','alpha','candidates'},'invalid plan')
    require(digest(plan)==pin,'plan pin mismatch')
    require(ident(plan['discovery_id']) and ident(plan['confirmation_id']) and plan['discovery_id']!=plan['confirmation_id'],'distinct discovery/confirmation identities required')
    require(type(plan['alpha']) in (str,int) and len(str(plan['alpha']))<=64,'exact alpha required')
    try:alpha=F(plan['alpha'])
    except (ValueError,ZeroDivisionError) as e:raise ValueError('invalid alpha') from e
    require(0<alpha<1,'alpha must be in (0,1)')
    require(isinstance(observed,dict) and set(observed)=={'confirmation_id','tables'} and observed['confirmation_id']==plan['confirmation_id'] and isinstance(observed['tables'],dict),'confirmation mismatch')
    rows=plan['candidates'];require(isinstance(rows,list) and 1<=len(rows)<=64,'bounded nonempty candidate family required')
    by={}
    for c in rows:
        require(isinstance(c,dict) and set(c)=={'id','prior','design','timing','blocks'},'invalid candidate')
        i=c['id'];require(ident(i) and i not in by,'invalid duplicate candidate')
        require(c['prior'] in ('DELETED','RETAINED') and c['design'] in ('BLOCKED_RANDOMIZED','OBSERVATIONAL','UNKNOWN') and c['timing'] in ('PRE_TREATMENT','POST_TREATMENT','UNKNOWN'),'invalid regime')
        bs=c['blocks'];require(isinstance(bs,list) and 1<=len(bs)<=32 and all(ident(b) for b in bs) and len(set(bs))==len(bs),'invalid planned blocks');by[i]=c
    require(set(observed['tables'])<=set(by),'unplanned candidate')
    out={}
    # Keep the prospectively declared family denominator even if some results are missing.
    for i,c in by.items():
        raw=observed['tables'].get(i)
        r={'edge_status':'NOT_IDENTIFIED','prior':c['prior']}
        if raw is not None:require(isinstance(raw,dict) and set(raw)<=set(c['blocks']),'unplanned block')
        if c['prior']=='RETAINED':r['status']='PRESERVE_RETAINED'
        elif c['design']!='BLOCKED_RANDOMIZED' or c['timing']!='PRE_TREATMENT':r['status']='HOLD_INELIGIBLE_DESIGN'
        elif raw is None or set(raw)!=set(c['blocks']):r['status']='UNRESOLVED_MISSING_DATA'
        else:
            ps={b:fisher(raw[b]) for b in c['blocks']};adj=min(F(1),len(rows)*len(ps)*min(ps.values()))
            pooled=[sum(t[j] for t in raw.values()) for j in range(4)]
            # Pooled statistic is descriptive only: ignoring blocked assignment can be invalid.
            pooled_p=fisher(pooled) if sum(pooled)<=2000 else None
            r.update(block_p={b:str(v) for b,v in ps.items()},family_adjusted_p=str(adj),pooled_p=None if pooled_p is None else str(pooled_p),status='REOPEN_CAUSAL_EFFECT_REVIEW' if adj<=alpha else 'KEEP_DELETION_PROVISIONAL')
        out[i]=r
    return {'scope':'DECLARED_RANDOMIZATION_SHARP_NULL_REVIEW_ONLY','plan_sha256':pin,'family_size':len(rows),'results':out,'limits':'Independent dataset identity, assignment, pre-treatment timing, fixed blocks, complete binary outcomes, no interference, and source validity must be independently admitted. A rejection does not identify adjacency, sign, mechanism or all-population effect. Nonrejection is not independence.'}

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('plan',type=Path);p.add_argument('observed',type=Path);p.add_argument('--plan-sha256',required=True);a=p.parse_args();print(json.dumps(evaluate(json.loads(a.plan.read_text()),json.loads(a.observed.read_text()),a.plan_sha256),indent=2,sort_keys=True))
