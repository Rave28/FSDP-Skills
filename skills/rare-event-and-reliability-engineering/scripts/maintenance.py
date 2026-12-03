"""Exact one-window inspection/repair policy, joint potential failures, shared resources."""
from fractions import Fraction as F
from pathlib import Path
from itertools import combinations
import json, sys, re

def q(x):
    if type(x) not in (int,str) or isinstance(x,str) and (len(x)>64 or not re.fullmatch(r'-?\d+(?:/\d+|\.\d+)?',x)): raise ValueError('exact rational required')
    v=F(x)
    if abs(v.numerator)>10**12 or v.denominator>10**9 or v<0: raise ValueError('nonnegative bounded rational required')
    return v

def fields(d,req,opt=()):
    if type(d) is not dict or set(req)-d.keys() or d.keys()-set(req)-set(opt): raise ValueError('unexpected/missing fields')

def seq(x,lo,hi):
    if type(x) is not list or not lo<=len(x)<=hi: raise ValueError('invalid array size')
    return x

def name(x):
    if type(x) is not str or not re.fullmatch(r'[A-Za-z0-9_-]{1,48}',x): raise ValueError('invalid identifier')
    return x

def vec(x,n): return [q(i) for i in seq(x,n,n)]

def solve(d):
    fields(d,['mode','capacity','assets','worlds','inspections'],['system_threshold','system_loss','max_failed','residual_loss'])
    if d['mode']!='maintenance': raise ValueError('unknown mode')
    caps=[q(x) for x in seq(d['capacity'],1,6)]; m=len(caps)
    assets=seq(d['assets'],1,8); n=len(assets); ids=[]; costs=[]; resources=[]; losses=[]
    for a in assets:
        fields(a,['id','repair_cost','repair_resources','failure_loss']); ids.append(name(a['id'])); costs.append(q(a['repair_cost'])); resources.append(vec(a['repair_resources'],m)); losses.append(q(a['failure_loss']))
    if len(set(ids))!=n: raise ValueError('duplicate asset')
    def integer(x,lo,hi):
        if type(x) is not int or not lo<=x<=hi: raise ValueError('integer threshold')
        return x
    k=integer(d.get('system_threshold',n),1,n); system=q(d.get('system_loss',0)); maxfail=integer(d.get('max_failed',n),0,n)
    worlds=seq(d['worlds'],1,64); wid=[]; p=[]; fails=[]
    for w in worlds:
        fields(w,['id','probability','unrepaired_failures']); wid.append(name(w['id'])); p.append(q(w['probability'])); f=seq(w['unrepaired_failures'],0,n)
        if len(set(map(name,f)))!=len(f) or not set(f)<=set(ids): raise ValueError('invalid failure set')
        fails.append(frozenset(ids.index(i) for i in f))
    if len(set(wid))!=len(wid) or sum(p)!=1 or min(p)<=0: raise ValueError('unique worlds and strictly positive normalized mass required')
    subsets=[frozenset(s) for j in range(n+1) for s in combinations(range(n),j)]
    loss_table=None
    if 'residual_loss' in d:
        if any(losses) or system or 'system_threshold' in d: raise ValueError('residual table replaces additive/system loss, not added to it')
        def key(f): return ','.join(sorted(ids[i] for i in f))
        needed={key(s) for s in subsets if any(s<=f for f in fails)}
        fields(d['residual_loss'],needed)
        loss_table={key(s):q(d['residual_loss'][key(s)]) for s in subsets if key(s) in needed}
        if loss_table.get('',0)!=0: raise ValueError('empty residual failure loss must be zero (incremental loss)')
    actions=[]
    for s in subsets:
        rc=[sum((resources[i][j] for i in s),F(0)) for j in range(m)]; cc=sum((costs[i] for i in s),F(0));
        rem=[w-s for w in fails]
        loss=[loss_table[key(f)] if loss_table is not None else sum((losses[i] for i in f),F(0))+system*(len(f)>=k) for f in rem]
        actions.append((s,rc,cc,rem,loss))
    plans=[]; seen={'none'}
    inspections=[{'id':'none','cost':0,'resources':[0]*m,'reports':{w:{'uninformative':1} for w in wid}}]+seq(d['inspections'],0,15)
    for index,ins in enumerate(inspections):
        fields(ins,['id','cost','resources','reports']); nid=name(ins['id']); cost=q(ins['cost']); ir=vec(ins['resources'],m)
        if index and nid in seen: raise ValueError('duplicate/reserved inspection id')
        seen.add(nid); table=ins['reports']; fields(table,wid)
        report_by=[]; reports=set()
        for w in wid:
            rd=table[w]
            if type(rd) is not dict or not 1<=len(rd)<=32: raise ValueError('report distribution')
            r={name(a):q(b) for a,b in rd.items()}
            if sum(r.values())!=1: raise ValueError('report distribution not normalized')
            reports.update(a for a,b in r.items() if b>0); report_by.append(r)
        if len(reports)>32: raise ValueError('too many report labels')
        if any(a>b for a,b in zip(ir,caps)):
            plans.append(dict(id=nid,feasible=False,reason='INSPECTION_EXCEEDS_CAPACITY')); continue
        feasible_actions=[a for a in actions if all(x+y<=z for x,y,z in zip(a[1],ir,caps))]
        expected=cost; policy=[]; feasible=True
        for report in sorted(reports):
            wts=[x*r.get(report,F(0)) for x,r in zip(p,report_by)]; mass=sum(wts)
            if not mass: continue
            opts=[]
            for s,rc,cc,rem,loss in feasible_actions:
                if any(wt and len(f)>maxfail for wt,f in zip(wts,rem)): continue
                joint=sum(wt*(cc+l) for wt,l in zip(wts,loss)); opts.append((joint,tuple(sorted(s)),rc,cc,rem,loss))
            if not opts:
                feasible=False; policy.append(dict(report=report,probability=mass,reason='NO_COMMON_FEASIBLE_REPAIR')); break
            joint,s,rc,cc,rem,loss=min(opts,key=lambda a:(a[0],a[1])); expected+=joint
            policy.append(dict(report=report,probability=mass,repair=[ids[i] for i in s],repair_resources=rc,repair_cost=cc,conditional_expected_outage_loss=sum(w*l for w,l in zip(wts,loss))/mass,conditional_expected_total=joint/mass,posterior={w:wt/mass for w,wt in zip(wid,wts) if wt}))
        plans.append(dict(id=nid,feasible=feasible,expected_total=expected if feasible else None,inspection_cost=cost,inspection_resources=ir,policy=policy))
    eligible=[r for r in plans if r['feasible']]
    best=min(eligible,key=lambda r:(r['expected_total'],r['id'])) if eligible else None
    return dict(status='EXACT_MENU_OPTIMUM' if best else 'INFEASIBLE_IN_DECLARED_MENU',best_inspection=best['id'] if best else None,expected_optimum=best['expected_total'] if best else None,plans=plans,assumption='Perfect selected repair removes potential failures in the stated window; no other failures, repair-induced changes or later periods are inferred.')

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
    except (ValueError,TypeError,ZeroDivisionError,KeyError,OSError) as e: sys.exit(str(e))
