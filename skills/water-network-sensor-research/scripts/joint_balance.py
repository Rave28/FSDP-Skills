"""Exact two-sector balance bounds with a shared opposing cut-meter error.

All values are rational volumes in the same synchronized window.
This is an abstract residual model, not a calibrated hydraulic network.
"""
from fractions import Fraction
import argparse
import json


def bounds(r_a, r_b, m_a, m_b, e_a, e_b, cut):
    """Return exact attainable intervals and endpoint witnesses, or None."""
    r_a, r_b, m_a, m_b, e_a, e_b, cut = map(
        Fraction, (r_a, r_b, m_a, m_b, e_a, e_b, cut)
    )
    if min(m_a, m_b, e_a, e_b, cut) < 0:
        raise ValueError("nuisance bounds must be nonnegative")
    lo = max(-cut, -r_b - e_b)
    hi = min(cut, r_a + e_a)
    if lo > hi:
        return None

    def sectors(c):
        a, b = r_a - c, r_b + c
        return ((max(0, a - m_a - e_a), a + e_a),
                (max(0, b - m_b - e_b), b + e_b))

    def witness(c, l_a, l_b):
        def nuisance(residual, loss, error_bound):
            q = residual - loss
            missed = max(0, q - error_bound)
            return missed, q - missed
        ma, ea = nuisance(r_a - c, l_a, e_a)
        mb, eb = nuisance(r_b + c, l_b, e_b)
        assert 0 <= ma <= m_a and 0 <= mb <= m_b
        assert abs(ea) <= e_a and abs(eb) <= e_b
        assert l_a >= 0 and l_b >= 0
        assert l_a + ma + ea + c == r_a
        assert l_b + mb + eb - c == r_b
        return {"cut_error": c, "loss_a": l_a, "loss_b": l_b,
                "missed_a": ma, "missed_b": mb, "error_a": ea, "error_b": eb}

    candidates = {lo, hi}
    for kink in (r_a - m_a - e_a, -r_b + m_b + e_b):
        if lo <= kink <= hi:
            candidates.add(kink)
    c_min = min(candidates, key=lambda c: (sum(x[0] for x in sectors(c)), c))
    a_min, b_min = (x[0] for x in sectors(c_min))
    a_max, b_max = (x[1] for x in sectors(lo))
    return {
        "feasible_cut": (lo, hi),
        "loss_a": (sectors(hi)[0][0], sectors(lo)[0][1]),
        "loss_b": (sectors(lo)[1][0], sectors(hi)[1][1]),
        "total_loss": (a_min + b_min, a_max + b_max),
        "total_min_witness": witness(c_min, a_min, b_min),
        "total_max_witness": witness(lo, a_max, b_max),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("values", nargs=7, metavar="VALUE",
                        help="r_a r_b M_a M_b E_a E_b C (rationals)")
    args = parser.parse_args()
    try:
        result = bounds(*args.values)
    except (ValueError, ZeroDivisionError) as exc:
        parser.error(str(exc))
    print(json.dumps({"status": "MODEL_INCONSISTENT" if result is None else
                      "CONDITIONAL_MODEL", "result": result},
                     default=str, indent=2))


if __name__ == "__main__":
    main()
