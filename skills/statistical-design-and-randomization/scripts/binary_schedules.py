"""Finite heterogeneous binary schedule inference under an explicit weighted assignment law.
Maximize sharp-schedule p-values over all factual-compatible schedules; no missingness model.
"""
from fractions import Fraction as F
from itertools import product
from math import lcm
import hashlib
import json
import re
import sys
from pathlib import Path

SCOPE_FIELDS={'population_id','intervention_id','comparator_id','outcome_id','horizon_id'}
MAX_WORK=300000  # schedule-assignment pairs, not a runtime promise


def need(ok,message):
    if not ok:raise ValueError(message)


def fields(x, keys):
    need(type(x) is dict and set(x)==set(keys),'unexpected/missing fields')


def ident(x):return type(x) is str and 0<len(x)<=128 and bool(x.strip())


def q(x):
    need(type(x) in (int,str) and len(str(x))<=40 and re.fullmatch(r'[0-9]+(?:/[0-9]+|\.[0-9]+)?',str(x)) is not None,'bounded nonnegative exact rational required')
    v=F(x);need(v.denominator<=10**9,'denominator limit');return v


def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=True,allow_nan=False).encode()).hexdigest()


def validate(d,r,pin):
    fields(d,{'scope','units','strata','assignments','alpha','statistic'})
    fields(d['scope'],SCOPE_FIELDS);need(all(ident(x) for x in d['scope'].values()),'scope identities required')
    units=d['units'];need(type(units) is list and 2<=len(units)<=10 and all(ident(u) for u in units) and len(set(units))==len(units),'2..10 distinct unit IDs')
    n=len(units);gs=d['strata'];need(type(gs) is list and 1<=len(gs)<=4,'1..4 strata')
    groups=[];ids=[]
    for g in gs:
        fields(g,{'id','units'});need(ident(g['id']) and g['id'] not in ids,'distinct stratum IDs');ids.append(g['id'])
        need(type(g['units']) is list and g['units'] and all(u in units for u in g['units']),'invalid stratum membership');groups.append([units.index(u) for u in g['units']])
    need(sorted(i for g in groups for i in g)==list(range(n)),'strata must partition units')
    need(d['statistic']=='MAX_STRATUM_HT_DEVIATION','statistic must be fixed')
    alpha=q(d['alpha']);need(0<alpha<1,'alpha in (0,1)')
    a=d['assignments'];need(type(a) is list and 2<=len(a)<=1024,'bounded assignment support')
    def bits(z):return type(z) is list and len(z)==n and all(type(v) is int and v in (0,1) for v in z)
    zs=[];ps=[]
    for x in a:
        fields(x,{'assignment','probability'});z=x['assignment'];need(bits(z) and z not in zs,'distinct binary assignments');zs.append(z);p=q(x['probability']);need(p>0,'positive assignment probability');ps.append(p)
    need(sum(ps)==1,'probabilities must sum exactly to one')
    pi=[sum(p*z[i] for p,z in zip(ps,zs)) for i in range(n)];need(all(0<p<1 for p in pi),'unit positivity required')
    fields(r,{'design_sha256','assignment','outcomes'});need(type(pin) is str and pin==digest(d)==r['design_sha256'],'design pin mismatch')
    need(bits(r['assignment']) and r['assignment'] in zs,'observed assignment outside support')
    y=r['outcomes'];need(type(y) is list and len(y)==n and all(v is None or type(v) is int and v in (0,1) for v in y),'binary outcomes or null required')
    return groups,zs,ps,pi,alpha,zs.index(r['assignment'])


def solve(d,r,expected_design_sha256):
    groups,zs,ps,pi,alpha,obs=validate(d,r,expected_design_sha256);n=len(pi)
    choices=[[(a,b) for a,b in product((0,1),repeat=2) if y is None or (a,b)[z]==y] for z,y in zip(r['assignment'],r['outcomes'])]
    count=2**(n+sum(y is None for y in r['outcomes']))
    common={'design_sha256':expected_design_sha256,'record_sha256':digest(r),'scope':d['scope'],'strata':d['strata'],'risk':str(alpha),'assignments':len(zs),'compatible_schedules':count,'coverage_scope':'At least 1-alpha for the joint finite-population stratum total vector, conditional on the admitted prospective assignment law, fixed binary potential outcomes and no interference. Arbitrary missing factual outcomes conservatively retain compatible schedules. No superpopulation, transport, adjacency or authentic-design claim.'}
    if count*len(zs)>MAX_WORK:return {'status':'SEARCH_LIMIT',**common,'reason':'schedule-assignment pair cap; no confidence conclusion'}
    # Under a sharp schedule, use the max absolute discrepancy of the HT stratum mean
    # from its true finite mean. A common exact scale preserves score ordering.
    terms=[];scale=1
    for z in zs:
        gs=[]
        for g in groups:
            coef=[]
            for i in g:
                c0=(1-F(1-z[i])/(1-pi[i]))/len(g);c1=(F(z[i])/pi[i]-1)/len(g)
                coef.extend(((2*i,c0),(2*i+1,c1)));scale=lcm(scale,c0.denominator,c1.denominator)
            gs.append(coef)
        terms.append(gs)
    if scale.bit_length()>4096:return {'status':'SEARCH_LIMIT',**common,'reason':'exact score scale exceeds bit budget; no confidence conclusion'}
    terms=[[[ (i,int(c*scale)) for i,c in g] for g in gs] for gs in terms]
    pd=lcm(*(p.denominator for p in ps))
    if pd.bit_length()>4096:return {'status':'SEARCH_LIMIT',**common,'reason':'exact probability scale exceeds bit budget; no confidence conclusion'}
    weights=[int(p*pd) for p in ps]
    def score(s,k):return max(abs(sum(s[i]*c for i,c in g)) for g in terms[k])
    best={}
    for w in product(*choices):
        totals=tuple(sum(w[i][1]-w[i][0] for i in g) for g in groups)
        if totals in best and best[totals][0]==pd:continue  # maximal possible p already attained
        flat=tuple(v for pair in w for v in pair);cutoff=score(flat,obs)
        tail=sum(p for k,p in enumerate(weights) if score(flat,k)>=cutoff)
        if totals not in best or tail>best[totals][0]:best[totals]=(tail,w)
    rows=[{'totals':list(v),'p_max':str(F(p,pd)),'witness':[list(pair) for pair in w]} for v,(p,w) in sorted(best.items())]
    accepted=[x['totals'] for x in rows if F(x['p_max'])>alpha]
    return {'status':'FINITE_DESIGN_CONFIDENCE_SET' if accepted else 'EMPTY_CONFIDENCE_SET',**common,'rows':rows,'accepted_total_vectors':accepted,'ate_values':[str(x) for x in sorted({F(sum(v),n) for v in accepted})]}


def unique(pairs):
    d={}
    for k,v in pairs:need(k not in d,'duplicate JSON key');d[k]=v
    return d


def main():
    try:
        with Path(sys.argv[1]).open('rb') as f:b=f.read(1024*1024+1)
        need(len(b)<=1024*1024,'input size limit');x=json.loads(b,object_pairs_hook=unique);fields(x,{'design','record','expected_design_sha256'})
        print(json.dumps(solve(x['design'],x['record'],x['expected_design_sha256']),indent=2,allow_nan=False))
    except (ValueError,TypeError,KeyError,ZeroDivisionError,OSError,IndexError,OverflowError) as e:print('INPUT_ERROR: '+str(e),file=sys.stderr);return 2
    return 0

if __name__=='__main__':sys.exit(main())
