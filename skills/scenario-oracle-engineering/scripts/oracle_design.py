#!/usr/bin/env python3
"""Bounded exact design aid for finite relational oracles and known fault tables.
Never executes candidate systems. JSON strings encode categorical values.
See references/finite-design-tool.md for the precise contract and limitations.
"""
from itertools import product, combinations
from math import prod, comb
import argparse
import json
from pathlib import Path
import sys

MAX_ASSIGNMENTS = 100_000
MAX_CHECKS = 18
MAX_WORLDS = 100
MAX_SCENARIOS = 2000
MAX_INTERACTION_INCIDENCES = 250_000
MAX_RELATION_ROWS = 100_000
MAX_FILE_BYTES = 8_000_000
MAX_SUBSETS = 1 << MAX_CHECKS
OUTCOMES = {'PASS', 'FAIL', 'UNKNOWN', 'NOT_APPLICABLE'}


def need(ok, msg):
    if not ok:
        raise ValueError(msg)


def obj(x, required, optional=()):
    need(isinstance(x, dict), 'expected object')
    keys = set(x)
    need(set(required) <= keys <= set(required) | set(optional),
         f'object keys: expected {required}, optional {optional}, got {sorted(keys)}')


def label(x):
    need(isinstance(x, str) and bool(x.strip()) and len(x) <= 200, 'expected nonempty string of at most 200 characters')
    return x


def labels(xs, nonempty=True):
    need(isinstance(xs, list) and (not nonempty or bool(xs)), 'expected label list')
    for x in xs:
        label(x)
    need(len(xs) == len(set(xs)), 'duplicate label')
    return xs


def cap(x):
    n = x.get('max_subsets', MAX_SUBSETS)
    need(type(n) is int and 1 <= n <= MAX_SUBSETS, 'max_subsets outside 1..262144')
    return n


def bitset(indices):
    mask = 0
    for i in indices:
        mask |= 1 << i
    return mask


def minimum_cover(ids, masks, required, limit, names=None):
    """Exact minimum cardinality cover by increasing-size enumeration.
    On a bound, return a verified full-cover fallback, not an optimum.
    """
    union = 0
    for m in masks:
        union |= m
    missing = required & ~union
    if missing:
        return {'status': 'UNCOVERED', 'selected': list(ids), 'size': len(ids),
                'required_count': required.bit_count(), 'covered_count': (union & required).bit_count(),
                'uncovered': [v for i,v in enumerate(names or []) if missing >> i & 1],
                'subsets_checked': 0}
    trials = 0
    for k in range(len(ids)+1):
        for chosen in combinations(range(len(ids)), k):
            if trials == limit:
                return {'status': 'SEARCH_LIMIT', 'selected': list(ids), 'size': len(ids),
                        'required_count': required.bit_count(), 'covered_count': required.bit_count(),
                        'uncovered': [], 'subsets_checked': trials}
            trials += 1
            got = 0
            for i in chosen:
                got |= masks[i]
            if got & required == required:
                return {'status':'OPTIMAL','selected':[ids[i] for i in chosen], 'size':k,
                        'required_count':required.bit_count(),'covered_count':required.bit_count(),
                        'uncovered':[],'subsets_checked':trials}
    raise AssertionError('full set should cover requirements')


def compile_relations(xs, variables, domains, used):
    need(isinstance(xs, list) and len(xs) <= MAX_CHECKS, 'too many relations')
    out = []
    for r in xs:
        obj(r, ('id','variables','allowed'))
        name = label(r['id']); need(name not in used, 'duplicate relation id'); used.add(name)
        vs = labels(r['variables']); need(set(vs) <= set(variables), 'unknown relation variable')
        idx = tuple(variables.index(v) for v in vs)
        allowed = r['allowed']
        need(isinstance(allowed, list) and len(allowed) <= MAX_RELATION_ROWS, 'invalid/oversized allowed table')
        rows = set()
        for a in allowed:
            need(isinstance(a,list) and len(a)==len(vs), 'relation row arity')
            for v, value in zip(vs,a):
                label(value); need(value in domains[v], 'relation value outside domain')
            t = tuple(a); need(t not in rows, 'duplicate relation row'); rows.add(t)
        out.append((name,idx,rows))
    return out


def holds(relation, row):
    _, idx, allowed = relation
    return tuple(row[i] for i in idx) in allowed


def closure(x):
    obj(x, ('mode','variables','checks','target'), ('background','candidate','max_subsets'))
    domains = x['variables']; need(isinstance(domains,dict) and 1<=len(domains)<=16,'variables must have 1..16 domains')
    variables = list(domains)
    for v,d in domains.items(): label(v); labels(d)
    target = labels(x['target']); need(set(target)<=set(variables),'unknown target variable')
    ti = tuple(variables.index(v) for v in target)
    targetof = lambda row: tuple(row[i] for i in ti)
    used=set(); bg=compile_relations(x.get('background',[]),variables,domains,used)
    checks=compile_relations(x['checks'],variables,domains,used); ids=[r[0] for r in checks]
    lim=cap(x)
    candidate=x.get('candidate')
    if 'candidate' in x:
        need(isinstance(candidate,dict) and set(candidate)<=set(variables),'candidate must map known variables')
        for v,val in candidate.items(): label(val); need(val in domains[v],'candidate outside domain')
    space=prod(len(domains[v]) for v in variables)
    if space>MAX_ASSIGNMENTS:
        return {'mode':'closure','status':'SEARCH_LIMIT','cartesian_size':space,'max_assignments':MAX_ASSIGNMENTS,'reason':'assignment cap; no enumeration or certificate'}
    background_count=0; survivors=[]; failed=[]
    leave_count=[0]*len(checks); leave_witness=[None]*len(checks)
    for row in product(*(domains[v] for v in variables)):
        if not all(holds(r,row) for r in bg): continue
        background_count+=1
        fail=bitset(i for i,r in enumerate(checks) if not holds(r,row))
        if fail==0: survivors.append(row)
        else:
            failed.append((row,fail))
            if fail.bit_count()==1:
                i=fail.bit_length()-1;leave_count[i]+=1
                if leave_witness[i] is None: leave_witness[i]=dict(zip(variables,row))
    result={'mode':'closure','cartesian_size':space,'background_count':background_count,'survivor_count':len(survivors),
            'scope':'exact for admitted finite domains and tables; not proof that tables are true of real systems',
            'target_variables':target,'target_values':None,'target_witnesses':[], 'full_basis':None,'target_basis':None,
            'leave_one_out':[]}
    if not survivors:
        result['status']='EMPTY_BACKGROUND' if background_count==0 else 'INCONSISTENT_CHECKS'
        if candidate is not None: result['candidate']={'status':'REFERENCE_UNRESOLVED'}
        return result
    reps={}
    for row in survivors: reps.setdefault(targetof(row),row)
    result['status']='IDENTIFIED' if len(reps)==1 else 'AMBIGUOUS'
    result['target_values']=[list(t) for t in sorted(reps)]
    result['target_witnesses']=[dict(zip(variables,reps[t])) for t in sorted(reps)[:2]]
    # Construct masks using bytearrays to avoid quadratic big-integer updates.
    size=(len(failed)+7)//8
    columns=[bytearray(size) for _ in checks]; outside=bytearray(size)
    for j,(row,fail) in enumerate(failed):
        byte,offset=divmod(j,8);bit=1<<offset
        for i in range(len(checks)):
            if fail >> i & 1:columns[i][byte]|=bit
        if targetof(row) not in reps:outside[byte]|=bit
    masks=[int.from_bytes(c,'little') for c in columns]
    result['full_basis']=minimum_cover(ids,masks,(1<<len(failed))-1,lim)
    result['target_basis']=minimum_cover(ids,masks,int.from_bytes(outside,'little'),lim)
    result['leave_one_out']=[{'check':name,'newly_admitted':leave_count[i], 'witness':leave_witness[i]} for i,name in enumerate(ids)]
    if candidate is not None:
        constraints=[(variables.index(v),value) for v,value in candidate.items()]
        hit=next((row for row in survivors if all(row[i]==value for i,value in constraints)),None)
        result['candidate']={'status':('NO_COMPATIBLE_COMPLETION' if hit is None else 'COMPATIBLE_WITH_CHECKS' if len(candidate)==len(variables) else 'INCOMPLETE_COMPATIBLE'),
                             'completion_witness':None if hit is None else dict(zip(variables,hit))}
    return result


def suite(x):
    obj(x,('mode','worlds','checks'),('max_subsets',))
    ws=x['worlds']; need(isinstance(ws,list) and 1<=len(ws)<=MAX_WORLDS,'worlds must contain 1..100 entries')
    good=[];bad=[];seen=set(); diag={}
    for w in ws:
        obj(w,('id','kind'),('diagnosis',));i=label(w['id']);need(i not in seen,'duplicate world');seen.add(i)
        if w['kind']=='ACCEPT':
            need('diagnosis' not in w,'diagnosis reserved for fault worlds');good.append(i)
        else:
            need(w['kind']=='FAULT' and 'diagnosis' in w,'fault needs diagnosis');diag[i]=label(w['diagnosis']);bad.append(i)
    need(bool(good),'no accepted reference worlds')
    checks=x['checks'];need(isinstance(checks,list) and len(checks)<=MAX_CHECKS,'too many checks');lim=cap(x)
    # Use structured requirement indices, not concatenated IDs internally.
    pairs=[(a,b) for a,b in combinations(bad,2) if diag[a]!=diag[b]]
    req=[f'detect:{i}' for i in bad]+[f'diagnose:{a!r} vs {b!r}' for a,b in pairs]
    eligible=[];masks=[];excluded={};used=set();matrix={}
    for c in checks:
        obj(c,('id','outcomes'));i=label(c['id']);need(i not in used,'duplicate check');used.add(i)
        o=c['outcomes'];need(isinstance(o,dict) and set(o)==seen,'outcomes must cover exactly all world IDs')
        for v in o.values():need(isinstance(v,str) and v in OUTCOMES,'invalid outcome')
        problems={g:o[g] for g in good if o[g]!='PASS'}
        if problems: excluded[i]=problems;continue
        eligible.append(i);matrix[i]=o
        mask=bitset([k for k,b in enumerate(bad) if o[b]=='FAIL']+[len(bad)+k for k,(a,b) in enumerate(pairs) if {o[a],o[b]}=={'PASS','FAIL'}])
        masks.append(mask)
    detect=(1<<len(bad))-1;both=(1<<len(req))-1
    return {'mode':'suite','status':'ANALYZED','scope':'only offered checks and supplied outcome table; UNKNOWN and NOT_APPLICABLE supply no guaranteed detection or pair separation; no proof of global fault completeness or independence',
            'accepted_world_count':len(good),'fault_world_count':len(bad),'distinct_diagnosis_pairs':len(pairs),'eligible_checks':eligible,'excluded_checks':excluded,
            'detection':minimum_cover(eligible,masks,detect,lim,req),
            'detection_and_diagnosis':minimum_cover(eligible,masks,both,lim,req),
            'coverage_by_check':{i:[n for j,n in enumerate(req) if mask>>j&1] for i,mask in zip(eligible,masks)}}


def cover(x):
    """Generate a constrained t-way covering suite over a complete finite pool."""
    obj(x,('mode','factors','strength'),('admissibility','max_subsets'))
    dom=x['factors'];need(isinstance(dom,dict) and 1<=len(dom)<=12,'factors must have 1..12 domains')
    names=list(dom)
    for v,d in dom.items():label(v);labels(d)
    t=x['strength'];need(type(t) is int and 1<=t<=len(names),'strength outside factor count')
    rels=compile_relations(x.get('admissibility',[]),names,dom,set());lim=cap(x)
    space=prod(len(dom[v]) for v in names);width=comb(len(names),t)
    if space>MAX_ASSIGNMENTS:return {'mode':'cover','status':'SEARCH_LIMIT','reason':'assignment cap; no full scenario enumeration','cartesian_size':space}
    rows=[]
    for row in product(*(dom[v] for v in names)):
        if not all(holds(r,row) for r in rels):continue
        rows.append(row)
        if len(rows)>MAX_SCENARIOS or len(rows)*width>MAX_INTERACTION_INCIDENCES:
            return {'mode':'cover','status':'SEARCH_LIMIT','reason':'admissible pool or interaction cap; no full coverage certificate','cartesian_size':space}
    result={'mode':'cover','cartesian_size':space,'admissible_scenarios':len(rows),'strength':t,'covered_interactions':None,'scenarios':[]}
    if not rows:
        result['status']='EMPTY_ADMISSIBLE';return result
    groups=list(combinations(range(len(names)),t)); universe={}; rowsets=[]
    for row in rows:
        rs=set()
        for g in groups:
            key=(g,tuple(row[i] for i in g))
            if key not in universe:universe[key]=len(universe)
            rs.add(universe[key])
        rowsets.append(rs)
    total=len(universe)
    all_tuples=sum(prod(len(dom[names[i]]) for i in g) for g in groups)
    group_counts={g:0 for g in groups}
    for g,vals in universe:group_counts[g]+=1
    result.update({'feasible_interactions':total,'excluded_interactions':all_tuples-total,'size_lower_bound':max(group_counts.values()),'scope':'all feasible t-way tuples in the declared finite categorical model, not all faults or higher-order interactions'})
    if len(rows)<=MAX_CHECKS:
        opt=minimum_cover([str(i) for i in range(len(rows))],[bitset(rs) for rs in rowsets],(1<<total)-1,lim)
        selected=[int(i) for i in opt['selected']];result['status']=opt['status'];result['subsets_checked']=opt['subsets_checked']
    else:
        remaining=set(range(total));selected=[];available=set(range(len(rows)))
        while remaining:
            i=max(available,key=lambda i:(len(rowsets[i]&remaining),-i))
            gain=rowsets[i]&remaining;assert gain
            selected.append(i);available.remove(i);remaining-=gain
        result['status']='FEASIBLE_GREEDY'
    covered=set().union(*(rowsets[i] for i in selected));assert len(covered)==total
    result.update({'covered_interactions':len(covered),'size':len(selected),'scenarios':[dict(zip(names,rows[i])) for i in selected]})
    return result


def analyze(x):
    need(isinstance(x,dict),'expected top-level JSON object')
    if x.get('mode')=='closure':return closure(x)
    if x.get('mode')=='suite':return suite(x)
    if x.get('mode')=='cover':return cover(x)
    raise ValueError('mode must be closure, suite or cover')


def unique_pairs(pairs):
    out={}
    for k,v in pairs:
        need(k not in out,'duplicate JSON key: '+k);out[k]=v
    return out


def bad_constant(s):
    raise ValueError('nonfinite number: '+s)


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('input',help='JSON file or - for stdin');a=p.parse_args()
    try:
        if a.input=='-': raw=sys.stdin.buffer.read(MAX_FILE_BYTES+1)
        else:
            with Path(a.input).open('rb') as f:raw=f.read(MAX_FILE_BYTES+1)
        need(len(raw)<=MAX_FILE_BYTES,'input exceeds byte limit')
        x=json.loads(raw.decode('utf-8'),object_pairs_hook=unique_pairs,parse_constant=bad_constant)
        result=analyze(x)
    except (ValueError,UnicodeError,OSError,RecursionError) as e:
        print(json.dumps({'status':'INVALID_INPUT','reason':str(e)},ensure_ascii=False));return 2
    print(json.dumps(result,indent=2,ensure_ascii=False));return 0

if __name__=='__main__':sys.exit(main())
