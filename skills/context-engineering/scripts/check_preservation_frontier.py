"""Optional finite planning aid for preserving reviewed evidence before a transition.

Scenarios declare complete joint supports, not automatically inferred semantics.
No source reads, permission checks, capture, persistence, or tool actions occur.
"""
import argparse
import json
import sys
from pathlib import Path

MAX_RESOURCES = 16
MAX_SCENARIOS = 32
MAX_BUNDLES = 256  # total, across all scenarios
MAX_WORK = 4_194_304  # capture choices times max(1, total offered bundles)
MAX_INPUT = 1024 * 1024
MAX_COST = 10**15


def _fields(obj, required):
    if type(obj) is not dict or set(obj) != set(required.split()):
        raise ValueError('unexpected or missing fields')


def _id(value):
    if type(value) is not str or not value or len(value) > 128 or any(ord(c)<32 for c in value):
        raise ValueError('invalid logical id')
    return value


def _cost(value):
    if type(value) is not int or not 0 <= value <= MAX_COST:
        raise ValueError('cost must be a bounded nonnegative integer')
    return value


def _list(value, maximum, minimum=0):
    if type(value) is not list or not minimum <= len(value) <= maximum:
        raise ValueError('invalid list size or type')
    return value


def _decode(case):
    _fields(case, 'schema_version resources initial scenarios late_budget')
    if type(case['schema_version']) is not int or case['schema_version'] != 1:
        raise ValueError('unsupported schema')
    budget = case['late_budget']
    if budget is not None:
        _cost(budget)
    resources = {}
    for r in _list(case['resources'], MAX_RESOURCES, 1):
        _fields(r, 'id early_cost late_cost retainable')
        id_ = _id(r['id'])
        if id_ in resources or type(r['retainable']) is not bool:
            raise ValueError('duplicate id or invalid retainability')
        resources[id_] = (_cost(r['early_cost']), _cost(r['late_cost']), r['retainable'])
    ids = sorted(resources)
    bits = {id_: 1 << i for i, id_ in enumerate(ids)}
    retainable = sum(bits[k] for k,v in resources.items() if v[2])

    def mask(value):
        items = [_id(k) for k in _list(value, MAX_RESOURCES)]
        if len(set(items)) != len(items) or any(k not in bits for k in items):
            raise ValueError('duplicate or unknown resource reference')
        return sum(bits[k] for k in items)

    initial = mask(case['initial'])
    if initial & ~retainable:
        raise ValueError('initial resource is not retainable')
    scenarios = []
    seen = set()
    count = 0
    for s in _list(case['scenarios'], MAX_SCENARIOS, 1):
        _fields(s, 'id surviving available bundles')
        id_ = _id(s['id'])
        if id_ in seen:
            raise ValueError('duplicate scenario')
        seen.add(id_)
        survive, available = mask(s['surviving']), mask(s['available'])
        if survive & ~retainable:
            raise ValueError('live-only resource cannot survive as a copy')
        bundles = [mask(b) for b in _list(s['bundles'], MAX_BUNDLES)]
        if 0 in bundles or len(set(bundles)) != len(bundles):
            raise ValueError('empty or repeated complete support bundle')
        count += len(bundles)
        scenarios.append((id_, survive, available, bundles))
    optional = retainable & ~initial
    if count > MAX_BUNDLES or (1 << optional.bit_count()) * max(len(scenarios), count, 1) > MAX_WORK:
        raise ValueError('declared search exceeds bounded work contract; use direct smaller menus')
    return ids, resources, initial, optional, scenarios, budget


def plan(case):
    """Return an exact scoped optimum or NO_PLAN over the explicit admitted menu.

    Minimize early cost under a late budget, or worst-case total cost if null.
    In a tie prefer less speculative capture, then canonical sorted IDs.
    Costs of existing initial holdings are sunk, and must be charged separately
    when comparing a different initial state. All scenario information is assumed
    observed before late acquisition. Copies may fail; a live-only item cannot
    be retained. Scenario applicability and identity are external premises.
    """
    ids, resources, initial, optional, scenarios, budget = _decode(case)
    count = 1 << len(ids)
    early, late = [0]*count, [0]*count
    for m in range(1, count):
        b = m & -m
        k = ids[b.bit_length()-1]
        early[m] = early[m ^ b] + resources[k][0]
        late[m] = late[m ^ b] + resources[k][1]

    def names(m):
        return [k for i,k in enumerate(ids) if m & (1 << i)]

    def recourse(p):
        rows = []
        for id_, survive, available, bundles in scenarios:
            held = (p | initial) & survive
            choices = []
            for b in bundles:
                missing = b & ~held
                if missing & ~available == 0:
                    choices.append((late[missing], b, missing))
            if not choices:
                return None
            cost, b, missing = min(choices)
            rows.append((id_, cost, b, missing))
        return rows

    best = None
    examined = 0
    p = optional
    while True:
        examined += 1
        # The complete set of scenarios is nonempty. Empty support menus fail.
        rows = recourse(p)
        if rows is not None:
            worst = max(row[1] for row in rows)
            if budget is None or worst <= budget:
                primary = ((early[p], worst) if budget is not None
                           else (early[p]+worst, early[p]))
                key = (*primary, p.bit_count(), tuple(names(p)))
                if best is None or key < best[0]:
                    best = key, p, worst, rows
        if p == 0:
            break
        p = (p-1) & optional
    common = {'examined_capture_sets': examined,
              'objective': 'MIN_EARLY_WITH_LATE_BUDGET' if budget is not None else 'MIN_WORST_TOTAL',
              'initial': names(initial), 'late_budget': budget,
              'scope': 'DECLARED_FINITE_MENU_ONLY'}
    if best is None:
        return {**common, 'status': 'NO_PLAN'}
    _, p, worst, rows = best
    return {**common, 'status': 'PLAN', 'capture': names(p), 'early_cost': early[p],
            'worst_late_cost': worst, 'worst_total_cost': early[p]+worst,
            'recourse': [{'scenario': id_, 'bundle': names(b),
                          'acquire': names(m), 'late_cost': cost}
                         for id_, cost, b, m in rows]}


def _unique(pairs):
    result = {}
    for k,v in pairs:
        if k in result:
            raise ValueError('duplicate JSON key')
        result[k] = v
    return result


def _nonfinite(value):
    raise ValueError('non-finite JSON number')


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case', type=Path, help='reviewed local JSON model, no source contents needed')
    args = parser.parse_args(argv)
    try:
        with args.case.open('rb') as f:
            raw = f.read(MAX_INPUT+1)
        if len(raw) > MAX_INPUT:
            raise ValueError('input too large')
        case = json.loads(raw.decode('utf-8'), object_pairs_hook=_unique, parse_constant=_nonfinite)
        result = plan(case)
    except (OSError, ValueError, RecursionError) as e:
        print(json.dumps({'status':'INVALID_OR_OUT_OF_BOUNDS','reason':str(e)}), file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result['status']=='PLAN' else 1


if __name__ == '__main__':
    raise SystemExit(main())
