#!/usr/bin/env python3
"""Compute declared scalar relative change; do not certify an experiment."""
import argparse
import json
import math


def compare(baseline, proposed, direction, threshold=0.10):
    if direction not in ('minimize', 'maximize'):
        raise ValueError('direction must be minimize or maximize')
    if not all(math.isfinite(x) for x in (baseline, proposed, threshold)):
        raise ValueError('all inputs must be finite')
    if threshold < 0:
        raise ValueError('threshold must be nonnegative')
    if baseline <= 0:
        return {'relative_gain': None, 'arithmetic_threshold_passed': None,
                'reason': 'Declare an absolute or domain-specific gate for a nonpositive baseline.'}
    delta = baseline - proposed if direction == 'minimize' else proposed - baseline
    gain = delta / baseline
    return {'relative_gain': gain, 'relative_gain_percent': 100 * gain,
            'arithmetic_threshold_passed': gain > threshold and not math.isclose(
                gain, threshold, rel_tol=1e-12, abs_tol=1e-15),
            'limitation': 'Arithmetic only; no baseline, uncertainty, overhead or validity audit.'}


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--baseline', type=float, required=True)
    p.add_argument('--proposed', type=float, required=True)
    p.add_argument('--direction', choices=['minimize', 'maximize'], required=True)
    p.add_argument('--threshold', type=float, default=.10)
    a = p.parse_args()
    print(json.dumps(compare(a.baseline, a.proposed, a.direction, a.threshold), indent=2))
