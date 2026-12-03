"""Exact finite equal-weight mean sensitivity; no inference about population or cause."""
import json
import sys
from fractions import Fraction


def unique_pairs(pairs):
    result = {}
    for k, v in pairs:
        if k in result:
            raise ValueError(f'duplicate JSON key: {k}')
        result[k] = v
    return result


def load_json(text):
    return json.loads(text, object_pairs_hook=unique_pairs)


def rational(x):
    if type(x) not in (str, int):
        raise ValueError('use integers or rational/decimal strings, not floats or booleans')
    try:
        return Fraction(x)
    except (ValueError, ZeroDivisionError) as exc:
        raise ValueError('invalid rational endpoint') from exc


def pair(x):
    if type(x) is not list or len(x) != 2:
        raise ValueError('each interval must be a two-element array')
    lo, hi = map(rational, x)
    if lo > hi:
        raise ValueError('reversed interval')
    return lo, hi


def parse(obj):
    if type(obj) is not dict or not {'intervals','k'} <= set(obj) or set(obj)-{'intervals','k','limits'}:
        raise ValueError('expected intervals, k, optional limits only')
    data, k = obj['intervals'], obj['k']
    limits = pair(obj.get('limits',[-1,1]))
    if type(data) is not list or not data or type(k) is not int or not 0 <= k < len(data):
        raise ValueError('require nonempty intervals and integer 0 <= k < n')
    intervals = list(map(pair, data))
    if any(lo < limits[0] or hi > limits[1] for lo,hi in intervals):
        raise ValueError('interval outside limits')
    return intervals,k,limits


def curve(intervals,k,limits):
    n = len(intervals)
    if not 0 <= k < n or limits[0] > limits[1] or any(not limits[0] <= lo <= hi <= limits[1] for lo,hi in intervals):
        raise ValueError('invalid domain')
    lower = sorted((lo for lo,_ in intervals),reverse=True)
    upper = sorted(hi for _,hi in intervals)
    sl, su = sum(lower), sum(upper)
    dl, du = 0, 0
    for j in range(k+1):
        if j:
            dl += lower[j-1]
            du += upper[j-1]
        deletion = ((sl-dl)/(n-j),(su-du)/(n-j))
        replacement = ((sl-dl+j*limits[0])/n,(su-du+j*limits[1])/n)
        yield deletion,replacement


def bounds(intervals,k,limits):
    return list(curve(intervals,k,limits))[-1]


def main():
    try:
        intervals,k,limits = parse(load_json(sys.stdin.read()))
        rows=[]
        for j,(d,r) in enumerate(curve(intervals,k,limits)):
            rows.append({'k':j,'deletion':list(map(str,d)),'replacement':list(map(str,r))})
        print(json.dumps({'n':len(intervals),'limits':list(map(str,limits)), 'scope':'finite equal-weight mean; Cartesian independent allowable intervals; at most k arbitrary pairs; no sampling or causal inference','rows':rows},indent=2))
    except (ValueError, TypeError, OverflowError) as exc:
        print(f'Invalid input: {exc}',file=sys.stderr)
        return 2
    return 0

if __name__=='__main__':
    sys.exit(main())
