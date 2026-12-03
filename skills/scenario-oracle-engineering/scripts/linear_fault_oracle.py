#!/usr/bin/env python3
"""Exact target-map fault certificates for a declared rational linear chain.

No physical model validation, actual fault injection, probability estimate,
or adaptive execution. The JSON CLI reads only the specified input file.
"""
import json
import sys
from fractions import Fraction as F
from pathlib import Path

MAX_DIM = 12
MAX_STAGES = 24
MAX_FAULTS = 64
MAX_PAIR_FAULTS = 32
MAX_BYTES = 1024 * 1024


class InputError(ValueError):
    """Malformed or out-of-contract input."""


def fields(obj, required, optional=()):
    if not isinstance(obj, dict) or not set(required) <= obj.keys() or not obj.keys() <= set(required) | set(optional):
        raise InputError('unexpected or missing object fields')


def ident(x):
    if not isinstance(x, str) or not x.strip() or len(x) > 128:
        raise InputError('expected nonblank identifier of at most 128 characters')
    return x


def number(x):
    if type(x) is int:
        if x.bit_length() > 220:
            raise InputError('integer too large')
        return F(x)
    if isinstance(x, F):
        if max(x.numerator.bit_length(), x.denominator.bit_length()) > 220:
            raise InputError('rational too large')
        return x
    if not isinstance(x, str) or len(x) > 64:
        raise InputError('expected integer or exact integer/fraction string')
    parts = x.split('/')
    if len(parts) not in (1, 2) or any(not p.removeprefix('-').isascii() or not p.removeprefix('-').isdigit() for p in parts):
        raise InputError('invalid rational literal')
    try:
        return F(x)
    except (ValueError, ZeroDivisionError) as exc:
        raise InputError('invalid rational literal') from exc


def matrix(x, rows=None, cols=None):
    if not isinstance(x, list) or not 1 <= len(x) <= MAX_DIM:
        raise InputError('matrix row count outside 1..12')
    if not isinstance(x[0], list) or not 1 <= len(x[0]) <= MAX_DIM:
        raise InputError('matrix column count outside 1..12')
    c = len(x[0])
    if (rows is not None and len(x) != rows) or (cols is not None and c != cols):
        raise InputError('inconsistent matrix dimensions')
    if any(not isinstance(row, list) or len(row) != c for row in x):
        raise InputError('ragged matrix')
    return [[number(v) for v in row] for row in x]


def vector(x, n):
    if not isinstance(x, list) or len(x) != n:
        raise InputError('incorrect factor vector dimension')
    return [number(v) for v in x]


def mul(a, b):
    return [[sum((x*y for x, y in zip(row, col)), F(0)) for col in zip(*b)] for row in a]


def add(a, b):
    return [[x+y for x, y in zip(r, s)] for r, s in zip(a, b)]


def zero(m, d):
    return [[F(0)] * d for _ in range(m)]


def outer(u, v):
    return [[x*y for y in v] for x in u]


def nonzero(a):
    return any(x for row in a for x in row)


def mv(a, z):
    return [sum((x*y for x, y in zip(row, z)), F(0)) for row in a]


def text_matrix(a):
    return [[str(x) for x in row] for row in a]


def text_vector(a):
    return [str(x) for x in a]


def effect_record(effect, E, nominal):
    """Construct an admitted parameter-basis witness for any nonzero map."""
    rec = {'invariant': not nonzero(effect), 'effect': text_matrix(effect), 'witness': None}
    if not rec['invariant']:
        # A nonzero column yields a valid e_j witness for all-input invariance.
        j = next(j for j, col in enumerate(zip(*effect)) if any(col))
        z = [F(int(k == j)) for k in range(len(effect[0]))]
        base = mv(nominal, z)
        change = mv(effect, z)
        rec['witness'] = {'parameters': text_vector(z), 'initial_state': text_vector(mv(E, z)),
                          'nominal_output': text_vector(base), 'difference': text_vector(change),
                          'perturbed_output': text_vector([x+y for x,y in zip(base, change)])}
    return rec


def common_probe(items, E, nominal):
    """One exact probe for every nonzero declared single-fault output map.

    Select one nonzero row polynomial per fault. Each has at most d-1
    distinct roots; at least one of m(d-1)+1 distinct rational points works.
    This proves existence only in the declared parameter box, not a noise margin.
    """
    visible = [(fid, M) for fid, M in items if nonzero(M)]
    if not visible:
        return None
    d = len(E[0])
    polys = [next(row for row in M if any(row)) for _, M in visible]
    K = len(polys) * (d-1)
    for k in range(K+1):
        t = F(k, K) if K else F(0)
        z = [t**j for j in range(d)]
        if all(sum((a*b for a,b in zip(poly,z)), F(0)) for poly in polys):
            return {'parameters': text_vector(z), 'initial_state': text_vector(mv(E,z)),
                    'nominal_output': text_vector(mv(nominal,z)),
                    'effects': {fid: text_vector(mv(M,z)) for fid,M in visible},
                    'candidate_count_bound': K+1, 'candidates_checked': k+1,
                    'scope': 'all visible declared single faults versus nominal, exact arithmetic only'}
    raise AssertionError('polynomial root-count bound violated')


def analyze(obj):
    fields(obj, ('stages','input_basis','readout','target'), ('check_cross_stage_pairs',))
    E = matrix(obj['input_basis']); n, d = len(E), len(E[0])
    R = matrix(obj['readout'], cols=n); m = len(R)
    target = matrix(obj['target'], rows=m, cols=d)
    do_pairs = obj.get('check_cross_stage_pairs',False)
    if type(do_pairs) is not bool:
        raise InputError('check_cross_stage_pairs must be boolean')
    raw = obj['stages']
    if not isinstance(raw,list) or not 1 <= len(raw) <= MAX_STAGES:
        raise InputError('stage count outside 1..24')
    stages=[]; stage_ids=set(); fault_ids=set()
    for st in raw:
        fields(st,('id','nominal','faults'))
        sid=ident(st['id'])
        if sid in stage_ids: raise InputError('duplicate stage id')
        stage_ids.add(sid)
        P=matrix(st['nominal'], rows=n, cols=n)
        if not isinstance(st['faults'],list): raise InputError('faults must be a list')
        fs=[]
        for f in st['faults']:
            if not isinstance(f,dict): raise InputError('fault must be an object')
            factors=None
            if 'delta' in f:
                fields(f,('id','delta')); D=matrix(f['delta'],rows=n,cols=n)
            else:
                fields(f,('id','left','right')); u=vector(f['left'],n); v=vector(f['right'],n)
                factors=(u,v); D=outer(u,v)
            fid=ident(f['id'])
            if fid in fault_ids: raise InputError('duplicate fault id')
            fault_ids.add(fid)
            if len(fault_ids)>MAX_FAULTS: raise InputError('fault count exceeds 64')
            fs.append((fid,D,factors))
        stages.append((sid,P,fs))
    A=[]; x=E
    for _,P,_ in stages:
        A.append(x); x=mul(P,x)
    nominal=mul(R,x)
    B=[None]*len(stages); x=R
    for i in reversed(range(len(stages))):
        B[i]=x; x=mul(x,stages[i][1])
    singles=[]; groups=[]; effects={}
    for i,(sid,_,fs) in enumerate(stages):
        total=zero(m,d)
        for fid,D,factors in fs:
            M=mul(mul(B[i],D),A[i]); effects[fid]=M; total=add(total,M)
            reason=None
            if factors is not None:
                u,v=factors
                prefix=not any(mul([v],A[i])[0]); suffix=not any(mv(B[i],u))
                reason=('BOTH_ANNIHILATED' if prefix and suffix else 'PREFIX_ANNIHILATED' if prefix else
                        'SUFFIX_ANNIHILATED' if suffix else 'VISIBLE')
            singles.append({'id':fid,'stage':sid,'rank_one_reason':reason,**effect_record(M,E,nominal)})
        groups.append({'stage':sid,'fault_count':len(fs), 'whole_group_invariant':not nonzero(total),
                       'whole_group_effect':text_matrix(total),
                       'all_subsets_invariant':all(not nonzero(effects[fid]) for fid,_,_ in fs)})
    pair_results=None; pair_status='NOT_REQUESTED'
    if do_pairs:
        if len(fault_ids)>MAX_PAIR_FAULTS:
            pair_status='PAIR_LIMIT'
        else:
            pair_results=[]
            # Propagate a first-fault perturbation once, then use it at each
            # later stage. Do not assume separately invisible faults compose.
            for i,(_,_,fs) in enumerate(stages):
                for fid,D,_ in fs:
                    perturbation=mul(D,A[i])
                    for j in range(i+1,len(stages)):
                        _,Pj,js=stages[j]
                        for gid,Dj,_ in js:
                            cross=mul(mul(B[j],Dj),perturbation)
                            M=add(add(effects[fid],effects[gid]),cross)
                            pair_results.append({'ids':[fid,gid], 'interaction':text_matrix(cross),
                                                 'joint_only_visible':not nonzero(effects[fid]) and not nonzero(effects[gid]) and nonzero(M),
                                                 **effect_record(M,E,nominal)})
                        perturbation=mul(Pj,perturbation)
            pair_status='CHECKED' if pair_results else 'NO_CROSS_STAGE_PAIRS'
    status=('NOMINAL_MISMATCH' if nominal!=target else 'NO_DECLARED_FAULTS' if not fault_ids else
            'SINGLE_STAGE_ROBUST' if all(g['all_subsets_invariant'] for g in groups) else 'SINGLE_STAGE_COUNTEREXAMPLE')
    nominal_error=add(nominal,[[-x for x in row] for row in target])
    return {'status':status,'nominal_matches_target':nominal==target,'nominal_map':text_matrix(nominal),
            'nominal_error':text_matrix(nominal_error),'fault_count':len(fault_ids),'singles':singles,'groups':groups,
            'pair_status':pair_status,'cross_stage_pairs':pair_results,'common_single_probe':common_probe(list(effects.items()),E,nominal),
            'scope':'exact declared linear maps; additive subsets within one stage; optional one fault in each of two different stages; all input parameters real',
            'physical_feasibility_checked':False,'actual_fault_injection_executed':False}


def unique_keys(pairs):
    out={}
    for k,v in pairs:
        if k in out: raise InputError('duplicate JSON key')
        out[k]=v
    return out


def reject_constant(s):
    raise InputError('nonfinite JSON constant')


def main(argv):
    try:
        if len(argv)!=2: raise InputError('usage: linear_fault_oracle.py INPUT.json')
        with Path(argv[1]).open('rb') as f: data=f.read(MAX_BYTES+1)
        if len(data)>MAX_BYTES: raise InputError('input exceeds 1 MiB')
        obj=json.loads(data,object_pairs_hook=unique_keys,parse_constant=reject_constant)
        result=analyze(obj)
    except (InputError,ValueError,OSError,RecursionError) as exc:
        print(json.dumps({'status':'INVALID_INPUT','reason':str(exc)},indent=2)); return 2
    print(json.dumps(result,indent=2));return 0


if __name__=='__main__':
    sys.exit(main(sys.argv))
