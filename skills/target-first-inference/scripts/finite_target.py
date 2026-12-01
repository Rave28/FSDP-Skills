#!/usr/bin/env python3
"""Exact target identification and minimal offered categorical measurement subsets."""
import argparse
from itertools import combinations
import json
import sys


def atom(value):
    if type(value) not in (str, int, bool) or (type(value) is str and not value):
        raise ValueError('Categorical values must be nonempty strings, integers or booleans')
    return type(value).__name__, value


def analyze(data):
    if not isinstance(data, dict) or set(data) - {'models', 'measurements', 'observations'}:
        raise ValueError('Expected models, measurements and observations only')
    models = data.get('models')
    if not isinstance(models, list) or not 1 <= len(models) <= 256:
        raise ValueError('models must contain 1..256 items')
    targets = {}
    for item in models:
        if not isinstance(item, dict) or set(item) != {'id', 'target'}:
            raise ValueError('Each model needs id and target only')
        ident = item['id']
        if not isinstance(ident, str) or not ident or ident in targets:
            raise ValueError('Model IDs must be unique nonempty strings')
        atom(item['target'])
        targets[ident] = item['target']
    measurements = data.get('measurements', {})
    observations = data.get('observations', {})
    if not isinstance(measurements, dict) or not isinstance(observations, dict):
        raise ValueError('measurements and observations must be objects')
    for name, outcomes in measurements.items():
        if not isinstance(name, str) or not name or not isinstance(outcomes, dict) or set(outcomes) != set(targets):
            raise ValueError('Each measurement must cover exactly every model')
        for out in outcomes.values():
            atom(out)
    if set(observations) - set(measurements):
        raise ValueError('Observed measurement not offered')
    for out in observations.values():
        atom(out)
    feasible = [name for name in targets if all(atom(measurements[m][name]) == atom(value)
                                                 for m, value in observations.items())]
    result = {'scope': 'EXACT_FINITE_DETERMINISTIC_MODELS_ONLY',
              'feasible_models': feasible,
              'limits': 'The listed models and offered jointly feasible measurements are assumed exhaustive. No sampling noise or adaptive experiment design.'}
    if not feasible:
        result.update(status='INCONSISTENT_DATA', design={'status': 'NOT_APPLICABLE'}, target_values=[])
        return result
    distinct = {(atom(targets[n])) for n in feasible}
    target_values = []
    seen = set()
    for name in feasible:
        a = atom(targets[name])
        if a not in seen:
            seen.add(a)
            target_values.append(targets[name])
    result['target_values'] = target_values
    if len(distinct) == 1:
        result.update(status='TARGET_IDENTIFIED', target=targets[feasible[0]],
                      design={'status': 'NOT_NEEDED', 'minimum_count': 0, 'measurements': []})
        return result
    target_pairs = [(a, b) for a, b in combinations(feasible, 2)
                    if atom(targets[a]) != atom(targets[b])]
    result.update(status='TARGET_AMBIGUOUS', witness=list(target_pairs[0]))
    offered = sorted(set(measurements) - set(observations))
    covers = {m: {j for j, (a, b) in enumerate(target_pairs)
                   if atom(measurements[m][a]) != atom(measurements[m][b])}
              for m in offered}
    all_pairs = set(range(len(target_pairs)))
    covered = set().union(*covers.values()) if covers else set()
    if covered != all_pairs:
        witness_idx = min(all_pairs - covered)
        result['design'] = {'status': 'IMPOSSIBLE_WITH_OFFERED_MEASUREMENTS',
                            'indistinguishable_witness': list(target_pairs[witness_idx])}
        return result
    if len(offered) > 16:
        result['design'] = {'status': 'SEARCH_LIMIT', 'max_exact_measurements': 16,
                            'jointly_separable': True}
        return result
    for size in range(1, len(offered) + 1):
        for chosen in combinations(offered, size):
            covered = set().union(*(covers[m] for m in chosen))
            if covered == all_pairs:
                result['design'] = {'status': 'MINIMUM_FOUND', 'minimum_count': size,
                                    'measurements': list(chosen),
                                    'scope': 'Smallest supplied fixed jointly feasible subset; one minimizer only'}
                return result
    raise AssertionError('All pairs were separable but no subset was found')


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--input', required=True)
    args = ap.parse_args()
    try:
        with open(args.input, encoding='utf-8') as f:
            r = analyze(json.load(f))
    except (OSError, ValueError, KeyError, TypeError) as e:
        print(json.dumps({'status': 'INPUT_ERROR', 'error': str(e)}), file=sys.stderr)
        return 2
    print(json.dumps(r, indent=2, ensure_ascii=False))
    return 0


if __name__ == '__main__':
    sys.exit(main())
