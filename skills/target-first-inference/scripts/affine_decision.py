#!/usr/bin/env python3
"""Exact robust ranking of affine action outcomes under a shared rectangular uncertainty set.

Independent disturbances MUST receive different variable IDs. Shared latent variables
MUST receive the same ID. This tool does not infer that coupling from data.
"""
import argparse
from fractions import Fraction as Q
import json
import sys


def rational(value):
    if type(value) not in (str, int):
        raise ValueError('Use integer or exact rational string, never floating-point or boolean')
    try:
        r = Q(value)
    except (ValueError, ZeroDivisionError) as e:
        raise ValueError('Invalid exact rational') from e
    return r


def affine_interval(intercept, coeffs, bounds):
    low = high = intercept
    for name, coeff in coeffs.items():
        lo, hi = bounds[name]
        low += coeff * (lo if coeff >= 0 else hi)
        high += coeff * (hi if coeff >= 0 else lo)
    return low, high


def analyze(data):
    if not isinstance(data, dict) or set(data) - {'bounds', 'actions', 'objective'}:
        raise ValueError('Expected bounds, actions and optional objective only')
    bounds0, actions0 = data.get('bounds'), data.get('actions')
    objective = data.get('objective', 'maximize')
    if objective not in ('maximize', 'minimize'):
        raise ValueError('objective must be maximize or minimize')
    if not isinstance(bounds0, dict) or len(bounds0) > 16:
        raise ValueError('bounds must be an object with at most 16 variables')
    if not isinstance(actions0, list) or not 2 <= len(actions0) <= 32:
        raise ValueError('actions must contain 2..32 alternatives')
    bounds = {}
    for name, pair in bounds0.items():
        if not isinstance(name, str) or not name or not isinstance(pair, list) or len(pair) != 2:
            raise ValueError('Each variable needs a name and [lower, upper]')
        lower, upper = map(rational, pair)
        if lower > upper:
            raise ValueError('Reversed bound')
        bounds[name] = lower, upper
    actions = {}
    for action in actions0:
        if not isinstance(action, dict) or set(action) != {'id', 'intercept', 'coeffs'}:
            raise ValueError('Each action has id, intercept and coeffs')
        ident, coeffs0 = action['id'], action['coeffs']
        if not isinstance(ident, str) or not ident or ident in actions or '>' in ident:
            raise ValueError('Action IDs must be unique, nonempty strings without >')
        if not isinstance(coeffs0, dict) or any(not isinstance(n, str) or n not in bounds for n in coeffs0):
            raise ValueError('Every action coefficient must use a declared nuisance variable')
        coeffs = {name: rational(val) for name, val in coeffs0.items()}
        actions[ident] = rational(action['intercept']), coeffs
    outcomes = {a: affine_interval(*c, bounds) for a, c in actions.items()}
    comparisons = {}
    strict_winners = []
    direction = 1 if objective == 'maximize' else -1
    for a, (base_a, coeff_a) in actions.items():
        robust = True
        for b, (base_b, coeff_b) in actions.items():
            if a == b:
                continue
            coef = {var: direction * (coeff_a.get(var, 0) - coeff_b.get(var, 0)) for var in bounds}
            diff = affine_interval(direction * (base_a - base_b), coef, bounds)
            ok = diff[0] > 0
            comparisons[f'{a}>{b}'] = {'advantage_bounds': list(map(str, diff)),
                                        'strictly_better_for_all_states': ok}
            if not ok:
                robust = False
        if robust:
            strict_winners.append(a)
    if len(strict_winners) > 1:
        raise AssertionError('Two distinct actions cannot each strictly dominate the other')
    result = {'scope': 'AFFINE_RECTANGULAR_EXACT_SHARED_VARIABLE_IDS',
              'status': 'ROBUST_WINNER' if strict_winners else 'NO_UNIVERSAL_STRICT_WINNER',
              'objective': objective, 'winner': strict_winners[0] if strict_winners else None,
              'outcome_bounds': {n: list(map(str, v)) for n, v in outcomes.items()},
              'pairwise': comparisons,
              'limits': 'Rectangular uncertainty only; affine outcomes assumed correct. Variable IDs encode sharing, not observed or inferred coupling. No noisy calibration, causal identification, feasible intervention or optimal mixed policy.'}
    return result


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--input', required=True)
    args = ap.parse_args()
    try:
        with open(args.input, encoding='utf-8') as f:
            output = analyze(json.load(f))
    except (OSError, ValueError, KeyError, TypeError) as err:
        print(json.dumps({'status': 'INPUT_ERROR', 'error': str(err)}), file=sys.stderr)
        return 2
    print(json.dumps(output, indent=2, ensure_ascii=False))
    return 0


if __name__ == '__main__':
    sys.exit(main())
