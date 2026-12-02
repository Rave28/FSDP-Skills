#!/usr/bin/env python3
"""Exact small passive-conductance inverse designs; not a continuum or fabrication solver."""
import argparse
from fractions import Fraction as F
from functools import lru_cache
import json
import re
import sys


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def fields(x, required, optional=()):
    require(type(x) is dict and set(required) <= x.keys() <= set(required)|set(optional),
            'missing or unexpected fields: '+', '.join(required))


def rat(x):
    require(type(x) in (str,int) and len(str(x)) <= 48 and
            re.fullmatch(r'-?[0-9]{1,16}(?:/[0-9]{1,10}|\.[0-9]{1,10})?',str(x)) is not None,
            'use bounded integer, fraction or decimal string')
    try:
        q=F(x)
    except (ValueError,ZeroDivisionError):
        raise ValueError('invalid rational') from None
    require(abs(q.numerator)<=10**16 and q.denominator<=10**10,'rational magnitude outside contract')
    return q


def nonnegative(x):
    q=rat(x); require(q>=0,'negative physical quantity'); return q


def ident(x):
    require(type(x) is str and 0<len(x)<=80 and x==x.strip(),'invalid identifier')
    return x


def listed(x,lo,hi,msg):
    require(type(x) is list and lo<=len(x)<=hi,msg); return x


def integer(x,lo,hi,msg):
    require(type(x) is int and lo<=x<=hi,msg); return x


def unique(xs,msg):
    require(len(set(xs))==len(xs),msg); return xs


def conductance(nodes,edges,s,t):
    """Dirichlet solution at unit terminal difference. Other nodes float."""
    adj={v:{} for v in nodes}
    for u,v,g in edges:
        if g:
            adj[u][v]=adj[u].get(v,F(0))+g
            adj[v][u]=adj[v].get(u,F(0))+g
    anchored={s,t}; stack=[s,t]
    while stack:
        for v in adj[stack.pop()]:
            if v not in anchored:anchored.add(v);stack.append(v)
    free=[v for v in nodes if v in anchored and v not in (s,t)]
    a=[[sum(adj[u].values(),F(0)) if u==v else -adj[u].get(v,F(0)) for v in free]+[adj[u].get(s,F(0))] for u in free]
    # Principal anchored Laplacian is positive definite; exact elimination.
    for i in range(len(free)):
        pivot=a[i][i]
        if pivot==0:raise ArithmeticError('unexpected singular anchored Laplacian')
        a[i]=[z/pivot for z in a[i]]
        for j in range(len(free)):
            if j!=i and a[j][i]:
                c=a[j][i];a[j]=[x-c*y for x,y in zip(a[j],a[i])]
    p={v:F(0) for v in nodes};p[s]=F(1);p.update({v:a[i][-1] for i,v in enumerate(free)})
    g=sum((w*(1-p[v]) for v,w in adj[s].items()),F(0))
    return g,p


def path_bank(d):
    fields(d,('mode','budget','failures','paths'))
    budget=nonnegative(d['budget']); raw=listed(d['paths'],1,100,'expected 1..100 independent paths')
    f=integer(d['failures'],0,len(raw),'invalid failure bound')
    paths=[]
    for p in raw:
        fields(p,('id','length','conductivity'))
        L=nonnegative(p['length']);k=nonnegative(p['conductivity'])
        require(L>0 and k>0,'length and conductivity must be positive')
        paths.append((L*L/k,ident(p['id'])))
    unique([x[1] for x in paths],'duplicate path')
    paths.sort();prefix=F(0);ratios=[]
    for i,(a,_) in enumerate(paths,1):
        prefix+=a
        if i>f:ratios.append((F(i-f)/prefix,i,prefix))
    best=max((x[0] for x in ratios),default=F(0))
    optimal=[i for r,i,_ in ratios if r==best]
    selected=optimal[0] if optimal and budget else 0
    g=budget/sum((a for a,_ in paths[:selected]),F(0)) if selected else F(0)
    allocation=[{'id':id_,'volume':str(a*g if i<selected else F(0)),'conductance':str(g if i<selected else F(0))} for i,(a,id_) in enumerate(paths)]
    return {'status':'ANALYTIC_OPTIMUM','selected_count':selected,'optimal_counts':optimal if budget else [],
            'nominal_conductance':str(selected*g),'worst_conductance':str(budget*best),
            'volume_used':str(budget if selected else F(0)),'worst_per_volume':str(best),
            'allocation':allocation,'prefix_efficiencies':[{'count':i,'efficiency':str(r)} for r,i,_ in ratios],
            'scope':'independent parallel paths, constant conductivity per path, freely allocated cross-sections, no parasitic transfer, any at most f whole-path outages'}


def laminate(d):
    """Exact fraction interval for an ideal two-phase laminate."""
    keys=('parallel_min','parallel_max','perpendicular_min','perpendicular_max')
    fields(d,('mode','material_a','material_b'),keys)
    require(any(k in d for k in keys),'at least one directional constraint required')
    a,b=[tuple(nonnegative(v) for v in listed(d[k],2,2,'material interval needs two endpoints')) for k in ('material_a','material_b')]
    require(0<a[0]<=a[1] and 0<b[0]<=b[1],'conductivity intervals must be positive and ordered')
    targets={k:nonnegative(d[k]) for k in keys if k in d}
    for direction in ('parallel','perpendicular'):
        lo=targets.get(direction+'_min');hi=targets.get(direction+'_max')
        require(lo is None or hi is None or lo<=hi,'reversed directional target')
    L,U=F(0),F(1);impossible=False;ineq=[]
    # All constraints written as c*f <= rhs. Monotonicity in each conductivity
    # makes the corresponding material box corner exact, also when intervals overlap.
    if 'parallel_min' in targets:ineq.append(('parallel_min',a[0]-b[0],a[0]-targets['parallel_min']))
    if 'parallel_max' in targets:ineq.append(('parallel_max',b[1]-a[1],targets['parallel_max']-a[1]))
    if 'perpendicular_min' in targets and targets['perpendicular_min']>0:
        ineq.append(('perpendicular_min',1/b[0]-1/a[0],1/targets['perpendicular_min']-1/a[0]))
    if 'perpendicular_max' in targets:
        v=targets['perpendicular_max']
        if v==0:impossible=True
        else:ineq.append(('perpendicular_max',1/a[1]-1/b[1],1/a[1]-1/v))
    for _,c,rhs in ineq:
        if c>0:U=min(U,rhs/c)
        elif c<0:L=max(L,rhs/c)
        elif rhs<0:impossible=True
    base={'inequalities':[{'target':k,'coefficient':str(c),'rhs':str(r)} for k,c,r in ineq],
          'scope':'ideal homogeneous isotropic positive phases, parallel/normal laminate effective conductivities, no interface resistance, independent material intervals'}
    if impossible or L>U:return {**base,'status':'NO_FRACTION_IN_LAMINATE_FAMILY','fraction_b_interval':None,'witness':None}
    x=L
    def parallel(i):return (1-x)*a[i]+x*b[i]
    def normal(i):return 1/((1-x)/a[i]+x/b[i])
    return {**base,'status':'FEASIBLE_FRACTION_INTERVAL','fraction_b_interval':[str(L),str(U)],
            'witness':{'fraction_b':str(x),'parallel_interval':[str(parallel(i)) for i in (0,1)],'perpendicular_interval':[str(normal(i)) for i in (0,1)]}}


def parse_network(d):
    mode=d['mode'];fields(d,('mode','nodes','edges','budget','scenarios')+(('choices',) if mode=='evaluate' else ()),('max_visits',) if mode=='design' else ())
    nodes=unique([ident(v) for v in listed(d['nodes'],2,12,'expected 2..12 nodes')],'duplicate node')
    budget=nonnegative(d['budget']);edges=[]
    for e in listed(d['edges'],1,18,'expected 1..18 edges'):
        fields(e,('id','u','v','options'));u=ident(e['u']);v=ident(e['v']);require(u in nodes and v in nodes and u!=v,'invalid edge endpoints')
        opts=[]
        for o in listed(e['options'],1,8,'expected 1..8 options per edge'):
            fields(o,('cost','lo','hi'));c,l,h=[nonnegative(o[k]) for k in ('cost','lo','hi')];require(l<=h,'reversed conductance interval');opts.append((c,l,h))
        edges.append((ident(e['id']),u,v,opts))
    edge_ids=unique([e[0] for e in edges],'duplicate edge id');sc=[]
    for a in listed(d['scenarios'],1,32,'expected 1..32 scenarios'):
        fields(a,('id','source','sink','disabled'),('min','max'));s,t=ident(a['source']),ident(a['sink']);require(s in nodes and t in nodes and s!=t,'invalid terminals')
        disabled=unique([ident(x) for x in listed(a['disabled'],0,len(edges),'invalid disabled list')],'duplicate disabled edge');require(set(disabled)<=set(edge_ids),'unknown disabled edge')
        require('min' in a or 'max' in a,'scenario must have a constraint');lo=nonnegative(a['min']) if 'min' in a else None;hi=nonnegative(a['max']) if 'max' in a else None
        require(lo is None or hi is None or lo<=hi,'reversed target interval')
        sc.append((ident(a['id']),s,t,frozenset(disabled),lo,hi))
    unique([x[0] for x in sc],'duplicate scenario id')
    return nodes,edges,budget,sc


def network(d):
    nodes,edges,budget,sc=parse_network(d)
    @lru_cache(maxsize=1024)
    def forward(s,t,gs):
        return conductance(nodes,[(e[1],e[2],g) for e,g in zip(edges,gs)],s,t)
    def flow(s,t,disabled,gs):
        return forward(s,t,tuple(F(0) if e[0] in disabled else g for e,g in zip(edges,gs)))
    def evaluate(choices):
        opts=[e[3][j] for e,j in zip(edges,choices)];cost=sum((o[0] for o in opts),F(0));results=[]
        for name,s,t,disabled,lo,hi in sc:
            l,pl=flow(s,t,disabled,[o[1] for o in opts]);h,ph=flow(s,t,disabled,[o[2] for o in opts]);ok=(lo is None or l>=lo) and (hi is None or h<=hi)
            results.append({'id':name,'interval':[str(l),str(h)],'passes':ok,'lower_potentials':{v:str(x) for v,x in pl.items()},'upper_potentials':{v:str(x) for v,x in ph.items()}})
        return {'choices':{e[0]:j for e,j in zip(edges,choices)},'cost':str(cost),'budget_met':cost<=budget,'feasible':cost<=budget and all(r['passes'] for r in results),'scenarios':results}
    scope='declared finite options, independent interval boxes per scenario, passive linear reciprocal conductances, ideal fixed terminal difference; no continuum or manufacturing validation'
    if d['mode']=='evaluate':
        c=d['choices'];require(type(c) is dict and set(c)=={e[0] for e in edges},'choices must name every edge');choices=[integer(c[e[0]],0,len(e[3])-1,'invalid option index') for e in edges];w=evaluate(choices)
        return {'status':'EVALUATED_FEASIBLE' if w['feasible'] else 'EVALUATED_INFEASIBLE','design':w,'scope':scope}
    cap=integer(d.get('max_visits',20000),1,100000,'invalid search cap');counts={'visited':0,'pruned_cost':0,'pruned_physics':0,'leaves':0};best=None;best_cost=None;stopped=False
    optlists=[e[3] for e in edges];costmin=[min(o[0] for o in os) for os in optlists];maxlo=[max(o[1] for o in os) for os in optlists];minhi=[min(o[2] for o in os) for os in optlists]
    def visit(choices,cost):
        nonlocal best,best_cost,stopped
        if counts['visited']>=cap:stopped=True;return
        counts['visited']+=1;depth=len(choices)
        optimistic_cost=cost+sum(costmin[depth:],F(0))
        if optimistic_cost>budget or (best_cost is not None and optimistic_cost>=best_cost):counts['pruned_cost']+=1;return
        fixed=[optlists[i][j] for i,j in enumerate(choices)]
        ls=[o[1] for o in fixed]+maxlo[depth:];hs=[o[2] for o in fixed]+minhi[depth:]
        # Componentwise optimistic bounds, not necessarily a jointly buildable design.
        for _,s,t,disabled,lo,hi in sc:
            if (lo is not None and flow(s,t,disabled,ls)[0]<lo) or (hi is not None and flow(s,t,disabled,hs)[0]>hi):
                counts['pruned_physics']+=1;return
        if depth==len(edges):
            counts['leaves']+=1;w=evaluate(choices)
            if w['feasible']:best=w;best_cost=cost
            return
        for j,o in sorted(enumerate(optlists[depth]),key=lambda z:(z[1][0],z[0])):
            visit(choices+[j],cost+o[0])
            if stopped:return
    visit([],F(0))
    return {'status':'SEARCH_LIMIT' if stopped else 'OPTIMAL_DISCRETE' if best is not None else 'NO_DESIGN_IN_SPACE','design':best,'counts':counts,'scope':scope}


def run(d):
    require(type(d) is dict and type(d.get('mode')) is str,'missing mode')
    if d['mode']=='path-bank':return path_bank(d)
    if d['mode']=='laminate':return laminate(d)
    if d['mode'] in ('design','evaluate'):return network(d)
    raise ValueError('unknown mode')


def unique_pairs(pairs):
    out={}
    for k,v in pairs:
        require(k not in out,'duplicate JSON key');out[k]=v
    return out


def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('input',nargs='?');a=ap.parse_args()
    try:
        if a.input:
            with open(a.input,'rb') as f:raw=f.read(2**20+1)
        else:raw=sys.stdin.buffer.read(2**20+1)
        require(len(raw)<=2**20,'input too large')
        d=json.loads(raw,object_pairs_hook=unique_pairs);print(json.dumps(run(d),indent=2))
    except (ValueError,TypeError,KeyError,OSError,ArithmeticError,RecursionError) as exc:
        print('INPUT_OR_COMPUTATION_ERROR: '+str(exc),file=sys.stderr);return 2
    return 0

if __name__=='__main__':sys.exit(main())
