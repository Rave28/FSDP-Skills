"""Sharp minimum conjunction count over independent cardinality-bounded columns.
Each column shares the same admitted nonempty child universe; its true set is
restricted only by known masks and an inclusive count band. No source retrieval,
authentication, joint constraint inference, or native provider registration.
"""


def analyze(n, columns, literals):
    """Return exact min count, possible and certain row masks, and a Hall cut.

    columns: {atom: (known_true_mask, known_false_mask, min_true, max_true)}.
    literals: iterable of (atom, bool_positive); empty conjunction is true.
    All declared columns must be feasible, including unused columns.
    Masks are nonnegative Python ints in the same ordered n-row universe.
    Exact source/row/evaluator/consumer binding is an external prerequisite.
    upper_count_outer is only a sound upper bound, not necessarily attained.
    At most 12 distinct literals; larger queries require another exact route.
    """
    if type(n) is not int or n <= 0 or not isinstance(columns, dict):
        raise ValueError('nonempty integer universe and column map required')
    full = (1 << n) - 1
    facts = {}
    for atom, row in columns.items():
        if type(atom) is not str or not atom or not isinstance(row, (tuple, list)) or len(row) != 4:
            raise ValueError('invalid atom or column')
        t, f, lo, hi = row
        if any(type(x) is not int for x in row) or not (0 <= t <= full and 0 <= f <= full and 0 <= lo <= hi <= n) or t & f:
            raise ValueError('invalid masks or count band')
        lo, hi = max(lo, t.bit_count()), min(hi, n - f.bit_count())
        if lo > hi:
            raise ValueError('inconsistent column evidence')
        facts[atom] = (t, f, lo, hi)
    signed = set()
    for lit in literals:
        if not isinstance(lit, (tuple, list)) or len(lit) != 2:
            raise ValueError('signed literal required')
        atom, positive = lit
        if type(atom) is not str or atom not in facts or type(positive) is not bool:
            raise ValueError('unknown atom or invalid polarity')
        signed.add((atom, positive))
    if any((a, not p) in signed for a, p in signed):
        return dict(status='NO_MATCH', min_count=0, possible_rows=0, certain_rows=0,
                    upper_count_outer=0, simple_lower=0, hall_rows=0,
                    hall_capacity=0, hall_columns=(), method='CONTRADICTION')
    signed = sorted(signed)
    k = len(signed)
    if k > 12:
        raise ValueError('HOLD_LITERAL_CAP_USE_DIRECT_FLOW')
    fixed_fail = 0
    certain, possible = full, full
    upper = n
    eligible, caps = [], []
    for atom, positive in signed:
        t, f, lo, hi = facts[atom]
        if not positive:
            t, f, lo, hi = f, t, n - hi, n - lo
        free = full ^ (t | f)
        fixed_fail |= f
        certain &= full ^ f if lo == n - f.bit_count() else t
        possible &= full ^ f if hi > t.bit_count() else t
        upper = min(upper, hi)
        eligible.append(free)
        caps.append(n - lo - f.bit_count())
    remaining = full ^ fixed_fail
    simple = max(certain.bit_count(), remaining.bit_count() - sum(caps), 0)
    # J contains every allowed optional failure column of a cut row.
    # Complement union gives the other rows; Hall deficiency is exact.
    all_sets = (1 << k) - 1
    if len(set(eligible)) <= 1:
        # Common observed rows: all optional failure sets coincide. Only the
        # empty and full column cuts can maximize deficiency.
        cut_rows = remaining & ~(eligible[0] if k else 0)
        best, cut, cut_capacity = cut_rows.bit_count(), 0, 0
        total = sum(caps)
        deficit = remaining.bit_count() - total
        if deficit > best:
            best, cut, cut_rows, cut_capacity = deficit, all_sets, remaining, total
        method = 'UNIFORM_DIRECT'
    else:
        unions = [0] * (all_sets + 1)
        capacities = [0] * (all_sets + 1)
        for mask in range(1, all_sets + 1):
            bit = mask & -mask
            j = bit.bit_length() - 1
            prev = mask ^ bit
            unions[mask] = unions[prev] | eligible[j]
            capacities[mask] = capacities[prev] + caps[j]
        best, cut, cut_rows = -1, 0, 0
        for mask in range(all_sets + 1):
            rows = remaining & ~unions[all_sets ^ mask]
            deficit = rows.bit_count() - capacities[mask]
            if deficit > best:
                best, cut, cut_rows = deficit, mask, rows
        cut_capacity = capacities[cut]
        method = 'HALL_SUBSETS'
    return dict(status='ALL_WORLDS_MATCH' if best else 'NO_MATCH' if not possible else 'UNRESOLVED',
                min_count=best, possible_rows=possible, certain_rows=certain,
                upper_count_outer=min(upper, possible.bit_count()), simple_lower=simple,
                hall_rows=cut_rows, hall_capacity=cut_capacity, method=method,
                hall_columns=tuple(signed[j] for j in range(k) if cut >> j & 1))
