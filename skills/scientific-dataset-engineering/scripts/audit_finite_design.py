#!/usr/bin/env python3
"""Finite categorical design audit. No model, network, fitting or physical validation."""
import argparse
from collections import defaultdict
from fractions import Fraction
import json
from pathlib import Path
import re
import sys


def unique_object(pairs):
    result = {}
    for k, v in pairs:
        if k in result:
            raise ValueError('duplicate JSON object key')
        result[k] = v
    return result


def nonempty_string(value):
    return isinstance(value, str) and bool(value.strip())


def strings(value, *, allow_empty=False):
    if not isinstance(value, list) or (not allow_empty and not value):
        raise ValueError('expected a list of nonempty strings')
    if not all(nonempty_string(x) for x in value) or len(set(value)) != len(value):
        raise ValueError('expected unique nonempty strings')
    return value


def object_map(value):
    if not isinstance(value, dict):
        raise ValueError('expected a JSON object')
    return value


def weight(value):
    # Reject floating point and booleans; rational strings are exact, not eval'ed.
    if type(value) is not int and not (isinstance(value, str) and re.fullmatch(r'[0-9]+(?:/[0-9]+)?', value)):
        raise ValueError('weight must be a positive integer or rational string')
    try:
        ans = Fraction(value)
    except (ValueError, ZeroDivisionError, OverflowError) as exc:
        raise ValueError('invalid rational weight') from exc
    if ans <= 0:
        raise ValueError('weight must be positive')
    return ans


def scalar_key(x):
    if x is None:
        return ('null', None)
    if type(x) in (int, str, bool):
        return (type(x).__name__, x)
    raise ValueError('observations require exact JSON scalar values: integer, string, boolean, null')


def validate(data):
    object_map(data)
    labels = strings(data.get('labels'))
    views = object_map(data.get('views'))
    if not views or not all(nonempty_string(k) for k in views):
        raise ValueError('views must have nonempty names')
    views = {k: strings(v) for k, v in views.items()}
    keys = set().union(*(set(v) for v in views.values()))
    required = object_map(data.get('required_strata', {}))
    if not all(nonempty_string(k) for k in required):
        raise ValueError('invalid required_strata split')
    required = {k: strings(v, allow_empty=True) for k, v in required.items()}
    rows = data.get('rows')
    if not isinstance(rows, list) or not rows:
        raise ValueError('rows must be a nonempty array')
    seen = set()
    parsed = []
    for row in rows:
        object_map(row)
        for k in ('id', 'split', 'stratum'):
            if not nonempty_string(row.get(k)):
                raise ValueError('row id, split and stratum must be nonempty strings')
        if row['id'] in seen:
            raise ValueError('duplicate row id')
        seen.add(row['id'])
        groups = strings(row.get('groups'))
        if any(':' not in g or not all(t.strip() for t in g.split(':', 1)) for g in groups):
            raise ValueError('isolation group IDs must be namespaced')
        obs = object_map(row.get('observations'))
        if set(obs) != keys:
            raise ValueError('observation keys must equal the union of declared view keys')
        obs = {k: scalar_key(v) for k, v in obs.items()}
        ref = object_map(row.get('reference'))
        if not nonempty_string(ref.get('basis')):
            raise ValueError('reference basis is required')
        allowed = frozenset(strings(ref.get('compatible_labels')))
        if not allowed <= set(labels):
            raise ValueError('reference label outside declared alphabet')
        parsed.append({'id':row['id'],'split':row['split'],'stratum':row['stratum'],'groups':groups,'weight':weight(row.get('weight')),'obs':obs,'allowed':allowed})
    return labels, views, required, parsed


def view_result(rows, fields, labels):
    fibers = defaultdict(list)
    for row in rows:
        fibers[tuple(row['obs'][k] for k in fields)].append(row)
    total = sum((r['weight'] for r in rows), Fraction(0))
    lower = upper = Fraction(0)
    conflicts = []
    all_exact = all(len(r['allowed']) == 1 for r in rows)
    for members in fibers.values():
        mass = sum((r['weight'] for r in members), Fraction(0))
        possible = defaultdict(Fraction)
        guaranteed = defaultdict(Fraction)
        common = set(labels)
        for r in members:
            common.intersection_update(r['allowed'])
            for label in r['allowed']:
                possible[label] += r['weight']
            if len(r['allowed']) == 1:
                guaranteed[next(iter(r['allowed']))] += r['weight']
        lower += mass - max(possible.values())
        # In every compatible completion, the heaviest class carries at
        # least each indivisible row, the known singleton mass, and the
        # average mass forced into any nonempty subset of labels.
        active = sorted(possible)
        forced_load = max(max(guaranteed.values(), default=Fraction(0)),
                          max(r['weight'] for r in members), mass/len(active))
        # Optional exact subset enumeration for small alphabets. This is
        # a lower bound on heaviest-class mass, not an integer assignment
        # solver. For larger alphabets the simpler bound stays sound.
        if len(active) <= 10 and not all(len(r['allowed']) == 1 for r in members):
            bit = {y: 1 << j for j, y in enumerate(active)}
            subset_mass = [Fraction(0) for _ in range(1 << len(active))]
            for r in members:
                mask = sum(bit[y] for y in r['allowed'])
                subset_mass[mask] += r['weight']
            # Subset-sum transform: sum masses with allowed set contained in S.
            for j in range(len(active)):
                for mask in range(1 << len(active)):
                    if mask & (1 << j):
                        subset_mass[mask] += subset_mass[mask ^ (1 << j)]
            forced_load = max(forced_load, max(subset_mass[m]/m.bit_count()
                              for m in range(1, 1 << len(active))))
        upper += mass - forced_load
        if not common:
            # Report identifiers, not raw features or labels; still a private artifact.
            conflicts.append(sorted(r['id'] for r in members))
    return {'fiber_count':len(fibers),'forced_conflict_fibers':len(conflicts),'conflicting_row_id_groups':conflicts,'all_reference_singletons':all_exact,'optimal_error_lower':str(lower/total),'optimal_error_upper':str(upper/total),'exact_finite_optimal_error':str(lower/total) if all_exact else None}


def audit(data):
    labels, views, required, rows = validate(data)
    group_splits = defaultdict(set)
    by_split = defaultdict(list)
    for r in rows:
        by_split[r['split']].append(r)
        for g in r['groups']:
            group_splits[g].add(r['split'])
    crossings = {g: sorted(s) for g, s in sorted(group_splits.items()) if len(s)>1}
    missing = {}
    for split, needed in required.items():
        present = {r['stratum'] for r in by_split.get(split, [])}
        absent = sorted(set(needed)-present)
        if absent:
            missing[split] = absent
    splits = {}
    for split, cohort in sorted(by_split.items()):
        splits[split] = {'row_count':len(cohort),'weight_sum':str(sum((r['weight'] for r in cohort), Fraction(0))),'ambiguous_reference_rows':sum(len(r['allowed'])!=1 for r in cohort),'strata':sorted({r['stratum'] for r in cohort}),'views':{name:view_result(cohort,fields,labels) for name,fields in sorted(views.items())}}
    return {'status':'DESCRIPTIVE_FINITE_AUDIT','scope':'Only declared features, categorical compatible labels, positive finite design weights and declared isolation IDs. Bounds concern optimal feature-only 0-1 error on each finite cohort; not trained-model risk, population risk, truth validation or a leakage-free certificate.','group_crossings':crossings,'missing_required_strata':missing,'splits':splits}


def reject_constant(_):
    raise ValueError('nonfinite JSON constant')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('private_design', type=Path)
    args=parser.parse_args()
    try:
        data=json.loads(args.private_design.read_text(encoding='utf-8'),object_pairs_hook=unique_object,parse_constant=reject_constant)
        result=audit(data)
    except (OSError, ValueError, TypeError, UnicodeError, RecursionError) as exc:
        print('Invalid design: '+str(exc),file=sys.stderr)
        return 2
    print(json.dumps(result,indent=2,ensure_ascii=False))
    return 0


if __name__=='__main__':
    sys.exit(main())
