#!/usr/bin/env python3
"""Exact row-span identifiability for linear observations d=M*x and target t*x.

Input JSON: {"matrix": [[...], ...], "target": [...], "observations": [...]?}
Entries must be integers or exact rational strings such as "2/3".
This is a *linear* structural result, not a noise, positivity, or physics test.
"""
import argparse
import json
import sys
from pathlib import Path

from sympy import Matrix, Rational


def exact(v):
    if isinstance(v, bool) or not isinstance(v, (int, str)):
        raise ValueError("Use integers or exact rational strings; no booleans/floats")
    value = Rational(v)
    if value.is_Rational is not True or value.is_finite is not True:
        raise ValueError("Entries must be finite exact rational numbers")
    return value


def solve(payload):
    if not isinstance(payload, dict):
        raise ValueError("Input must be an object")
    rows = payload.get("matrix")
    target = payload.get("target")
    if not isinstance(rows, list) or not rows or not all(isinstance(r, list) for r in rows):
        raise ValueError("matrix must be a nonempty list of row lists")
    n = len(rows[0])
    if not n or any(len(r) != n for r in rows):
        raise ValueError("matrix must be nonempty and rectangular")
    if not isinstance(target, list) or len(target) != n:
        raise ValueError("target length must equal matrix column count")
    A = Matrix([[exact(v) for v in row] for row in rows])
    t = Matrix([exact(v) for v in target])
    m = len(rows)
    d = None
    if "observations" in payload:
        data = payload["observations"]
        if not isinstance(data, list) or len(data) != m:
            raise ValueError("observations length must equal matrix row count")
        d = Matrix([exact(v) for v in data])
    result = {
        "model": "exact linear map d=M*x over rational vector space",
        "measurements": m,
        "unknowns": n,
        "observation_rank": A.rank(),
        "claim_limits": "Structural only. No treatment of physical feasibility, additional side constraints, noise, nonlinear observations or unknown calibration gains.",
    }
    identifiable = A.col_join(t.T).rank() == A.rank()
    result["identifiable"] = identifiable
    result["status"] = "STRUCTURAL_ONLY"
    if d is not None:
        consistent = A.row_join(d).rank() == A.rank()
        result["observations_consistent"] = consistent
        if not consistent:
            result["status"] = "INCONSISTENT_DATA"
            result["certificate"] = "rank([M|d]) > rank(M): no state satisfies the supplied exact observations"
            return result
        result["status"] = "IDENTIFIED" if identifiable else "AMBIGUOUS"
    if identifiable:
        weight_expr, free = A.T.gauss_jordan_solve(t)
        if free:
            weight_expr = weight_expr.subs({symbol: 0 for symbol in free})
        weights = [exact(str(w)) for w in weight_expr]
        if (Matrix(1, m, weights) * A) != t.T:
            raise AssertionError("Internal error: recovery weights do not reconstruct target")
        result["recovery_weights"] = [str(w) for w in weights]
        result["certificate"] = "w^T*M=t^T; target=w^T*d for any exact consistent observations"
        if d is not None:
            result["recovered_target"] = str((Matrix(1, m, weights) * d)[0])
    else:
        vec = next((v for v in A.nullspace() if (t.T * v)[0] != 0), None)
        if vec is None or A * vec != Matrix.zeros(m, 1):
            raise AssertionError("Internal error: no separating nullspace witness")
        result["ambiguity_vector"] = [str(v) for v in vec]
        result["target_change"] = str((t.T * vec)[0])
        result["certificate"] = "M*v=0 but t^T*v!=0; x and x+v have identical observations and different target"
        if d is not None:
            state, free = A.gauss_jordan_solve(d)
            state = state.subs({symbol: 0 for symbol in free})
            result["compatible_state"] = [str(x) for x in state]
            result["alternative_state"] = [str(x) for x in state + vec]
            result["note"] = "Both witnesses satisfy the supplied observations in the unrestricted rational domain; side constraints are not checked."
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="JSON input file")
    args = parser.parse_args()
    try:
        payload = json.loads(args.input.read_text(encoding="utf-8"))
        if not isinstance(payload, dict):
            raise ValueError("Input JSON must be an object")
        print(json.dumps(solve(payload), indent=2, ensure_ascii=False))
    except (OSError, ValueError, TypeError, KeyError) as exc:
        print(json.dumps({"error": str(exc)}), file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
