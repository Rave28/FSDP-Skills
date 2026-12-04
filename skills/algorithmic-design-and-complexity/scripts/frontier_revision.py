"""Finite revision-aware witness certificates. Trusted caller provides complete
current candidate specs, semantic evaluator key, and sound lower bounds.
No assertion about source authenticity, authorization or native Skill behavior.
A deferred cell is never treated as infeasible or exact in a later revision.
"""
import hashlib
import itertools
import json


def fingerprint(x):
    return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()


def checked_value(v):
    if v is not None and type(v) is not int:
        raise ValueError('exact integer score or None (infeasible) required')
    return v


def validate(matrix, evaluator_key, revision):
    if not isinstance(evaluator_key,str) or not evaluator_key or not isinstance(revision,str) or not revision:
        raise ValueError('explicit evaluator and revision required')
    if not isinstance(matrix,dict) or not matrix: raise ValueError('nonempty query family required')
    for q,row in matrix.items():
        if not isinstance(q,str) or not q or not isinstance(row,dict):raise ValueError('invalid query')
        if any(not isinstance(p,str) or not p for p in row):raise ValueError('invalid candidate')


def build(matrix, evaluate, evaluator_key, revision):
    return revise(None,matrix,evaluate,lambda s:None,evaluator_key,revision)


def revise(old,matrix,evaluate,lower_bound,evaluator_key,revision,*,force_full=False):
    validate(matrix,evaluator_key,revision)
    old_cells=old['cells'] if old and old['evaluator']==evaluator_key and not force_full else {}
    cells={}; winners={}; evals=reused=deferred=0
    for q,row in sorted(matrix.items()):
        current={}; pending=[]; best=None
        for p,spec in sorted(row.items()):
            fp=fingerprint([evaluator_key,q,p,spec]);prev=old_cells.get(q,{}).get(p)
            if prev and prev['kind']=='exact' and prev['fingerprint']==fp:
                v=checked_value(prev['value']);reused+=1
                current[p]={'kind':'exact','fingerprint':fp,'value':v}
                if v is not None and (best is None or (v,p)<best):best=(v,p)
            else:
                bound=None if force_full else lower_bound(spec)
                if bound is not None and type(bound) is not int:raise ValueError('invalid lower bound')
                pending.append((bound,p,fp,spec))
        # Unknown lower bound first; finite bounds use deterministic tie key.
        pending.sort(key=lambda x:(x[0] is not None,x[0] if x[0] is not None else 0,x[1]))
        for bound,p,fp,spec in pending:
            if best is not None and bound is not None and (bound,p)>=best:
                deferred+=1;current[p]={'kind':'deferred','fingerprint':fp,'lower':bound}
                continue
            v=checked_value(evaluate(spec));evals+=1
            if v is not None and bound is not None and v<bound:raise ValueError('observed lower bound violated')
            current[p]={'kind':'exact','fingerprint':fp,'value':v}
            if v is not None and (best is None or (v,p)<best):best=(v,p)
        winners[q]=best;cells[q]=current
    assert evals+reused+deferred==sum(map(len,matrix.values()))
    return {'evaluator':evaluator_key,'revision':revision,'matrix_pin':fingerprint(matrix),
            'cells':cells,'winners':winners,'portfolio':sorted({w[1] for w in winners.values() if w is not None}),
            'evaluations':evals,'reused':reused,'deferred':deferred}


def dominance(order,supports,old=None):
    """Maintain exact dominance relation for independent fixed strict order.
    Pair reuse only if both complete support sets and relative order unchanged.
    This still scans all unordered pairs; pair_checks counts fresh containment
    computations, not total time or cost. Store all domination edges (O(m^2)).
    """
    if len(set(order))!=len(order) or set(order)!=set(supports):raise ValueError('order/support mismatch')
    if any(not isinstance(p,str) for p in order):raise ValueError('IDs must be strings')
    s={p:frozenset(supports[p]) for p in order};rank={p:i for i,p in enumerate(order)}
    old_rank={p:i for i,p in enumerate(old['order'])} if old else {}
    old_s={p:frozenset(v) for p,v in old['supports'].items()} if old else {}
    old_edges={tuple(e) for e in old['edges']} if old else set()
    edges=[];checks=reused=0
    for a,b in itertools.combinations(order,2):
        # a strictly preferred to b; empty support handled separately at selection.
        if a in old_rank and b in old_rank and old_s[a]==s[a] and old_s[b]==s[b] and old_rank[a]<old_rank[b]:
            reused+=1;ok=(a,b) in old_edges
        else:
            checks+=1;ok=bool(s[b]) and s[b]<=s[a]
        if ok:edges.append((a,b))
    blocked={b for a,b in edges}
    return {'order':list(order),'supports':{p:sorted(s[p]) for p in order},'edges':sorted(edges),
            'frontier':[p for p in order if s[p] and p not in blocked],
            'pair_checks':checks,'pairs_reused':reused}


def check_certificate(receipt,matrix,lower_bound,evaluator_key,revision):
    """Check complete current coverage, bound derivation and witness minimum.
    Exact-cell observations must already be trustworthy. This cannot authenticate
    them or prove soundness of the supplied domain lower_bound function.
    """
    validate(matrix,evaluator_key,revision)
    def require(ok,msg):
        if not ok:raise ValueError(msg)
    require(receipt['evaluator']==evaluator_key and receipt['revision']==revision and receipt['matrix_pin']==fingerprint(matrix),'current binding mismatch')
    require(set(receipt['cells'])==set(matrix)==set(receipt['winners']),'query coverage mismatch')
    found=set()
    for q,row in matrix.items():
        cs=receipt['cells'][q];require(set(cs)==set(row),'candidate coverage mismatch')
        exact=[];deferred=[]
        for p,s in row.items():
            c=cs[p];require(c['fingerprint']==fingerprint([evaluator_key,q,p,s]),'cell binding mismatch')
            if c['kind']=='exact':
                v=checked_value(c['value'])
                if v is not None:exact.append((v,p))
            elif c['kind']=='deferred':
                b=lower_bound(s);require(type(b) is int and c['lower']==b,'bound derivation mismatch');deferred.append((b,p))
            else:raise ValueError('unknown cell state')
        best=min(exact,default=None);stored=receipt['winners'][q]
        require(best==(tuple(stored) if stored is not None else None),'winner mismatch')
        require(not deferred or (best is not None and all(b>=best for b in deferred)),'unresolved challenger')
        if best is not None:found.add(best[1])
    require(sorted(found)==receipt['portfolio'],'portfolio mismatch')
    return True
