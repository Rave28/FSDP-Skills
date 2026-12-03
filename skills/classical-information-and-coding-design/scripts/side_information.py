"""Exact deterministic one-use target coding with receiver side information."""
import itertools
import json
import sys
from pathlib import Path
from coding import channel, unique


def solve(d):
    if type(d) is not dict or set(d) != {'channel', 'worlds'}:
        raise ValueError('expected channel and worlds')
    W = channel(d['channel'])
    worlds = d['worlds']
    if type(worlds) is not list or not 1 <= len(worlds) <= 64:
        raise ValueError('world count 1..64')
    for w in worlds:
        if type(w) is not list or len(w) != 3 or any(type(s) is not str or not s or len(s) > 100 for s in w):
            raise ValueError('world = [sender record, receiver side record, target label], all nonempty strings')
    xs = sorted({w[0] for w in worlds})
    n, m = len(xs), len(W)
    if n > 8 or m**n > 250000:
        raise ValueError('exact enumeration cap: <=8 sender records and <=250000 assignments')
    supports = [{j for j, p in enumerate(row) if p > 0} for row in W]
    conflict = {}
    for a, b in itertools.combinations(worlds, 2):
        if a[1] != b[1] or a[2] == b[2]:
            continue
        i, j = sorted((xs.index(a[0]), xs.index(b[0])))
        if i == j:
            return {'status': 'INTRINSIC_TARGET_AMBIGUITY', 'witness': [a, b],
                    'scope': 'same sender and side record, different required target'}
        conflict.setdefault((i, j), [a, b])
    witnesses = [{'sender_records': [xs[i], xs[j]], 'worlds': v} for (i, j), v in sorted(conflict.items())]
    disjoint = [[not a.intersection(b) for b in supports] for a in supports]
    best = None
    count = 0
    feasible = 0
    for assignment in itertools.product(range(m), repeat=n):
        count += 1
        if not all(disjoint[assignment[i]][assignment[j]] for i, j in conflict):
            continue
        feasible += 1
        if best is None or len(set(assignment)) < len(set(best)):
            best = assignment
    out = {'assignments_examined': count, 'feasible_assignments': feasible,
           'conflict_witnesses': witnesses,
           'scope': 'all declared worlds, one channel use, deterministic sender using x only, receiver using (side,output), minimize distinct offered channel inputs; not bit length or asymptotic rate'}
    if best is None:
        return {'status': 'NO_FEASIBLE_ENCODER', **out}
    encoder = dict(zip(xs, best))
    decoder = {}
    for x, z, t in worlds:
        for y in sorted(supports[encoder[x]]):
            if decoder.setdefault((z, y), t) != t:
                raise ArithmeticError('decoder certificate mismatch')
    return {'status': 'MINIMUM_SYMBOL_ENCODER', 'minimum_symbols': len(set(best)),
            'encoder': encoder, 'decoder': [{'side': z, 'output': y, 'target': t} for (z,y),t in sorted(decoder.items())], **out}


if __name__ == '__main__':
    try:
        if len(sys.argv) != 2:
            raise ValueError('usage: side_information.py input.json (or -)')
        if sys.argv[1] == '-':
            raw = sys.stdin.buffer.read(1000001)
        else:
            with Path(sys.argv[1]).open('rb') as f:
                raw = f.read(1000001)
        if len(raw) > 1000000:
            raise ValueError('input too large')
        print(json.dumps(solve(json.loads(raw, object_pairs_hook=unique)), indent=2))
    except (ValueError, TypeError, KeyError, IndexError, ArithmeticError, OSError, RecursionError) as e:
        print(json.dumps({'status': 'INVALID_INPUT', 'reason': str(e)}), file=sys.stderr)
        sys.exit(2)
