"""Exact target analysis for an explicitly enumerated categorical model class."""
import argparse
import itertools
import json
import sys

MAX_MODELS = 256
MAX_DESIGN_MEASUREMENTS = 16

def atom(value):
    """Categorical identity is type-sensitive; no implicit numeric coercion."""
    if type(value) not in (str, int, bool) or (isinstance(value, str) and not value):
        raise ValueError('Values must be nonempty strings, integers or booleans; floats/null/containers are unsupported.')
    return type(value).__name__, value

def analyze(payload):
    if not isinstance(payload, dict) or set(payload) - {'models', 'measurements', 'observations'}:
        raise ValueError('Expected models, optional measurements and observations only.')
    models = payload.get('models')
    if not isinstance(models, list) or not 1 <= len(models) <= MAX_MODELS:
        raise ValueError(f'models must contain 1..{MAX_MODELS} explicitly enumerated models.')
    target = {}
    for model in models:
        if not isinstance(model, dict) or set(model) != {'id', 'target'}:
            raise ValueError('Each model must contain exactly id and target.')
        name = model['id']
        if not isinstance(name, str) or not name or name in target:
            raise ValueError('Model IDs must be unique nonempty strings.')
        atom(model['target'])
        target[name] = model['target']
    measurements = payload.get('measurements', {})
    observations = payload.get('observations', {})
    if not isinstance(measurements, dict) or not isinstance(observations, dict):
        raise ValueError('measurements and observations must be objects.')
    for name, outcomes in measurements.items():
        if not isinstance(name, str) or not name or not isinstance(outcomes, dict) or set(outcomes) != set(target):
            raise ValueError('Every named measurement must provide exactly one outcome per model ID.')
        for value in outcomes.values():
            atom(value)
    if set(observations) - set(measurements):
        raise ValueError('Every observation must name a supplied measurement.')
    for value in observations.values():
        atom(value)
    feasible = [i for i in target if all(atom(measurements[name][i]) == atom(value)
                                        for name, value in observations.items())]
    result = {'scope': 'EXACT_SUPPLIED_FINITE_MODEL_LIST_ONLY',
              'design_class': 'FIXED_NONADAPTIVE_CATEGORICAL_MEASUREMENTS',
              'feasible_models': feasible, 'target_values': []}
    if not feasible:
        result.update(status='INCONSISTENT_DATA', design={'status': 'NOT_APPLICABLE'})
        return result
    seen = set()
    for i in feasible:
        if atom(target[i]) not in seen:
            seen.add(atom(target[i])); result['target_values'].append(target[i])
    if len(seen) == 1:
        result.update(status='TARGET_IDENTIFIED', target=target[feasible[0]],
                      design={'status': 'NOT_NEEDED', 'measurements': [], 'minimum_count': 0})
        return result
    pairs = [(a,b) for a,b in itertools.combinations(feasible, 2) if atom(target[a]) != atom(target[b])]
    result.update(status='TARGET_AMBIGUOUS', witness=list(pairs[0]))
    names = sorted(set(measurements) - set(observations))
    # Each pair with distinct targets must be split by at least one selected measurement.
    covers = {name: {j for j,(a,b) in enumerate(pairs)
                     if atom(measurements[name][a]) != atom(measurements[name][b])} for name in names}
    all_pairs = set(range(len(pairs)))
    joint = set().union(*(covers[name] for name in names))
    if joint != all_pairs:
        unsplit = min(all_pairs - joint)
        result['design'] = {'status': 'IMPOSSIBLE_WITH_OFFERED_MEASUREMENTS',
                            'indistinguishable_witness': list(pairs[unsplit])}
        return result
    if len(names) > MAX_DESIGN_MEASUREMENTS:
        result['design'] = {'status': 'SEARCH_LIMIT', 'jointly_separable': True,
                            'measurement_count': len(names), 'exact_search_limit': MAX_DESIGN_MEASUREMENTS}
        return result
    for size in range(1, len(names)+1):
        for chosen in itertools.combinations(names, size):
            if set().union(*(covers[name] for name in chosen)) == all_pairs:
                result['design'] = {'status': 'MINIMUM_FOUND', 'measurements': list(chosen),
                                    'minimum_count': size,
                                    'scope': 'One minimum subset; other minimizers may exist.'}
                return result
    raise AssertionError('Joint separability was checked but no subset found.')

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', required=True)
    args=parser.parse_args()
    try:
        with open(args.input, encoding='utf-8') as stream:
            result=analyze(json.load(stream))
    except (ValueError, OSError) as exc:
        print(json.dumps({'status':'INPUT_ERROR','message':str(exc)}),file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0

if __name__ == '__main__':
    sys.exit(main())
