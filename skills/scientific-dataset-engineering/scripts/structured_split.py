#!/usr/bin/env python3
"""Exact finite two-fold lineage split, coverage repair, and parity diagnostic.
No data fitting, source discovery, or empirical independence certification."""
import argparse
from collections import defaultdict, deque
from itertools import product
import json
from pathlib import Path
import sys

SCOPE='Declared flattened immutable lineage IDs only; distinct blocks are not proof of statistical independence. No unobserved sources, time or spatial dependencies inferred.'
SIDES=('train','test')

def unique_object(pairs):
    result={}
    for k,v in pairs:
        if k in result: raise ValueError('duplicate JSON key')
        result[k]=v
    return result

def reject_constant(s): raise ValueError('nonfinite JSON constant')
def nonempty(x): return isinstance(x,str) and bool(x.strip())
def strings(x,empty=False):
    if not isinstance(x,list) or (not x and not empty) or not all(nonempty(s) for s in x) or len(x)!=len(set(x)): raise ValueError('expected distinct nonempty strings')
    return x

def check_keys(o,required,optional=()):
    if not isinstance(o,dict) or not set(required)<=set(o) or set(o)-set(required)-set(optional): raise ValueError('unexpected/missing object fields')

def rows_input(d):
    rows=d.get('rows');seen=set();groups=set()
    if not isinstance(rows,list) or not 1<=len(rows)<=300: raise ValueError('rows limit 1..300')
    for r in rows:
        check_keys(r,('id','groups','side','stratum','weight'))
        if not nonempty(r['id']) or r['id'] in seen: raise ValueError('invalid/duplicate row id')
        seen.add(r['id'])
        strings(r['groups'])
        if any(':' not in g or not all(p.strip() for p in g.split(':',1)) for g in r['groups']): raise ValueError('namespaced group required')
        groups.update(r['groups'])
        if r['side'] not in ('free',)+SIDES or not nonempty(r['stratum']): raise ValueError('invalid side/stratum')
        if type(r['weight']) is not int or not 1<=r['weight']<=10**9: raise ValueError('weight integer 1..1e9 required')
    if len(groups)>300 or sum(len(r['groups']) for r in rows)>2000: raise ValueError('group/incidence size cap')
    return rows,sorted(groups)

def components(rows,groups):
    parent={g:g for g in groups}
    def find(g):
        while parent[g]!=g:
            parent[g]=parent[parent[g]];g=parent[g]
        return g
    for r in rows:
        a=r['groups'][0]
        for g in r['groups'][1:]: parent[find(g)]=find(a)
    out=defaultdict(list)
    for r in rows:out[find(r['groups'][0])].append(r)
    return sorted(out.values(),key=lambda c:min(r['id'] for r in c))

def pins(rows):
    roots={s:set() for s in SIDES}
    for r in rows:
        if r['side']!='free':roots[r['side']].update(r['groups'])
    return roots

def graph(d):
    check_keys(d,('mode','rows'))
    if d['mode']!='quarantine': raise ValueError('certificate requires quarantine mode')
    rows,groups=rows_input(d)
    pin=pins(rows)
    # node 0 source; node 1 sink; then roots; then two nodes for each optional row
    gi={g:i+2 for i,g in enumerate(groups)}
    big=1+sum(r['weight'] for r in rows if r['side']=='free')
    arcs=[]
    for g in sorted(pin['train']):arcs.append((0,gi[g],big))
    for g in sorted(pin['test']):arcs.append((gi[g],1,big))
    n=2+len(groups)
    for r in rows:
        if r['side']!='free': continue
        a,b=n,n+1;n+=2
        arcs.append((a,b,r['weight']))
        for g in r['groups']:
            arcs.append((gi[g],a,big));arcs.append((b,gi[g],big))
    return rows,gi,pin,n,arcs,big

def maxflow(n,arcs):
    adj=[[] for _ in range(n)];cap=[];dest=[]
    for u,v,c in arcs:
        i=len(cap);adj[u].append(i);adj[v].append(i+1);dest.extend((v,u));cap.extend((c,0))
    value=0
    while True:
        prev=[-1]*n;prev[0]=-2;q=deque([0])
        while q and prev[1]==-1:
            u=q.popleft()
            for e in adj[u]:
                v=dest[e]
                if cap[e]>0 and prev[v]==-1:prev[v]=e;q.append(v)
        if prev[1]==-1:break
        path=[];v=1
        while v!=0:
            e=prev[v];path.append(e);v=dest[e^1]
        d=min(cap[e] for e in path)
        for e in path:cap[e]-=d;cap[e^1]+=d
        value+=d
    # last unsuccessful search visited exactly source-side residual component
    return value,[c-cap[2*i] for i,(_,_,c) in enumerate(arcs)],[i for i,e in enumerate(prev) if e!=-1]

def assignments(rows,gs):
    retained={s:[] for s in SIDES};quarantine=[]
    for r in rows:
        ss={gs[g] for g in r['groups']}
        if len(ss)==1:
            side=next(iter(ss))
            if r['side'] not in ('free',side): raise ValueError('anchor assigned wrong fold')
            retained[side].append(r['id'])
        else:
            if r['side']!='free': raise ValueError('mandatory row split')
            quarantine.append(r['id'])
    return {s:sorted(retained[s]) for s in SIDES},sorted(quarantine)

def quarantine(d):
    rows,gi,pin,n,arcs,big=graph(d)
    overlap=sorted(pin['train']&pin['test'])
    if overlap:return {'status':'ANCHORS_CONFLICT','shared_roots':overlap,'scope':SCOPE}
    val,flows,cut=maxflow(n,arcs);C=set(cut)
    gs={g:'train' if i in C else 'test' for g,i in gi.items()}
    folds,discard=assignments(rows,gs)
    result={'status':'OPTIMAL_IN_MODEL','loss':val,'folds':folds,'quarantined':discard,'root_sides':gs,'certificate':{'flows':flows,'source_side':cut},'scope':SCOPE+' Two anchored folds; no quotas.'}
    if val>=big or not check_certificate(d,result):raise RuntimeError('internal certificate failure')
    return result

def check_certificate(d,r):
    """Rebuild graph, verify primal flow and cut and actual row assignment; no maxflow."""
    try:
        rows,gi,pin,n,arcs,big=graph(d)
        overlap=sorted(pin['train']&pin['test'])
        if r['status']=='ANCHORS_CONFLICT':return bool(overlap) and r['shared_roots']==overlap
        if overlap or r['status']!='OPTIMAL_IN_MODEL':return False
        val=r['loss'];cert=r['certificate'];flows=cert['flows'];cut=cert['source_side']
        if type(val) is not int or not 0<=val<big or not isinstance(flows,list) or len(flows)!=len(arcs):return False
        if not isinstance(cut,list) or not all(type(x) is int and 0<=x<n for x in cut) or len(cut)!=len(set(cut)):return False
        C=set(cut)
        if 0 not in C or 1 in C:return False
        balances=[0]*n
        for (u,v,c),f in zip(arcs,flows):
            if type(f) is not int or not 0<=f<=c:return False
            balances[u]+=f;balances[v]-=f
        if balances!=[val,-val]+[0]*(n-2):return False
        if sum(c for u,v,c in arcs if u in C and v not in C)!=val:return False
        gs={g:'train' if i in C else 'test' for g,i in gi.items()}
        folds,discard=assignments(rows,gs)
        return r['root_sides']==gs and r['folds']==folds and r['quarantined']==discard and sum(x['weight'] for x in rows if x['id'] in discard)==val
    except (KeyError,TypeError,ValueError,IndexError,AttributeError):return False

def coverage(d):
    check_keys(d,('mode','rows','quotas'),('new_strata',))
    rows,groups=rows_input(d);quotas=d['quotas'];allowed=set(strings(d.get('new_strata',[]),True))
    if not isinstance(quotas,dict) or set(quotas)-set(SIDES):raise ValueError('quotas fold names')
    Q={}
    for s,ss in quotas.items():
        if not isinstance(ss,dict):raise ValueError('quota map')
        for k,v in ss.items():
            if not nonempty(k) or type(v) is not int or not 0<=v<=300:raise ValueError('quota integer 0..300')
            Q[s,k]=v
    if len(Q)>40:raise ValueError('at most 40 fold-stratum quotas')
    comps=components(rows,groups);fixed=[];strata=[];free=[]
    for i,c in enumerate(comps):
        ss={r['side'] for r in c if r['side']!='free'}
        if len(ss)>1:return {'status':'ANCHORS_CONFLICT','component_rows':sorted(r['id'] for r in c),'scope':SCOPE}
        fixed.append(next(iter(ss)) if ss else None)
        if not ss:free.append(i)
        strata.append(set(r['stratum'] for r in c))
    if len(free)>18:return {'status':'SEARCH_LIMIT','free_components':len(free),'scope':SCOPE}
    # Enumerate complete partitions, count each original block once per stratum.
    best=None;chosen=None;counts_best=None;def_best=None;examined=0;without=0
    for bits in product(SIDES,repeat=len(free)):
        ss=fixed.copy()
        for i,s in zip(free,bits):ss[i]=s
        count=defaultdict(int)
        for s,st in zip(ss,strata):
            for a in st:count[s,a]+=1
        deficits={k:max(0,q-count[k]) for k,q in Q.items()}
        examined+=1
        if not any(deficits.values()):without+=1
        if any(v and a not in allowed for (s,a),v in deficits.items()):continue
        loss=sum(deficits.values())
        if best is None or loss<best:
            best=loss;chosen=ss;counts_best=dict(count);def_best=deficits
    base={'scope':SCOPE+' All rows retained; unlimited fresh one-stratum one-fold blocks only in named allowed strata; no cross-stratum acquisition, no budget coupling.','components':len(comps),'free_components':len(free),'assignments_examined':examined,'feasible_without_new':without}
    if best is None:return dict(base,status='INFEASIBLE_IN_MODEL')
    folds={s:sorted(r['id'] for a,c in zip(chosen,comps) if a==s for r in c) for s in SIDES}
    return dict(base,status='OPTIMAL_IN_MODEL',new_blocks=best,folds=folds,component_rows=[sorted(r['id'] for r in c) for c in comps],component_sides=chosen,quota_counts=[{'side':s,'stratum':a,'existing_blocks':counts_best.get((s,a),0),'new_blocks':def_best[s,a]} for s,a in sorted(Q)])

def parity_predictions(d):
    check_keys(d,('mode','edges','queries'))
    edges=d['edges'];queries=d['queries']
    if not isinstance(edges,list) or len(edges)>5000 or not isinstance(queries,list) or len(queries)>5000:raise ValueError('parity input cap')
    adj=defaultdict(list)
    for e in edges:
        if not isinstance(e,list) or len(e)!=3 or not all(nonempty(v) for v in e[:2]) or type(e[2]) is not int or e[2] not in (0,1):raise ValueError('bad parity edge')
        a,b,y=e;adj[a].append((b,y));adj[b].append((a,y))
    for q in queries:
        if not isinstance(q,list) or len(q)!=2 or not all(nonempty(v) for v in q):raise ValueError('bad query')
        for v in q:adj[v] # include isolated sources
    labels={};components={}
    for i in adj:
        if i in labels:continue
        labels[i]=0;components[i]=i;queue=deque([i])
        while queue:
            u=queue.popleft()
            for v,y in adj[u]:
                proposed=labels[u]^y
                if v in labels:
                    if labels[v]!=proposed:return {'status':'INCONSISTENT_LABEL_LAW','conflicting_edge':[u,v,y]}
                else:labels[v]=proposed;components[v]=i;queue.append(v)
    return {'status':'EXACT_CONDITIONAL_LAW','predictions':[labels[a]^labels[b] if components[a]==components[b] else None for a,b in queries],'scope':'Exact XOR source law with unrestricted binary source bits, known identities, consistent training labels, invariant regime. Null means both labels possible, not estimated probability.'}

def solve(d):
    if not isinstance(d,dict):raise ValueError('JSON object required')
    m=d.get('mode')
    if m=='quarantine':return quarantine(d)
    if m=='coverage':return coverage(d)
    if m=='parity':return parity_predictions(d)
    raise ValueError('unknown mode')

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('input',type=Path);p.add_argument('--check',type=Path,help='verify quarantine certificate without solving');a=p.parse_args()
    try:
        load=lambda p:json.loads(p.read_text(encoding='utf-8'),object_pairs_hook=unique_object,parse_constant=reject_constant)
        d=load(a.input)
        if a.check:
            ok=check_certificate(d,load(a.check));print(json.dumps({'verified':ok}));return 0 if ok else 1
        print(json.dumps(solve(d),indent=2,ensure_ascii=False));return 0
    except (OSError,ValueError,TypeError,KeyError,RecursionError) as e:
        print('Invalid input: '+str(e),file=sys.stderr);return 2
if __name__=='__main__':sys.exit(main())
