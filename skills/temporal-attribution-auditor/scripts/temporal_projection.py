"""Check jointly feasible temporal constraints in an analyst-admitted finite record.

Integer ticks on one declared time axis; no timestamp conversion, retrieval,
source authentication, causal inference, or authorization. Only declared facts
are constrained. Requirements are tested, never silently installed as evidence.
"""
import argparse
import hashlib
import json
from math import inf
from pathlib import Path


def need(ok, message):
    if not ok:
        raise ValueError(message)


def nonblank(x):
    return isinstance(x, str) and bool(x.strip())


def fields(x, required, optional=()):
    return isinstance(x, dict) and set(required) <= x.keys() <= set(required) | set(optional)


def interval(lo, hi, *, allow_empty=True):
    need(all(x is None or type(x) is int for x in (lo, hi)), 'bounds must be integer ticks or null')
    need(lo is None or hi is None or lo <= hi, 'reversed bounds')
    need(allow_empty or lo is not None or hi is not None, 'empty lag requirement')


def evidence(x):
    need(fields(x, ('locator', 'revision', 'inspection', 'admitted')), 'invalid evidence fields')
    need(nonblank(x['locator']) and nonblank(x['revision']), 'missing source identity')
    need(x['inspection'] in ('OPENED', 'REPORTED_ONLY', 'UNINSPECTED'), 'invalid inspection')
    need(type(x['admitted']) is bool, 'admission must be a boolean')
    need(not x['admitted'] or x['inspection'] != 'UNINSPECTED', 'uninspected source cannot be admitted')
    return x['admitted']


def information(x):
    need(fields(x, ('id', 'revision', 'consumer')) and all(nonblank(v) for v in x.values()), 'invalid information identity')


def normalize(record):
    need(fields(record, ('claim', 'clock', 'events', 'relations', 'requirements')), 'invalid record')
    need(nonblank(record['claim']) and nonblank(record['clock']), 'claim and common time axis required')
    for key, limit in [('events', 128), ('relations', 512), ('requirements', 128)]:
        need(isinstance(record[key], list) and len(record[key]) <= limit, f'invalid {key} or limit exceeded')
    need(record['events'] and record['requirements'], 'nonempty events and requirements needed')
    ids, events, excluded, reported, edges = set(), {}, [], [], []

    def identity(row):
        need(nonblank(row['id']) and row['id'] not in ids, 'invalid or duplicate record ID')
        ids.add(row['id'])

    def admitted(row):
        ok = evidence(row['evidence'])
        if not ok:
            excluded.append(row['id'])
        elif row['evidence']['inspection'] == 'REPORTED_ONLY':
            reported.append(row['id'])
        return ok

    for row in record['events']:
        need(fields(row, ('id', 'kind', 'window', 'evidence'), ('information', 'consumer')), 'invalid event fields')
        identity(row)
        need(nonblank(row['kind']), 'event type required')
        need(isinstance(row['window'], list) and len(row['window']) == 2, 'window must contain two bounds')
        interval(*row['window'])
        if 'information' in row:
            information(row['information'])
        if 'consumer' in row:
            need(nonblank(row['consumer']), 'invalid consumer')
        events[row['id']] = row
        if admitted(row):
            edges.extend(lag_edges(None, row['id'], *row['window']))

    def lag(row):
        need(all(nonblank(row[k]) and row[k] in events for k in ('before', 'after')), 'unknown event in lag')
        interval(row['min'], row['max'], allow_empty=False)
        return lag_edges(row['before'], row['after'], row['min'], row['max'])

    for row in record['relations']:
        need(fields(row, ('id', 'before', 'after', 'min', 'max', 'evidence')), 'invalid relation fields')
        identity(row)
        bounds = lag(row)
        if admitted(row):
            edges.extend(bounds)
    requirements = []
    for row in record['requirements']:
        need(fields(row, ('id', 'before', 'after', 'min', 'max', 'kind', 'reason'), ('information',)), 'invalid requirement fields')
        identity(row)
        bounds = lag(row)
        need(nonblank(row['reason']), 'necessary-condition rationale required')
        need(row['kind'] in ('ORDER', 'AS_OF'), 'invalid requirement kind')
        binding_ok = True
        if row['kind'] == 'AS_OF':
            information(row.get('information'))
            need(row['min'] is not None and row['min'] >= 0, 'AS_OF must require availability no later than decision')
            a, b = events[row['before']], events[row['after']]
            binding_ok = (a['kind'] == 'availability' and b['kind'] == 'decision'
                          and a.get('information') == row['information']
                          and b.get('consumer') == row['information']['consumer']
                          and a['evidence']['admitted'] and b['evidence']['admitted'])
        else:
            need('information' not in row, 'information binding belongs to AS_OF')
        requirements.append((row, bounds, binding_ok))
    return events, edges, requirements, sorted(excluded), sorted(reported)


def lag_edges(a, b, lo, hi):
    # Edge (i,j,w) means t_j - t_i <= w. None is the fixed zero origin.
    return ([(a, b, hi)] if hi is not None else []) + ([(b, a, -lo)] if lo is not None else [])


def closure(names, edges):
    idx = {n: i for i, n in enumerate(names)}
    size = len(names)
    d = [[inf] * size for _ in names]
    for i in range(size):
        d[i][i] = 0
    for a, b, w in edges:
        i, j = idx[a], idx[b]
        d[i][j] = min(d[i][j], w)
    for k in range(size):
        for i in range(size):
            if d[i][k] == inf:
                continue
            for j in range(size):
                if d[k][j] != inf:
                    d[i][j] = min(d[i][j], d[i][k] + d[k][j])
        if any(d[i][i] < 0 for i in range(size)):
            return None
    return d


def witness(names, d):
    if d is None:
        return None
    # Distances from an added zero-edge super-source form a feasible potential.
    x = [min(0, *(row[j] for row in d)) for j in range(len(names))]
    return {n: x[j] - x[0] for j, n in enumerate(names) if n is not None}


def audit(record):
    """Return model-conditioned bounds and witnesses; not a causal or truth verdict."""
    events, edges, reqs, excluded, reported = normalize(record)
    names = [None, *sorted(events)]
    idx = {n: i for i, n in enumerate(names)}
    digest = hashlib.sha256(json.dumps(record, sort_keys=True, separators=(',', ':'), ensure_ascii=False, allow_nan=False).encode()).hexdigest()
    result = dict(claim=record['claim'], clock=record['clock'], record_sha256=digest,
                  excluded_observations=excluded, reported_admitted=reported,
                  requirements=[], satisfying_schedule=None, violating_schedule=None,
                  limit='Conditional on supplied admitted constraints; no causal, source-authentication or historical-use certification.')
    d = closure(names, edges)
    if d is None:
        return dict(result, verdict='INCONSISTENT_EVIDENCE')
    joint = list(edges)
    unresolved = False
    for row, extra, bound in reqs:
        a, b = idx[row['before']], idx[row['after']]
        lo = None if d[b][a] == inf else -d[b][a]
        hi = None if d[a][b] == inf else d[a][b]
        if not bound:
            unresolved = True
            result['requirements'].append(dict(id=row['id'], verdict='BINDING_UNRESOLVED', lag_bounds=None))
            continue
        joint.extend(extra)
        rlo, rhi = row['min'], row['max']
        impossible = (rlo is not None and hi is not None and hi < rlo) or (rhi is not None and lo is not None and lo > rhi)
        supported = (rlo is None or lo is not None and lo >= rlo) and (rhi is None or hi is not None and hi <= rhi)
        verdict = ('ORDER_CONTRADICTED' if impossible else 'ORDER_SUPPORTED' if supported
                   else 'TIME_UNAVAILABLE' if lo is None and hi is None else 'ORDER_AMBIGUOUS')
        result['requirements'].append(dict(id=row['id'], verdict=verdict, lag_bounds=[lo, hi]))
        if not supported and result['violating_schedule'] is None:
            # Negate one non-entailed bound in the integer time model.
            if rlo is not None and (lo is None or lo < rlo):
                neg = lag_edges(row['before'], row['after'], None, rlo - 1)
            else:
                neg = lag_edges(row['before'], row['after'], rhi + 1, None)
            result['violating_schedule'] = witness(names, closure(names, edges + neg))
    statuses = [x['verdict'] for x in result['requirements']]
    feasible = closure(names, joint)
    if 'ORDER_CONTRADICTED' in statuses:
        verdict = 'ORDER_CONTRADICTED'
    elif feasible is None:
        verdict = 'JOINT_ORDER_CONTRADICTED'
    elif unresolved:
        verdict = 'BINDING_UNRESOLVED'
    elif all(s == 'ORDER_SUPPORTED' for s in statuses):
        verdict = 'ORDER_SUPPORTED'
    elif 'TIME_UNAVAILABLE' in statuses:
        verdict = 'TIME_UNAVAILABLE'
    else:
        verdict = 'ORDER_AMBIGUOUS'
    if not unresolved:
        result['satisfying_schedule'] = witness(names, feasible)
    return dict(result, verdict=verdict)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('record', type=Path)
    args = parser.parse_args()
    try:
        data = json.loads(args.record.read_text(encoding='utf-8'))
        print(json.dumps(audit(data), indent=2, ensure_ascii=False, allow_nan=False))
    except (OSError, ValueError) as e:
        parser.exit(2, f'Invalid temporal record: {e}\n')


if __name__ == '__main__':
    main()
