#!/usr/bin/env python3
"""Exact row-space target identification for d=M*x; reject inconsistent supplied data."""
import argparse
import json
import sys
from pathlib import Path
from sympy import Matrix, Rational


def exact(value):
    if type(value) not in (int, str):
        raise ValueError('Use integers or exact rational strings, not booleans or floats')
    try:
        q = Rational(value)
    except (TypeError, ValueError, ZeroDivisionError) as exc:
        raise ValueError('Invalid rational value') from exc
    if q.is_Rational is not True or q.is_finite is not True:
        raise ValueError('Expected finite rational number')
    return q


def solve(data):
    if not isinstance(data, dict) or set(data) - {'matrix', 'target', 'observations'}:
        raise ValueError('Expected matrix, target and optional observations')
    rows, target = data.get('matrix'), data.get('target')
    if not isinstance(rows, list) or not rows or any(not isinstance(row, list) for row in rows):
        raise ValueError('matrix must be a nonempty list of rows')
    cols = len(rows[0])
    if cols == 0 or any(len(row) != cols for row in rows):
        raise ValueError('matrix must be nonempty rectangular')
    if not isinstance(target, list) or len(target) != cols:
        raise ValueError('target dimension must match matrix columns')
    M = Matrix([[exact(v) for v in row] for row in rows])
    t = Matrix([exact(v) for v in target])
    n_rows = len(rows)
    observations = None
    if 'observations' in data:
        vals = data['observations']
        if not isinstance(vals, list) or len(vals) != n_rows:
            raise ValueError('observations length must match matrix rows')
        observations = Matrix([exact(v) for v in vals])
    is_ident = M.col_join(t.T).rank() == M.rank()
    result = {
        'model': 'Exact unrestricted rational linear space d=M*x',
        'scope': 'EXACT_LINEAR_NO_SIDE_CONSTRAINTS',
        'identifiable': bool(is_ident), 'observation_rank': M.rank(),
        'claim_limits': 'Structural only; no physical feasibility, nonlinear constraints, positivity, noisy or uncertain observations',
    }
    if observations is not None:
        consistent = M.row_join(observations).rank() == M.rank()
        result['observations_consistent'] = bool(consistent)
        if not consistent:
            result['status'] = 'INCONSISTENT_DATA'
            result['certificate'] = 'rank([M|d]) > rank(M)'
            return result
        result['status'] = 'IDENTIFIED' if is_ident else 'AMBIGUOUS'
    else:
        result['status'] = 'STRUCTURAL_ONLY'
    if is_ident:
        weights, free = M.T.gauss_jordan_solve(t)
        if free:
            weights = weights.subs({var: 0 for var in free})
        weights = [exact(str(val)) for val in weights]
        if Matrix(1, n_rows, weights) * M != t.T:
            raise AssertionError('Recovery weights failed internal identity check')
        result['recovery_weights'] = list(map(str, weights))
        result['certificate'] = 'w^T*M=t^T'
        if observations is not None:
            result['recovered_target'] = str((Matrix(1, n_rows, weights)*observations)[0])
    else:
        v = next((v for v in M.nullspace() if (t.T*v)[0] != 0), None)
        if v is None or M*v != Matrix.zeros(n_rows, 1):
            raise AssertionError('Missing ambiguity witness')
        result['ambiguity_vector'] = list(map(str, v))
        result['target_change'] = str((t.T*v)[0])
        result['certificate'] = 'M*v=0 while t^T*v!=0'
        if observations is not None:
            state, free = M.gauss_jordan_solve(observations)
            if free:
                state = state.subs({var: 0 for var in free})
            result['compatible_state'] = list(map(str, state))
            result['alternative_state'] = list(map(str, state + v))
    return result


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('input', type=Path)
    args = ap.parse_args()
    try:
        data = json.loads(args.input.read_text(encoding='utf-8'))
        print(json.dumps(solve(data), ensure_ascii=False, indent=2))
    except (OSError, ValueError, TypeError, KeyError) as exc:
        print(json.dumps({'status': 'INPUT_ERROR', 'error': str(exc)}), file=sys.stderr)
        return 2
    return 0


if __name__ == '__main__':
    sys.exit(main())
