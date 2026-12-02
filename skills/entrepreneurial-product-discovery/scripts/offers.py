from fractions import Fraction as F
from exact_io import *
STAGES=('interest','completion','commitment')
def run(d):
    arms=d['arms']; threshold=d['minimum_commitment']; require(isinstance(threshold,str) and len(threshold)<=50,'threshold rational string'); cut=F(threshold); require(0<=cut<=1,'threshold range')
    require(isinstance(arms,list) and 1<=len(arms)<=20,'offer count'); ids=set(); out=[]; outcomes={'yes','no','unknown','not_reached'}
    for a in arms:
        aid=a['id']; require(isinstance(aid,str) and aid not in ids and aid,'offer id');ids.add(aid); rows=a['opportunities']; require(isinstance(rows,list) and 1<=len(rows)<=2000,'opportunity count'); keys=set(); stats={s:{k:0 for k in sorted(outcomes)} for s in STAGES}
        for r in rows:
            k=r['id'];require(isinstance(k,str) and k and k not in keys,'duplicate opportunity');keys.add(k)
            require(type(r['eligible']) is bool and type(r['exposed']) is bool,'eligibility/exposure flags')
            require(not r['exposed'] or r['eligible'],'ineligible exposed record')
            v=[r[s] for s in STAGES];require(all(t in outcomes for t in v),'stage value')
            if not r['exposed']: require(all(x=='not_reached' for x in v),'unexposed outcome');continue
            # Contract: downstream success requires observed upstream success; missing is not refusal.
            for i in range(1,3): require(v[i]!='yes' or v[i-1]=='yes','downstream success lacks prerequisite'); require(v[i]!='unknown' or v[i-1] in ('yes','unknown'),'unknown downstream outcome after known failure')
            require(v[0]!='not_reached','exposed interest must be classified')
            for s,t in zip(STAGES,v): stats[s][t]+=1
        eligible=sum(r['eligible'] for r in rows); exposed=sum(r['exposed'] for r in rows)
        require(exposed>0,'no exposed eligible opportunities'); bounds={}
        for s,c in stats.items():
            # not_reached is known nonachievement by the closed window; unknown may have occurred.
            bounds[s]=[F(c['yes'],exposed),F(c['yes']+c['unknown'],exposed)]
        lo,hi=bounds['commitment']; status='THRESHOLD_MET_EVEN_WITH_UNKNOWN' if lo>=cut else 'THRESHOLD_NOT_MET_EVEN_IF_UNKNOWN_SUCCEED' if hi<cut else 'THRESHOLD_UNRESOLVED'
        out.append({'id':aid,'eligible':eligible,'exposed':exposed,'counts':stats,'bounds':{s:list(map(str,b)) for s,b in bounds.items()},'commitment_threshold':status})
    contrasts=[]
    for a in out:
        for b in out:
            if a is b:continue
            la=F(a['bounds']['commitment'][0]);hb=F(b['bounds']['commitment'][1]);
            if la>hb:contrasts.append({'higher_observed_cohort':a['id'],'lower_observed_cohort':b['id'],'minimum_difference':str(la-hb)})
    return {'offers':out,'strict_commitment_interval_separations':contrasts,'scope':'Closed-window exposed-cohort bounds only. No population or causal claim, actual payment verification, or investment authorization.'}
if __name__=='__main__':cli(run)
