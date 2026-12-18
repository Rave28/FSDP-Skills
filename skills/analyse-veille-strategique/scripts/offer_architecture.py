"""Finite, shared-capacity module portfolio synthesis with optional staged delivery.

Worlds jointly specify eligibility, quality and actual observation labels.
Quality may be nonmonotone; observations may be ambiguous or missing. No
hidden module independence, inferred demand, or automatic implementation.
New implementation informed by BML04's exposed development model.
"""
from itertools import product
from math import prod
from dynamic_policy import SearchLimit


def _id(x):return isinstance(x,str) and bool(x.strip())
def _nat(x):return type(x) is int and x>=0
def _ids(x):return isinstance(x,list) and bool(x) and all(_id(i) for i in x) and len(x)==len(set(x))
def _mask(x,n):return _nat(x) and x<1<<n

def _validate(m):
    fields={'units','modules','menus','costs','loads','budget','min_qualified','required_units','worlds','prefixes','baseline_resource','interim_resource'}
    if not isinstance(m,dict) or set(m)!=fields:raise ValueError('invalid architecture fields')
    if not _ids(m['units']) or not _ids(m['modules']) or len(m['units'])>4 or len(m['modules'])>5:raise ValueError('1..4 opportunities and 1..5 modules required')
    n,k=len(m['units']),len(m['modules'])
    def resource(r):return isinstance(r,dict) and set(r)=={'cost','load'} and all(_nat(x) for x in r.values())
    if not all(resource(m[x]) for x in ('budget','baseline_resource','interim_resource')):raise ValueError('explicit integer cost/load required')
    if not _nat(m['min_qualified']) or m['min_qualified']>n:raise ValueError('target count outside units')
    req=m['required_units']
    if not isinstance(req,list) or any(not _nat(i) or i>=n for i in req) or len(req)!=len(set(req)):raise ValueError('invalid protected units')
    if not isinstance(m['menus'],list) or len(m['menus'])!=n or any(not isinstance(a,list) or not a or any(not _mask(x,k) for x in a) or len(a)!=len(set(a)) for a in m['menus']):raise ValueError('distinct explicit per-unit masks required')
    for tag in ('costs','loads'):
        r=m[tag]
        if not isinstance(r,list) or len(r)!=n or any(not isinstance(a,list) or len(a)!=k or not all(_nat(x) for x in a) for a in r):raise ValueError(f'{tag}: resource per unit/module required')
    def alloc(a):return isinstance(a,(list,tuple)) and len(a)==n and all(_mask(x,k) and x in m['menus'][i] for i,x in enumerate(a))
    if not isinstance(m['prefixes'],list) or any(not alloc(a) or not any(a) for a in m['prefixes']) or len({tuple(a) for a in m['prefixes']})!=len(m['prefixes']):raise ValueError('nonempty distinct offered prefixes required')
    worlds=m['worlds']
    if not isinstance(worlds,list) or not 1<=len(worlds)<=64:raise ValueError('nonempty declared world set (max 64)')
    seen=set();keys={','.join(map(str,a)) for a in m['prefixes']}
    for w in worlds:
        if not isinstance(w,dict) or set(w)!={'id','baseline','eligible','qualified','forbidden','observations'} or not _id(w['id']) or w['id'] in seen or (w['baseline'] is not None and not _id(w['baseline'])):raise ValueError('invalid world id, baseline or fields')
        seen.add(w['id'])
        for tag in ('eligible','qualified'):
            a=w[tag]
            if not isinstance(a,list) or len(a)!=n or any(not isinstance(row,list) or any(not _mask(x,k) or x not in m['menus'][i] for x in row) or len(row)!=len(set(row)) for i,row in enumerate(a)):raise ValueError('invalid world mask table')
        if any(not set(w['qualified'][i])<=set(w['eligible'][i]) for i in range(n)):raise ValueError('qualification requires eligibility')
        if not isinstance(w['forbidden'],list) or any(not alloc(a) for a in w['forbidden']):raise ValueError('invalid explicit joint exclusions')
        if not isinstance(w['observations'],dict) or not set(w['observations'])<=keys or any(not _ids(v) for v in w['observations'].values()):raise ValueError('invalid joint observation labels')
        for a in m['prefixes']:
            if _eligible(w,a) and ','.join(map(str,a)) not in w['observations']:raise ValueError('each eligible offered prefix needs explicit observation outcomes; encode missing as a label')
    if prod(map(len,m['menus']))>4096:raise ValueError('outside bounded allocation grammar (4096)')
    return m


def _eligible(w,a):return all(x in w['eligible'][i] for i,x in enumerate(a)) and tuple(a) not in {tuple(b) for b in w['forbidden']}

def _qualified(m,w,a):
    q=[x in w['qualified'][i] for i,x in enumerate(a)]
    return _eligible(w,a) and sum(q)>=m['min_qualified'] and all(q[i] for i in m['required_units'])

def _resources(m,a,mode):
    base=mode in ('baseline','both');inter=mode in ('staged','both')
    return {r:sum(m[table][i][j] for i,x in enumerate(a) for j in range(len(m['modules'])) if x&(1<<j))+
              (m['baseline_resource'][r] if base else 0)+(m['interim_resource'][r] if inter else 0)
            for r,table in [('cost','costs'),('load','loads')]}

def _fits(m,r):return all(r[k]<=m['budget'][k] for k in ('cost','load'))
def _extends(a,p):return all(x&y==y for x,y in zip(a,p))

def _cells(m,mode):
    if mode not in ('fixed','baseline','staged','both'):raise ValueError('invalid mode')
    cells={};base=mode in ('baseline','both')
    for w in m['worlds']:
        if base and w['baseline'] is None:raise ValueError('unknown baseline; use explicit missing label if applicable')
        b=w['baseline'] if base else '*'
        cells.setdefault(b,[]).append(w)
    return cells

def _groups(cell,p):
    groups={};key=','.join(map(str,p))
    for w in cell:
        for y in w['observations'][key]:groups.setdefault(y,[]).append(w)
    return groups


def solve_offers(m,mode,max_evals=1000000):
    """Minimize worst total cost across worlds/labels. Load breaks local ties;
    reported worst_load is a witness, not a certified secondary global optimum.

    A staged mode must use one explicitly offered nonempty prefix, then an
    additive extension; fixed/baseline are genuine simpler comparators.
    Shared costs/load are charged per realized portfolio, with probe overhead.
    """
    _validate(m);cells=_cells(m,mode)
    if type(max_evals) is not int or max_evals<1:raise ValueError('positive search cap')
    inter=mode in ('staged','both');evals=0
    allocs=tuple(product(*(sorted(a) for a in m['menus'])))
    resources={a:_resources(m,a,mode) for a in allocs}
    def choose(cell,p):
        nonlocal evals
        best=None
        for a in allocs:
            evals+=1
            if evals>max_evals:raise SearchLimit
            r=resources[a]
            if _fits(m,r) and (p is None or _extends(a,p)) and all(_qualified(m,w,a) for w in cell):
                item=(r['cost'],r['load'],a)
                if best is None or item<best:best=item
        return best
    policy=[];worst=0;worst_load=0
    try:
        for b,cell in sorted(cells.items()):
            best=None
            for p in (sorted(map(tuple,m['prefixes'])) if inter else [None]):
                if p is not None:
                    if not _fits(m,resources[p]) or any(not _eligible(w,p) for w in cell):continue
                    groups=_groups(cell,p)
                else:groups={'*':cell}
                branches={};costs=[];loads=[]
                for y,g in sorted(groups.items()):
                    a=choose(g,p)
                    if a is None:break
                    costs.append(a[0]);loads.append(a[1]);branches[y]=list(a[2])
                else:
                    key=(max(costs),max(loads),tuple(p or ()))
                    if best is None or key<best[0]:best=(key,{'baseline':b,'prefix':list(p) if p is not None else None,'branches':branches})
            if best is None:return {'status':'INFEASIBLE_DECLARED_GRAMMAR','cost':None,'policy':None,'evaluations':evals,'obstructed_cell':b}
            worst=max(worst,best[0][0]);worst_load=max(worst_load,best[0][1]);policy.append(best[1])
    except SearchLimit:return {'status':'LIMIT_EXCEEDED','cost':None,'policy':None,'evaluations':evals}
    return {'status':'FEASIBLE','cost':worst,'worst_load':worst_load,'policy':policy,'evaluations':evals,'mode':mode,'scope':'finite declared masks, joint worlds, prefix menu and resource model'}


def replay_offers(m,mode,policy):
    _validate(m);cells=_cells(m,mode);inter=mode in ('staged','both')
    if not isinstance(policy,list) or any(not isinstance(r,dict) or set(r)!={'baseline','prefix','branches'} or not _id(r['baseline']) for r in policy):raise ValueError('invalid policy rows')
    if len(policy)!=len(cells) or {r['baseline'] for r in policy}!=set(cells):raise ValueError('missing or duplicate baseline cell')
    wc=wl=0;n=0
    for r in policy:
        cell=cells[r['baseline']];p=r['prefix']
        if inter:
            if not isinstance(p,list) or p not in m['prefixes'] or any(not _eligible(w,p) for w in cell) or not _fits(m,_resources(m,p,mode)):raise ValueError('unavailable prefix')
            groups=_groups(cell,p)
        else:
            if p is not None:raise ValueError('unexpected prefix')
            groups={'*':cell}
        if not isinstance(r['branches'],dict) or set(r['branches'])!=set(groups):raise ValueError('wrong observation branch coverage')
        for y,g in groups.items():
            a=r['branches'][y]
            if not isinstance(a,list) or len(a)!=len(m['units']) or any(type(x) is not int or x not in m['menus'][i] for i,x in enumerate(a)) or (p is not None and not _extends(a,p)) or not all(_qualified(m,w,a) for w in g):raise ValueError('final allocation not eligible, qualified or additive')
            z=_resources(m,a,mode)
            if not _fits(m,z):raise ValueError('shared resource violation')
            wc=max(wc,z['cost']);wl=max(wl,z['load']);n+=1
    return {'status':'FEASIBLE_WITNESS','worst_cost':wc,'worst_load':wl,'branches_checked':n}
