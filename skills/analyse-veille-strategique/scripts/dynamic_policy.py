"""Exact bounded robust evidence policies on a declared finite transition model.

A new, portable implementation of the BML05-style operation/terminal contract;
not a byte-identical recovery of the historical BML05 or E4 engines. Public
integer cost/time/load; one-use operations; explicit nondeterministic observation
and successor pairs. No probabilities, external actions, or inferred authority.
"""
from functools import lru_cache
from itertools import permutations
from math import factorial


class SearchLimit(Exception):
    """A computational cap was reached, not an infeasibility certificate."""


def _id(x):
    return isinstance(x, str) and bool(x.strip())


def _nat(x):
    return type(x) is int and x >= 0


def _unique_ids(xs):
    return isinstance(xs, list) and all(_id(x) for x in xs) and len(xs) == len(set(xs))


def validate(m):
    required = {'states', 'initial', 'operations', 'terminals', 'deadline', 'capacity'}
    if not isinstance(m, dict) or not required <= m.keys() or set(m)-required-{'scope','objective','unit'}:
        raise ValueError('invalid model fields')
    states, initial, ops, terms = (m[k] for k in ('states','initial','operations','terminals'))
    if not all(isinstance(x, dict) and all(_id(k) for k in x) for x in (states,ops,terms)):
        raise ValueError('state, operation and terminal maps required')
    if not states or not _unique_ids(initial) or not initial or not set(initial) <= set(states):
        raise ValueError('nonempty initial support of known, distinct states required')
    if len(states)>256 or len(ops)>10 or len(terms)>256:
        raise ValueError('outside declared model size (256 states, 10 operations, 256 terminals)')
    if set(ops)&set(terms) or not all(_nat(m[k]) for k in ('deadline','capacity')):
        raise ValueError('disjoint action ids and integer resource budgets required')
    for name,row in list(ops.items())+list(terms.items()):
        if not isinstance(row,dict) or set(row)!={'cost','time','load'} or not all(_nat(v) for v in row.values()) or row['time']==0:
            raise ValueError(f'{name}: public nonnegative integer resources, positive time required')
    for name,row in states.items():
        if not isinstance(row,dict) or set(row)!={'observe','terminal'}:
            raise ValueError(f'{name}: invalid state')
        if not _unique_ids(row['terminal']) or not set(row['terminal'])<=set(terms) or not isinstance(row['observe'],dict):
            raise ValueError(f'{name}: invalid terminal or observation map')
        for a,edges in row['observe'].items():
            if a not in ops or not isinstance(edges,list) or not edges:
                raise ValueError(f'{name}: unknown operation or missing outcomes')
            if any(not isinstance(e,(list,tuple)) or len(e)!=2 or not _id(e[0]) or not _id(e[1]) or e[1] not in states for e in edges):
                raise ValueError(f'{name}: invalid observation/successor pair')
            if len(edges)!=len({tuple(e) for e in edges}):
                raise ValueError(f'{name}: duplicate transition')
    return m


def _order(m, order):
    if order is None:
        return None
    if not isinstance(order,(list,tuple)) or not all(_id(x) for x in order) or len(set(order))!=len(order) or not set(order)<=m['operations'].keys():
        raise ValueError('fixed order must be a distinct subset of operations')
    return tuple(order)


def _fits(r,t,l):
    return r['time']<=t and r['load']<=l


def solve(m, order=None, max_nodes=100000):
    """Minimize worst total cost. order=None adaptive, [] direct, fixed sequence otherwise.

    Fixed orders allow observation-dependent terminal stopping, but no skipping
    the next probe. The solver never supplies an implicit HOLD terminal.
    """
    validate(m);order=_order(m,order)
    if type(max_nodes) is not int or max_nodes<1: raise ValueError('positive max_nodes')
    S,O,T=m['states'],m['operations'],m['terminals'];nodes=0

    @lru_cache(None)
    def dp(cell,t,l,remaining):
        nonlocal nodes
        nodes+=1
        if nodes>max_nodes:raise SearchLimit
        best=None
        common=set(S[cell[0]]['terminal'])
        for s in cell[1:]:common.intersection_update(S[s]['terminal'])
        for a in sorted(common):
            r=T[a]
            if _fits(r,t,l) and (best is None or r['cost']<best[0]):
                best=(r['cost'],{'terminal':a})
        offered=remaining if order is None else remaining[:1]
        for a in offered:
            r=O[a]
            if not _fits(r,t,l) or any(a not in S[s]['observe'] for s in cell):continue
            groups={}
            for s in cell:
                for y,next_s in S[s]['observe'][a]:groups.setdefault(y,set()).add(next_s)
            left=tuple(x for x in remaining if x!=a)
            branches={};values=[]
            for y,g in sorted(groups.items()):
                child=dp(tuple(sorted(g)),t-r['time'],l-r['load'],left)
                if child is None:break
                values.append(child[0]);branches[y]=child[1]
            else:
                cost=r['cost']+max(values)
                if best is None or cost<best[0]:best=(cost,{'operation':a,'branches':branches})
        return best
    try:
        r=dp(tuple(sorted(m['initial'])),m['deadline'],m['capacity'],tuple(sorted(O)) if order is None else order)
    except SearchLimit:
        return {'status':'LIMIT_EXCEEDED','cost':None,'policy':None,'nodes':nodes}
    return {'status':'FEASIBLE' if r is not None else 'INFEASIBLE_DECLARED_MODEL',
            'cost':None if r is None else r[0],'policy':None if r is None else r[1],'nodes':nodes}


def best_fixed(m,max_orders=10000,max_nodes=100000):
    """Exact best fixed full order with early stopping, within explicit caps.

    Any shorter offered sequence is a prefix of a full order and can stop at
    the same terminal. Therefore full permutations suffice in this model.
    """
    validate(m)
    if not _nat(max_orders) or not _nat(max_nodes) or max_nodes<1:raise ValueError('invalid search cap')
    total=factorial(len(m['operations']))
    if total>max_orders:return {'status':'LIMIT_EXCEEDED','cost':None,'policy':None,'order':None,'orders_checked':0,'orders_required':total}
    best=None;count=0;nodes=0
    for order in permutations(sorted(m['operations'])):
        if nodes>=max_nodes:
            return {'status':'LIMIT_EXCEEDED','cost':None,'policy':None,'order':None,'orders_checked':count,'orders_required':total}
        r=solve(m,order,max_nodes=max_nodes-nodes);nodes+=r['nodes']
        if r['status']=='LIMIT_EXCEEDED':
            return {'status':'LIMIT_EXCEEDED','cost':None,'policy':None,'order':None,'orders_checked':count,'orders_required':total}
        count+=1
        if r['status']=='FEASIBLE' and (best is None or r['cost']<best['cost']):best=dict(r,order=list(order))
    return dict(best or {'status':'INFEASIBLE_DECLARED_MODEL','cost':None,'policy':None,'order':None},orders_checked=count,orders_required=total,total_nodes=nodes)


def replay(m,policy,order=None,max_nodes=100000):
    """Recompute all observation-history obligations from a submitted policy.

    Validate exact branch coverage, common eligibility, no repeat/skip and path
    budgets. No asserts (checks remain active under Python -O). The witness
    establishes feasibility and the exact declared worst cost, not model truth.
    """
    validate(m);order=_order(m,order)
    if type(max_nodes) is not int or max_nodes<1:raise ValueError('positive max_nodes')
    S=m['states'];ops=m['operations'];terms=m['terminals'];nodes=0;leaf_count=0
    worst_cost=-1;worst_time=0;worst_load=0;witness=None
    def visit(cell,p,c,t,l,used,history):
        nonlocal nodes,leaf_count,worst_cost,worst_time,worst_load,witness
        nodes+=1
        if nodes>max_nodes:raise SearchLimit('replay cap')
        if not isinstance(p,dict):raise ValueError('policy node must be a map')
        if set(p)=={'terminal'}:
            a=p['terminal']
            if not _id(a) or a not in terms or any(a not in S[s]['terminal'] for s in cell):raise ValueError('terminal not common to compatible states')
            r=terms[a];nc,nt,nl=c+r['cost'],t+r['time'],l+r['load']
            if nt>m['deadline'] or nl>m['capacity']:raise ValueError('terminal exceeds path resources')
            leaf_count+=1
            if nc>worst_cost:worst_cost=nc;witness=history+[{'terminal':a,'compatible_states':sorted(cell)}]
            worst_time=max(worst_time,nt);worst_load=max(worst_load,nl)
            return
        if set(p)!={'operation','branches'} or not isinstance(p['branches'],dict):raise ValueError('invalid operation node')
        a=p['operation']
        if not _id(a) or a not in ops or a in used or any(a not in S[s]['observe'] for s in cell):raise ValueError('operation not jointly available or repeated')
        if order is not None and (len(used)>=len(order) or a!=order[len(used)]):raise ValueError('fixed order violated')
        r=ops[a];nc,nt,nl=c+r['cost'],t+r['time'],l+r['load']
        if nt>m['deadline'] or nl>m['capacity']:raise ValueError('operation exceeds path resources')
        # Directly collect every possible transition; never choose an observation
        # or a latent successor on behalf of the policy.
        labels={y for s in cell for y,_ in S[s]['observe'][a]}
        if set(p['branches'])!=labels:raise ValueError('missing or extra observation branch')
        for y in sorted(labels):
            successors={z for s in cell for label,z in S[s]['observe'][a] if label==y}
            visit(successors,p['branches'][y],nc,nt,nl,used|{a},history+[{'operation':a,'observation':y}])
    visit(set(m['initial']),policy,0,0,0,set(),[])
    return {'status':'FEASIBLE_WITNESS','worst_cost':worst_cost,'worst_time':worst_time,'worst_load':worst_load,'observation_leaves':leaf_count,'nodes':nodes,'worst_cost_history':witness}


def check_projection(m,mapping):
    """Check a strong future-preserving state quotient for this exact model.

    Every fiber must have equal terminal eligibility and equal observation-
    labeled successor-class sets for every available operation. Public action
    costs/time/load are already shared. This is sufficient for preserving the
    DP; not necessary for a narrower query-specific reduction.
    """
    validate(m)
    if not isinstance(mapping,dict) or set(mapping)!=set(m['states']) or not all(_id(v) for v in mapping.values()):raise ValueError('complete explicit state mapping required')
    def signature(row):
        return (frozenset(row['terminal']),{a:frozenset((y,mapping[z]) for y,z in edges) for a,edges in row['observe'].items()})
    seen={}
    for s,row in sorted(m['states'].items()):
        k=mapping[s];sig=signature(row)
        if k in seen and seen[k][1]!=sig:return {'valid':False,'class':k,'counterexample':[seen[k][0],s],'reason':'terminal or future observation/transition distinctions differ'}
        seen[k]=(s,sig)
    return {'valid':True,'classes':len(seen),'states':len(mapping),'scope':'declared transition, observation, terminal and public-resource semantics only'}


def quotient_model(m,mapping):
    from copy import deepcopy
    report=check_projection(m,mapping)
    if not report['valid']:raise ValueError(str(report))
    q=deepcopy(m);q['states']={}
    for s,row in sorted(m['states'].items()):
        k=mapping[s]
        if k not in q['states']:
            q['states'][k]={'terminal':sorted(row['terminal']), 'observe':{a:[list(e) for e in sorted({(y,mapping[z]) for y,z in edges})] for a,edges in row['observe'].items()}}
    q['initial']=sorted({mapping[s] for s in m['initial']})
    return q


# V1.5: keep both exact model contracts. Do not coerce rational costs to
# integers, confuse a horizon with a deadline, or infer omitted resources.
from dynamic_policy_e4 import solve as solve_rational_horizon
solve_bounded = solve


def solve(m, order=None, max_nodes=100000):
    """Dispatch only on the declared schema, retaining each original result API."""
    if isinstance(m, dict) and 'horizon' in m:
        if set(m) & {'operations','terminals','deadline','capacity'}:
            raise ValueError('mixed rational-horizon and bounded-resource schemas')
        if order is not None or max_nodes != 100000:
            raise ValueError('fixed order and node cap belong to the bounded-resource contract')
        return solve_rational_horizon(m)
    return solve_bounded(m, order=order, max_nodes=max_nodes)
