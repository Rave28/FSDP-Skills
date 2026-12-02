"""Exact open Jackson network traffic and affine rollout envelope. Stdlib only."""
import json, sys
from fractions import Fraction as F
from pathlib import Path

def q(x):
    if type(x) not in (int,str) or isinstance(x,str) and (len(x)>64 or not __import__('re').fullmatch(r'-?\d+(?:/\d+|\.\d+)?',x)): raise ValueError('exact rational required')
    y=F(x)
    if abs(y.numerator)>10**12 or y.denominator>10**9: raise ValueError('input magnitude')
    return y

def fields(d,req,opt=()):
    if type(d) is not dict or set(req)-d.keys() or d.keys()-set(req)-set(opt): raise ValueError('unexpected or missing fields')

def arr(x,n):
    if type(x) is not list or len(x)!=n: raise ValueError('wrong array shape')
    return [q(v) for v in x]

def solve(A,b):
    a=[list(r)+[v] for r,v in zip(A,b)]; n=len(b)
    for j in range(n):
        k=next((k for k in range(j,n) if a[k][j]),None)
        if k is None: raise ValueError('singular traffic equations')
        a[j],a[k]=a[k],a[j]; p=a[j][j]; a[j]=[v/p for v in a[j]]
        for k in range(n):
            if k!=j:
                p=a[k][j]; a[k]=[v-p*w for v,w in zip(a[k],a[j])]
    return [r[-1] for r in a]

def network(d):
    fields(d,['mode','service','routing','external'],['external_full','utilization_cap'])
    if d['mode'] not in ('network','rollout'): raise ValueError('unknown mode')
    if d['mode']=='network' and ('external_full' in d or 'utilization_cap' in d): raise ValueError('rollout fields in network mode')
    if type(d['service']) is not list or not 1<=len(d['service'])<=12: raise ValueError('1..12 stations')
    n=len(d['service']); mu=arr(d['service'],n); e0=arr(d['external'],n)
    if min(mu)<=0 or min(e0)<0: raise ValueError('positive service and nonnegative arrivals')
    if type(d['routing']) is not list or len(d['routing'])!=n: raise ValueError('routing shape')
    P=[arr(r,n) for r in d['routing']]
    if any(min(r)<0 or sum(r)>1 for r in P): raise ValueError('substochastic routing required')
    # Every station must be able to reach an exit, even if not reached by this arrival mix.
    reach={i for i,r in enumerate(P) if sum(r)<1}
    while True:
        more=reach|{i for i in range(n) if any(P[i][j]>0 for j in reach)}
        if more==reach: break
        reach=more
    if len(reach)!=n: raise ValueError('nontransient routing class; restrict to justified open network')
    A=[[F(i==j)-P[j][i] for j in range(n)] for i in range(n)]
    def metrics(e):
        lam=solve(A,e)
        assert min(lam)>=0 and all(sum(A[i][j]*lam[j] for j in range(n))==e[i] for i in range(n))
        rho=[v/m for v,m in zip(lam,mu)]; exits=[v*(1-sum(r)) for v,r in zip(lam,P)]
        assert sum(exits)==sum(e)
        stable=max(rho)<1
        occ=[r/(1-r) for r in rho] if stable else None
        qocc=[r*r/(1-r) for r in rho] if stable else None
        return dict(traffic=lam,utilization=rho,traffic_exit_rates=exits,stationary_throughput=sum(e) if stable else None,stable=stable,overloaded_stations=[i for i,r in enumerate(rho) if r>=1],mean_occupancy=occ,mean_queue=qocc,mean_external_sojourn=(sum(occ)/sum(e) if stable and sum(e)>0 else None),mean_total_wait=(sum(qocc)/sum(e) if stable and sum(e)>0 else None))
    m0=metrics(e0)
    if d['mode']=='network': return {'status':'EXACT_MODEL_RESULT',**m0}
    e1=arr(d.get('external_full'),n)
    if min(e1)<0 or sum(e1)!=sum(e0) or not sum(e0)>0: raise ValueError('nonnegative endpoint rates; same positive external demand')
    cap=arr(d.get('utilization_cap',['1']*n),n)
    if min(cap)<=0 or max(cap)>1: raise ValueError('utilization cap in (0,1]')
    m1=metrics(e1); lo,hi=F(0),F(1); lc=hc=True; impossible=False; constraints=[]
    for i,(a,b,m,c) in enumerate(zip(m0['traffic'],m1['traffic'],mu,cap)):
        slope=b-a; rhs=m*c-a; closed=c<1
        constraints.append({'station':i,'slope':slope,'rhs':rhs,'relation':'<=' if closed else '<'})
        if not slope:
            if rhs<0 or rhs==0 and not closed: impossible=True
        else:
            r=rhs/slope
            if slope>0:
                if r<hi: hi,hc=r,closed
                elif r==hi: hc=hc and closed
            else:
                if r>lo: lo,lc=r,closed
                elif r==lo: lc=lc and closed
    nonempty=not impossible and (lo<hi or lo==hi and lc and hc)
    endpoint=metrics([a+hi*(b-a) for a,b in zip(e0,e1)]) if nonempty and hc else None
    return {'status':'EXACT_ROLLOUT_ENVELOPE','baseline':m0,'full':m1,'constraints':constraints,'feasible_interval':{'lower':lo,'upper':hi,'lower_included':lc,'upper_included':hc} if nonempty else None,'maximum_attained':nonempty and hc,'at_maximum':endpoint}

def pairs(items):
    d={}
    for k,v in items:
        if k in d: raise ValueError('duplicate key')
        d[k]=v
    return d

def main():
    raw=Path(sys.argv[1]).read_text() if len(sys.argv)==2 else sys.stdin.read() if len(sys.argv)==1 else ''
    if len(raw)>262144: raise ValueError('input size')
    d=json.loads(raw,object_pairs_hook=pairs,parse_constant=lambda v: (_ for _ in ()).throw(ValueError('nonfinite')))
    print(json.dumps(network(d),default=str,indent=2,sort_keys=True))
if __name__=='__main__':
    try: main()
    except (ValueError,TypeError,ZeroDivisionError,KeyError,OSError) as e: sys.exit(str(e))
