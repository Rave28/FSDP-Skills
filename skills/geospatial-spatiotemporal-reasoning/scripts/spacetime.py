"""Exact finite support certificates; standard library, no external actions."""
import json, sys
from collections import deque
from fractions import Fraction as F
from itertools import combinations


def req(ok, msg):
    if not ok:
        raise ValueError(msg)


def rational(x):
    req(type(x) in (str,int), 'rational must be integer or string')
    return F(x)


def slots(x):
    req(isinstance(x,list) and x and all(type(t) is int for t in x), 'invalid slots')
    req(len(set(x))==len(x), 'duplicate slots')
    return set(x)


def interval(x):
    return len(x)==max(x)-min(x)+1


def flow(W, v, H, cap):
    # Exact rational residual network, with separately owned nodes.
    n=len(W); T=sorted(set().union(*W)); source=('src',); sink=('sink',)
    residual={}; adjacency={}
    def add(a,b,c):
        residual[a,b]=c; residual[b,a]=F(0)
        adjacency.setdefault(a,[]).append(b); adjacency.setdefault(b,[]).append(a)
    total=sum(v,F(0)); amount=F(0)
    for i,(support,volume) in enumerate(zip(W,v)):
        add(source,('p',i),volume)
        for t in sorted(support): add(('p',i),('t',t),total)
    for t in T: add(('t',t),sink,cap if t in H else total)
    while amount<total:
        parent={source:None}; queue=deque([source])
        while queue and sink not in parent:
            a=queue.popleft()
            for b in adjacency.get(a,[]):
                if b not in parent and residual[a,b]>0:
                    parent[b]=a;queue.append(b)
        req(sink in parent, 'internal flow witness failure')
        b=sink; path=[]
        while b!=source:
            a=parent[b];path.append((a,b));b=a
        d=min(residual[e] for e in path)
        for a,b in path: residual[a,b]-=d;residual[b,a]+=d
        amount+=d
    alloc=[{t:residual[('t',t),('p',i)] for t in sorted(support)} for i,support in enumerate(W)]
    req(all(sum(a.values(),F(0))==vol and all(x>=0 for x in a.values()) for a,vol in zip(alloc,v)), 'witness conservation failure')
    req(all(sum(a.get(t,F(0)) for a in alloc)<=cap for t in H), 'witness peak failure')
    return alloc


def peak(m):
    H=slots(m['horizon']); dt=rational(m['slot_seconds']); req(dt>0, 'nonpositive slot_seconds')
    req(len(H)<=200,'horizon too large')
    packets=m['packets'];req(isinstance(packets,list) and 0<len(packets)<=200,'packet count out of scope')
    ids=[p['id'] for p in packets];req(all(isinstance(i,str) and i for i in ids) and len(set(ids))==len(ids),'duplicate or invalid packet ids')
    W=[slots(p['slots']) for p in packets]; v=[rational(p['volume']) for p in packets]
    req(all(x>=0 for x in v) and len(set().union(*W,H))<=1000,'negative volume or slot limit')
    coupling=m.get('coupling','independent_divisible');req(coupling in ('independent_divisible','outer_relaxation'),'unknown coupling')
    ordered=sorted(H)
    if interval(H) and all(interval(w) for w in W):
        family=(set(range(a,b+1)) for a in ordered for b in ordered if b>=a)
        method='interval_density'
    else:
        req(len(H)<=14,'noninterval exact subset mode limited to 14 horizon slots')
        family=(set(s) for k in range(1,len(H)+1) for s in combinations(ordered,k))
        method='subset_density'
    cap=F(-1); critical=None
    for S in family:
        value=sum((x for w,x in zip(W,v) if w<=S),F(0))/len(S)
        if value>cap:cap,critical=value,S
    upper=max(sum((x for w,x in zip(W,v) if t in w),F(0)) for t in H)
    alloc=flow(W,v,H,cap)
    return {'status':'EXACT_DECLARED_RELAXATION','coupling':coupling,'method':method,'min_peak_rate':str(cap/dt),'max_peak_rate':str(upper/dt),'critical_slots':sorted(critical),'critical_volume':str(cap*len(critical)),'witness':{i:{str(t):str(x) for t,x in a.items()} for i,a in zip(ids,alloc)},'physical_realizability':'NOT_ESTABLISHED'}


def lineage(m):
    train=m['train'];test=m['test']; req(isinstance(train,list) and train and isinstance(test,list) and test,'need nonempty train and test')
    ids=[r['id'] for r in train+test]; req(all(isinstance(i,str) and i for i in ids) and len(set(ids))==len(ids),'invalid/duplicate row ids')
    def roots(r):
        x=r['roots']
        if x is None:return set()
        req(isinstance(x,list) and x and all(isinstance(s,str) and s for s in x),'roots must be nonempty strings or null')
        return set(x)
    tr=[roots(r) for r in train];te=[roots(r) for r in test]; shared=set().union(*tr)&set().union(*te)
    unknown=[r['id'] for r in train+test if r['roots'] is None]
    result={'status':'DECLARED_LINEAGE_AUDIT','shared_roots':sorted(shared),'train_rows_sharing_test_roots':[r['id'] for r,s in zip(train,tr) if s&shared],'unknown_lineage_rows':unknown,'independence':'NOT_ESTABLISHED_BY_THIS_AUDIT'}
    if 'fit_cutoff' in m:
        cutoff=m['fit_cutoff'];req(type(cutoff) is int,'fit cutoff must be integer')
        for r in train:req(r.get('available_at') is None or type(r['available_at']) is int,'availability must be integer or null')
        result['late_train_rows']=[r['id'] for r in train if r.get('available_at') is not None and r['available_at']>cutoff]
        result['unknown_train_availability']=[r['id'] for r in train if r.get('available_at') is None]
    return result


def solve(m):
    req(isinstance(m,dict),'expected object')
    if m.get('mode')=='peak':return peak(m)
    if m.get('mode')=='lineage':return lineage(m)
    raise ValueError('unknown mode')


if __name__=='__main__':
    try:
        req(len(sys.argv)==2,'provide one JSON path')
        with open(sys.argv[1],encoding='utf-8') as f: m=json.load(f)
        print(json.dumps(solve(m),indent=2))
    except (ValueError,TypeError,KeyError,ZeroDivisionError,OSError,AttributeError) as e:
        print(json.dumps({'status':'INVALID_OR_UNSUPPORTED','reason':str(e)}));sys.exit(2)
