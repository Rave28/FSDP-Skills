"""Small exact aids for explicitly declared finite strategic decision models.

No estimated probabilities, world construction, or real-world policy guarantees.
Losses are rational (integer, Fraction, or rational string), lower is better.
None denotes an explicitly unavailable action, not an unknown loss.
"""
from fractions import Fraction


def rational(value):
    if type(value) is int or isinstance(value, Fraction) or isinstance(value, str):
        try:
            return Fraction(value)
        except (ValueError, ZeroDivisionError):
            pass
    raise ValueError('Expected an exact rational; floats, booleans and unknowns not admitted')


def minimax_by_observation(losses, partition):
    """Return (exact loss, action indices per observation cell), or (None,None).

    One deterministic action per cell; no shared cross-cell resource budget.
    Each row is an action, each column the same named world in all rows.
    All actions with None in a cell are infeasible for that cell. Input must
    cover every world exactly once; completeness is an external assumption.
    """
    if not isinstance(losses, (list, tuple)) or not losses or not all(isinstance(r,(list,tuple)) for r in losses):
        raise ValueError('Expected a nonempty action-by-world matrix')
    n = len(losses[0])
    if n == 0 or any(len(r)!=n for r in losses):
        raise ValueError('Every action must cover the same nonempty world set')
    values = [[None if v is None else rational(v) for v in r] for r in losses]
    if not isinstance(partition,(list,tuple)) or not partition or any(not isinstance(c,(list,tuple)) or not c for c in partition):
        raise ValueError('Expected nonempty observation cells')
    flat=[w for cell in partition for w in cell]
    if any(type(w) is not int for w in flat) or sorted(flat)!=list(range(n)):
        raise ValueError('Partition must cover every world exactly once')
    worst, policy = [], []
    for cell in partition:
        choices=[(max(row[w] for w in cell),a) for a,row in enumerate(values)
                 if all(row[w] is not None for w in cell)]
        if not choices:
            return None,None
        value, action = min(choices)
        worst.append(value);policy.append(action)
    return max(worst),tuple(policy)


def paired_difference(rows):
    """Exact min/max of A-B over explicitly paired, comparable loss rows."""
    if not isinstance(rows,(list,tuple)) or not rows:
        raise ValueError('Nonempty paired rows required; marginals are insufficient')
    if any(not isinstance(row,(list,tuple)) or len(row)!=2 for row in rows):
        raise ValueError('Each row must be an actual pair in one world')
    diffs=[rational(a)-rational(b) for a,b in rows]
    return min(diffs),max(diffs)
