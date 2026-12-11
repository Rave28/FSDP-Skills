"""Exact small fixed-panel acquisition preview, with optional one known erasure.
Caller-reviewed linear model; no observations, authority, device control, or statistical claim.
"""
from fractions import Fraction as F
from itertools import combinations, product
import json, hashlib, argparse
from pathlib import Path


def need(ok,msg):
    if not ok: raise ValueError(msg)


def rat(x):
    need(type(x) in (str,int), 'use exact rational strings or integers')
    q=F(x);need(max(q.numerator.bit_length(),q.denominator.bit_length())<=256,'rational size limit')
    return q


def dot(a,b): return sum((x*y for x,y in zip(a,b)),F(0))


def subsets(xs, maximum=None):
    xs=tuple(xs)
    for k in range((len(xs) if maximum is None else min(maximum,len(xs)))+1):
        yield from combinations(xs,k)


def solve(A,b,n):
    """Exact RREF; particular solution and nullspace basis, or None."""
    M=[list(row)+[v] for row,v in zip(A,b)];piv=[];i=0
    for j in range(n):
        k=next((k for k in range(i,len(M)) if M[k][j]),None)
        if k is None: continue
        M[i],M[k]=M[k],M[i];q=M[i][j];M[i]=[v/q for v in M[i]]
        for k in range(len(M)):
            if k!=i and M[k][j]:
                q=M[k][j];M[k]=[x-q*y for x,y in zip(M[k],M[i])]
        piv.append(j);i+=1
    if any(not any(row[:n]) and row[-1] for row in M):return None
    x=[F(0)]*n
    for k,j in enumerate(piv):x[j]=M[k][-1]
    ker=[]
    for j in range(n):
        if j in piv:continue
        v=[F(0)]*n;v[j]=F(1)
        for k,h in enumerate(piv):v[h]=-M[k][j]
        ker.append(v)
    return x,ker


def encode(x):
    if isinstance(x,F):return str(x)
    raise TypeError(type(x).__name__)


def pin(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()).hexdigest()


def analyse(model, erasures=0):
    """All jointly eligible subsets. Exact minimax radii and witness decoders.
    Finite menu, fixed nonadaptive acquisition; one *known* erasure optional.
    """
    need(type(erasures) is int and erasures in (0,1),'only zero or one known erasure')
    need(type(model.get('schema')) is int and model['schema']==1,'schema')
    binding=model['binding']; unit=model['unit']; proof=model['reviewed_model_pin']
    need(isinstance(binding,str) and binding.strip() and isinstance(unit,str) and unit.strip(),'binding/unit')
    need(isinstance(proof,str) and len(proof)==64 and all(c in '0123456789abcdef' for c in proof),'reviewed model pin required')
    axes=model['axes'];n=len(axes)
    need(1<=n<=4 and all(isinstance(k,str) and k for k in axes) and len(set(axes))==n,'axis limit or identity')
    rows=model['rows'];targets=model['targets']; ids=sorted(rows); goals=sorted(targets)
    need(1<=len(ids)<=8 and 1<=len(goals)<=6,'finite search limit (not infeasibility)')
    need(all(isinstance(k,str) and k for k in ids+goals),'record identity')
    H={};E={};T={};tol={}
    for k,v in rows.items():
        need(v['binding']==binding and v['unit']==unit,'row binding/unit mismatch')
        H[k]=tuple(map(rat,v['coefficients']));E[k]=rat(v['error'])
        need(len(H[k])==n and E[k]>0,'row dimensions or positive hard error')
    for k,v in targets.items():
        need(v['binding']==binding and v['unit']==unit,'target binding/unit mismatch')
        T[k]=tuple(map(rat,v['coefficients']));tol[k]=rat(v['tolerance'])
        need(len(T[k])==n and tol[k]>=0,'target dimensions/tolerance')
    menu=model['maximal_panels'];need(isinstance(menu,list) and menu,'explicit jointly eligible panels required')
    need(all(isinstance(p,list) and len(set(p))==len(p) and set(p)<=set(ids) for p in menu),'invalid offered panel')
    panels=sorted({p for m in menu for p in subsets(sorted(m))},key=lambda p:(len(p),p))
    # Cache all independent supports and all signed tight-set solutions once.
    supports=[];vertices={};dec={g:[] for g in goals}
    for p in subsets(ids,n):
        A=[H[k] for k in p];transpose=[[H[k][j] for k in p] for j in range(n)]
        ranktest=solve(transpose,[F(0)]*n,len(p))
        if ranktest[1]:continue
        supports.append(p)
        vertices[p]=[solve(A,[sgn*E[k] for sgn,k in zip(signs,p)],n)[0] for signs in product((-1,1),repeat=len(p))]
        for g in goals:
            s=solve(transpose,T[g],len(p))
            if s is not None:
                w=s[0];dec[g].append((sum((abs(x)*E[k] for k,x in zip(p,w)),F(0)),p,w))
    cache={}
    for p in panels:
        ps=set(p);valid=[q for q in supports if set(q)<=ps];r=max(map(len,valid))
        vs=[v for q in valid if len(q)==r for v in vertices[q] if all(abs(dot(H[k],v))<=E[k] for k in p)]
        need(bool(vs),'internal dual witness missing')
        results={}
        for g in goals:
            cand=[x for x in dec[g] if set(x[1])<=ps]
            if not cand:
                ker=solve([H[k] for k in p],[F(0)]*len(p),n)[1]
                v=next(v for v in ker if dot(T[g],v))
                results[g]={'status':'UNIDENTIFIABLE','radius':None,'null_direction':[str(x) for x in v]}
            else:
                radius,q,w=min(cand,key=lambda x:(x[0],x[1]));v=max(vs,key=lambda x:dot(T[g],x))
                need(dot(T[g],v)==radius,'internal primal-dual mismatch')
                results[g]={'status':'WITHIN_TOLERANCE' if radius<=tol[g] else 'OUTSIDE_TOLERANCE','radius':str(radius),'decoder':{k:str(z) for k,z in zip(q,w) if z},'dual_half_difference':[str(z) for z in v]}
        cache[p]=results
    out=[]
    for p in panels:
        outcomes=[p]+([tuple(k for k in p if k!=j) for j in p] if erasures else [])
        good=[g for g in goals if all(cache[q][g]['status']=='WITHIN_TOLERANCE' for q in outcomes)]
        out.append({'panel':list(p),'guaranteed_goals':good,'survivor_panels':[list(q) for q in outcomes]})
    full=[x['panel'] for x in out if x['guaranteed_goals']==goals];best=min(map(len,full),default=None)
    # Inclusion-minimal routes, not merely individually cheapest; preserve every relevant alternative.
    routes={g:[x['panel'] for x in out if g in x['guaranteed_goals'] and not any(g in y['guaranteed_goals'] and set(y['panel'])<set(x['panel']) for y in out)] for g in goals}
    return {'model_pin':pin(model),'erasures':erasures,'basis':'PROSPECTIVE_DECLARED_MODEL_ONLY','admission':'PLAN_ONLY','external_effects':'NONE','minimum_count':best,'optimal_panels':[p for p in full if len(p)==best], 'routes':routes,'panels':out,'certificates':[{'panel':list(p),'targets':cache[p]} for p in panels]}


def decode(model, report, panel, readings, goal):
    """Apply a checked prospective decoder to supplied values; does not admit observations.
    Recompute from model rather than trust editable report data.
    """
    need(report==analyse(model,report['erasures']),'stale or altered acquisition report')
    need(isinstance(panel,list) and len(set(panel))==len(panel) and set(readings)==set(panel),'exact surviving panel required')
    rec=next((r['targets'][goal] for r in report['certificates'] if r['panel']==sorted(panel)),None)
    need(rec is not None and rec['radius'] is not None,'no finite decoder')
    center=sum((rat(w)*rat(readings[k]) for k,w in rec['decoder'].items()),F(0));radius=rat(rec['radius'])
    return {'model_pin':report['model_pin'],'goal':goal,'panel':sorted(panel),'readings_pin':pin(readings),'center':str(center),'radius':str(radius),'interval':[str(center-radius),str(center+radius)],'admission':'CONDITIONAL_DECODER_OUTPUT_ONLY'}

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('model',type=Path);p.add_argument('--erasures',type=int,default=0);a=p.parse_args()
    print(json.dumps(analyse(json.loads(a.model.read_text()),a.erasures),indent=2,ensure_ascii=False))
