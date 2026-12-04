"""Finite query-relative witness retention. No external calls or skill mutation.

Exact minimum cardinality within an explicit complete finite table and the
search limit. This is a set-cover construction, not automatic semantic matching.
A query is admitted only with a matching declared contract and catalog binding.
"""
import hashlib
import itertools
import json

MAX_CANDIDATES = 24
MAX_SUBSETS = 1_000_000


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=False, allow_nan=False).encode()).hexdigest()


def catalog_binding(catalog, source_pin=None):
    return digest({'ids': sorted(catalog), 'source_pin': source_pin})


def compile_portfolio(catalog, queries, required=(), *, source_pin=None, contracts=None):
    if not isinstance(catalog, (list, tuple)) or any(not isinstance(p, str) or not p for p in catalog) or len(set(catalog)) != len(catalog):
        raise ValueError('invalid catalog')
    universe = set(catalog)
    if not isinstance(queries, dict) or not queries:
        raise ValueError('nonempty explicit query family required')
    if contracts is not None and (not isinstance(contracts, dict) or set(contracts) != set(queries)):
        raise ValueError('query contract closure mismatch')
    if source_pin is not None and (not isinstance(source_pin, str) or not source_pin):
        raise ValueError('invalid source pin')
    req = set(required)
    if not req <= universe:
        raise ValueError('required row outside catalog')
    minima = {}
    optimal = {}
    for q, row in sorted(queries.items()):
        if not isinstance(q, str) or not q or not isinstance(row, dict) or not set(row) <= universe or any(type(v) is not int for v in row.values()):
            raise ValueError('invalid query row/cost')
        v = min(row.values(), default=None)
        minima[q] = v
        optimal[q] = {p for p, c in row.items() if c == v}
    nonempty = [s for s in optimal.values() if s]
    forced = req | {next(iter(s)) for s in nonempty if len(s) == 1}
    residual = [s - forced for s in nonempty if not (s & forced)]
    candidates = sorted(set().union(*residual)) if residual else []
    if len(candidates) > MAX_CANDIDATES:
        raise ValueError('SEARCH_LIMIT: candidate cap')
    masks = [sum(1 << i for i,s in enumerate(residual) if p in s) for p in candidates]
    target = (1 << len(residual)) - 1
    explored = 0
    selected = None
    for n in range(len(candidates)+1):
        for ix in itertools.combinations(range(len(candidates)), n):
            explored += 1
            if explored > MAX_SUBSETS:
                raise ValueError('SEARCH_LIMIT: subset cap')
            mask = 0
            for i in ix:
                mask |= masks[i]
            if mask == target:
                selected = forced | {candidates[i] for i in ix}
                break
        if selected is not None:
            break
    assert selected is not None
    admission = {q: {'contract_digest': digest(row if contracts is None else contracts[q]), 'value': minima[q], 'witness': min(optimal[q] & selected, default=None)} for q,row in sorted(queries.items())}
    return {'catalog_digest': catalog_binding(catalog, source_pin),
            'source_pin': source_pin, 'selected': sorted(selected),
            'minimum_size': len(selected), 'mandatory': sorted(req),
            'forced': sorted(forced), 'residual_candidates': candidates,
            'explored_subsets': explored, 'query_family_digest': digest(queries),
            'admission': admission,
            'optimal_sets': {q: sorted(s) for q,s in sorted(optimal.items())}}


def lookup(compiled, catalog_digest, query_id, query_pin):
    if catalog_digest != compiled['catalog_digest']:
        return {'status':'HOLD_CATALOG_REVISION'}
    if query_id not in compiled['admission']:
        return {'status':'HOLD_UNKNOWN_QUERY'}
    entry = compiled['admission'][query_id]
    if query_pin != entry['contract_digest']:
        return {'status':'HOLD_QUERY_REVISION'}
    if entry['value'] is None:
        return {'status':'INFEASIBLE_IN_DECLARED_MENU'}
    return {'status':'OPTIMUM_IN_DECLARED_MENU', 'value': entry['value'], 'witness': entry['witness']}


def compose(compiled, catalog_digest, query_id, query_pin, selected_costs):
    """Re-evaluate the receiving relation on retained rows, not cached answer only.

    selected_costs is a fresh domain evaluation over the retained rows; omission of
    infeasible rows must be established by the domain adapter, not guessed here.
    """
    gate = lookup(compiled,catalog_digest,query_id,query_pin)
    if gate['status'].startswith('HOLD'):
        return gate
    if not isinstance(selected_costs,dict) or not set(selected_costs) <= set(compiled['selected']) or any(type(v) is not int for v in selected_costs.values()):
        return {'status':'HOLD_INVALID_RECEIVER'}
    v = min(selected_costs.values(),default=None)
    if v != gate.get('value'):
        return {'status':'HOLD_CERTIFICATE_MISMATCH'}
    if v is None:
        return gate
    winners={p for p,c in selected_costs.items() if c==v}
    if not winners <= set(compiled['optimal_sets'][query_id]):
        return {'status':'HOLD_CERTIFICATE_MISMATCH'}
    return {'status':'OPTIMUM_IN_DECLARED_MENU','value':v,'witness':min(winners)}


def conjunction_frontier(preference, contexts):
    """Minimum exact witness set for every nonempty conjunction under a fixed
    strict total preference order (list best first). No exponential subset scan.
    Contexts are exact finite feasibility sets; empty intersections mean
    infeasibility, not a successful answer. The query is a conjunction only.
    """
    if not isinstance(preference,(list,tuple)) or any(not isinstance(x,str) or not x for x in preference) or len(set(preference))!=len(preference):
        raise ValueError('invalid strict preference order')
    rank={p:i for i,p in enumerate(preference)}
    if not isinstance(contexts,dict) or not contexts:
        raise ValueError('nonempty explicit context family required')
    sets={}
    for k,items in contexts.items():
        if not isinstance(k,str) or not k or not isinstance(items,(list,tuple,set)) or any(p not in rank for p in items):
            raise ValueError('invalid context')
        sets[k]=set(items)
    forcing={}; dominated={}; absent=[]
    for p in preference:
        qs=sorted(k for k,s in sets.items() if p in s)
        if not qs:
            absent.append(p);continue
        common=set.intersection(*(sets[k] for k in qs))
        winner=min(common,key=rank.get)
        if winner==p:forcing[p]=qs
        else:dominated[p]={'better':winner,'contexts':qs}
    return {'selected':[p for p in preference if p in forcing],
            'minimum_size':len(forcing),'forcing_conjunctions':forcing,
            'excluded_better_witness':dominated,'absent_from_all_contexts':absent,
            'preference':list(preference)}
