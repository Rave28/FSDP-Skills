"""Necessary checks for declared common-record linear aggregates; no source correction."""
import json
import re
import sys
from fractions import Fraction
from pathlib import Path


def rational(x):
    if type(x) is int:
        if x.bit_length() <= 256:
            return Fraction(x)
    elif isinstance(x, str) and len(x) <= 128 and re.fullmatch(r'[+-]?[0-9]+(?:/[0-9]+|\.[0-9]+)?', x):
        try:
            return Fraction(x)
        except (ValueError, ZeroDivisionError):
            pass
    raise ValueError('use bounded exact rational numbers, not floats or booleans')


def interval(x, nonnegative=False):
    if not isinstance(x, list) or len(x) != 2:
        raise ValueError('interval must contain two endpoints')
    a, b = map(rational, x)
    if a > b or (nonnegative and a < 0):
        raise ValueError('invalid interval')
    return a, b


def solve(d):
    if not isinstance(d, dict) or set(d) != {'kind', 'common_record_linear', 'components', 'total'}:
        raise ValueError('expected exactly kind, common_record_linear, components, total')
    kind = d['kind']
    if kind not in ('mean', 'sem') or type(d['common_record_linear']) is not bool:
        raise ValueError('unsupported kind or aggregation declaration')
    if not isinstance(d['components'], list) or not 2 <= len(d['components']) <= 100:
        raise ValueError('expected two to 100 components')
    parts = [interval(x, kind == 'sem') for x in d['components']]
    total = interval(d['total'], kind == 'sem')
    scope = ('Necessary interval check under declared common-record additive aggregation, '
             'common definitions, weights and SEM scaling; non-exclusion is not validation '
             'of source values, covariance, matching participants or biological interpretation.')
    if not d['common_record_linear']:
        return {'status': 'HOLD_UNQUALIFIED_AGGREGATION', 'scope': scope}
    upper = sum(b for a, b in parts)
    if kind == 'mean':
        lower = sum(a for a, b in parts)
    else:
        # For each centered component vector, use the reverse triangle inequality.
        # Independent admissible norm intervals imply this safe necessary enclosure.
        lower = max(Fraction(0), max(a - (upper - b) for a, b in parts))
    a, b = max(lower, total[0]), min(upper, total[1])
    return {'status': 'NOT_EXCLUDED_BY_CHECK' if a <= b else 'INCOMPATIBLE_UNDER_DECLARED_MODEL',
            'allowed_total': [str(lower), str(upper)],
            'overlap': [str(a), str(b)] if a <= b else None,
            'scope': scope}


def load(path):
    def unique(pairs):
        d = dict(pairs)
        if len(d) != len(pairs):
            raise ValueError('duplicate JSON key')
        return d
    def reject(s):
        raise ValueError('use exact rational strings')
    with Path(path).open('rb') as f:
        raw = f.read(100001)
    if len(raw) > 100000:
        raise ValueError('input exceeds limit')
    return json.loads(raw, object_pairs_hook=unique, parse_float=reject, parse_constant=reject)


if __name__ == '__main__':
    try:
        if len(sys.argv) != 2:
            raise ValueError('usage: aggregate_compatibility.py INPUT.json')
        print(json.dumps(solve(load(sys.argv[1])), indent=2))
    except (ValueError, TypeError, OSError, RecursionError, OverflowError) as e:
        print(json.dumps({'status': 'INVALID_INPUT', 'reason': str(e)}))
        sys.exit(2)
