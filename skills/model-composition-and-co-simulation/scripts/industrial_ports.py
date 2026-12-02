"""Exact finite two-stage material/energy/workforce coupling, not a field scheduler."""
from fractions import Fraction as F
from functools import lru_cache
from itertools import product
from pathlib import Path
import json, sys, re

def fields(d,req,opt=()):
    if type(d) is not dict or set(req)-d.keys() or d.keys()-set(req)-set(opt): raise ValueError('unexpected/missing fields')
def integer(x,hi=40):
    if type(x) is not int or not 0<=x<=hi: raise ValueError('bounded nonnegative integer required')
    return x
def seq(x,n):
    if type(x) is not list or len(x)!=n: raise ValueError('array shape')
    return x
def ints(x,n,hi=40): return tuple(integer(v,hi) for v in seq(x,n))
def q(x):
    if type(x) not in (int,str) or isinstance(x,str) and (len(x)>64 or not re.fullmatch(r'\d+(?:/\d+|\.\d+)?',x)): raise ValueError('nonnegative rational required')
    v=F(x)
    if v<0 or v.numerator>10**12 or v.denominator>10**9: raise ValueError('cost magnitude')
    return v
class Limit(Exception): pass
class Model:
    def __init__(self,d):
        fields(d,['mode','initial','stock_caps','backlog_cap','stage_resources','periods','resource_costs','holding_costs','backlog_cost','terminal_min','terminal_backlog_max'],['actions'])
        if d['mode'] not in ('plan','replay') or (d['mode']=='replay')!=('actions' in d): raise ValueError('mode/actions mismatch')
        self.initial=ints(d['initial'],4); self.caps=ints(d['stock_caps'],3,12); self.bcap=integer(d['backlog_cap'],24)
        if any(x>y for x,y in zip(self.initial,self.caps+(self.bcap,))): raise ValueError('initial capacity')
        if type(d['resource_costs']) is not list or not 1<=len(d['resource_costs'])<=5: raise ValueError('resource dimensions')
        m=len(d['resource_costs']); self.rc=tuple(map(q,d['resource_costs'])); self.hc=tuple(map(q,seq(d['holding_costs'],3))); self.bc=q(d['backlog_cost']); self.req=tuple(ints(x,m,12) for x in seq(d['stage_resources'],2))
        self.tmin=ints(d['terminal_min'],3,12); self.tb=integer(d['terminal_backlog_max'],24)
        if any(x>y for x,y in zip(self.tmin,self.caps)) or self.tb>self.bcap: raise ValueError('invalid terminal bounds')
        if type(d['periods']) is not list or not 1<=len(d['periods'])<=8: raise ValueError('1..8 periods')
        self.periods=[]
        for p in d['periods']:
            fields(p,['arrival','demand','capacity','stage_max']); self.periods.append((integer(p['arrival'],12),integer(p['demand'],12),ints(p['capacity'],m,96),ints(p['stage_max'],2,12)))
        self.actions=d.get('actions'); self.expansions=0
    def terminal(self,s): return all(x>=y for x,y in zip(s[:3],self.tmin)) and s[3]<=self.tb
    def step(self,t,s,a):
        r,i,f,b=s; u,v=a; arrival,demand,cap,mx=self.periods[t]
        # Start-of-period arrival must fit raw store. Downstream uses opening intermediate only.
        if r+arrival>self.caps[0] or not 0<=u<=min(mx[0],r+arrival) or not 0<=v<=min(mx[1],i): return None
        used=tuple(x*u+y*v for x,y in zip(*self.req))
        if any(x>y for x,y in zip(used,cap)): return None
        service=min(b+demand,f+v); nxt=(r+arrival-u,i+u-v,f+v-service,b+demand-service)
        if any(x<0 or x>y for x,y in zip(nxt,self.caps+(self.bcap,))): return None
        cost=sum(x*y for x,y in zip(used,self.rc))+sum(x*y for x,y in zip(nxt[:3],self.hc))+self.bc*nxt[3]
        assert sum(nxt[:3])+service==sum(s[:3])+arrival and nxt[3]+service==b+demand
        return nxt,dict(period=t,opening=s,raw_arrival=arrival,demand=demand,upstream=u,downstream=v,resource_used=used,resource_capacity=cap,served=service,closing=nxt,objective=cost,material_residual=0,backlog_residual=0)
    def enumerate_actions(self,t,s):
        a,d,c,mx=self.periods[t]
        for u,v in product(range(min(mx[0],s[0]+a)+1),range(min(mx[1],s[1])+1)):
            self.expansions+=1
            if self.expansions>1000000: raise Limit()
            out=self.step(t,s,(u,v))
            if out is not None: yield (u,v),out
    def replay(self,actions):
        s=self.initial; rows=[]
        for t,a in enumerate(actions):
            out=self.step(t,s,a)
            if out is None: return dict(status='INFEASIBLE_REPLAY',first_failed_period=t,ledger=rows,action=a)
            s,r=out; rows.append(r)
        if not self.terminal(s): return dict(status='TERMINAL_CONSTRAINT_FAILED',ledger=rows,terminal=s)
        served=sum(r['served'] for r in rows); cost=sum(r['objective'] for r in rows)
        assert sum(self.initial[:3])+sum(p[0] for p in self.periods)==sum(s[:3])+served
        return dict(status='EXACT_FEASIBLE_REPLAY',objective=cost,ledger=rows,terminal=s,served=served,actions=actions)
    def plan(self):
        T=len(self.periods)
        @lru_cache(None)
        def opt(t,s):
            if t==T: return (F(0),()) if self.terminal(s) else None
            best=None
            for a,(nxt,row) in self.enumerate_actions(t,s):
                tail=opt(t+1,nxt)
                if tail is not None:
                    cand=(row['objective']+tail[0],(a,)+tail[1]); best=cand if best is None or cand<best else best
            return best
        try: best=opt(0,self.initial)
        except Limit: return dict(status='SEARCH_LIMIT',expansions=self.expansions)
        if best is None: return dict(status='INFEASIBLE_IN_DECLARED_MODEL',states=opt.cache_info().currsize,expansions=self.expansions)
        ret=self.replay(best[1]); assert ret['status']=='EXACT_FEASIBLE_REPLAY' and ret['objective']==best[0]
        ret.update(status='EXACT_FINITE_OPTIMUM',states=opt.cache_info().currsize,expansions=self.expansions); return ret

def solve(d):
    m=Model(d)
    return m.plan() if d['mode']=='plan' else m.replay(tuple(ints(a,2,12) for a in seq(d['actions'],len(m.periods))))
def pairs(items):
    d={}
    for k,v in items:
        if k in d: raise ValueError('duplicate key')
        d[k]=v
    return d
if __name__=='__main__':
    try:
        raw=Path(sys.argv[1]).read_text() if len(sys.argv)==2 else sys.stdin.read() if len(sys.argv)==1 else ''
        if len(raw)>262144: raise ValueError('input size')
        print(json.dumps(solve(json.loads(raw,object_pairs_hook=pairs,parse_constant=lambda v: (_ for _ in ()).throw(ValueError('nonfinite')))),default=str,indent=2,sort_keys=True))
    except (ValueError,TypeError,KeyError,ZeroDivisionError,OSError) as e: sys.exit(str(e))
