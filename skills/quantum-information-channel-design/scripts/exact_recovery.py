"""Exact Knill-Laflamme certificate and deterministic logical recovery."""
import json
import sys
from pathlib import Path
import sympy as s
from quantum import matrix, simp, dump, unique


def solve(d):
    if type(d) is not dict or set(d) != {'encoding', 'kraus'}:
        raise ValueError('expected encoding and kraus')
    V = matrix(d['encoding'])
    n, k = V.shape
    if k > n or k > 4 or simp(V.H*V) != s.eye(k):
        raise ValueError('encoding must be an isometry, logical dimension <=4')
    raw = d['kraus']
    if type(raw) is not list or not 1 <= len(raw) <= 8:
        raise ValueError('1..8 Kraus matrices required')
    first = matrix(raw[0], cols=n)
    m = first.rows
    Es = [matrix(e, m, n) for e in raw]
    if simp(sum((E.H*E for E in Es), s.zeros(n))) != s.eye(n):
        raise ValueError('supplied physical channel must be trace preserving')
    As = [simp(E*V) for E in Es]
    C = s.zeros(len(As))
    for a, A in enumerate(As):
        for b, B in enumerate(As):
            M = simp(A.H*B)
            c = M[0,0]
            if M != c*s.eye(k):
                return {'status': 'NOT_EXACTLY_CORRECTABLE',
                        'witness': {'error_pair': [a,b], 'compressed_product': M,
                                    'scalar_candidate': c, 'residual': simp(M-c*s.eye(k))},
                        'scope': 'Knill-Laflamme necessary condition fails for exact deterministic correction of declared channel on code'}
            C[a,b] = c
    # Matrix-valued Gram-Schmidt; each inner product is scalar on logical space.
    Bs = []
    norms = []
    for A in As:
        B = A
        for D, norm in zip(Bs, norms):
            G = simp(D.H*A)
            if G != G[0,0]*s.eye(k):
                raise ArithmeticError('non-scalar syndrome overlap')
            B = simp(B-D*G[0,0]/norm)
        N = simp(B.H*B)
        norm = N[0,0]
        if N != norm*s.eye(k) or norm < 0:
            raise ArithmeticError('invalid syndrome norm')
        if norm:
            Bs.append(B)
            norms.append(norm)
    P = simp(sum((B*B.H/t for B,t in zip(Bs,norms)), s.zeros(m)))
    Rs = [simp(B.H/s.sqrt(t)) for B,t in zip(Bs,norms)]
    # Complete the recovery on the orthogonal complement by preparing logical |0>.
    complement = simp(s.eye(m)-P)
    for j in range(m):
        R = s.zeros(k,m)
        R[0,:] = complement[j,:]
        if R != s.zeros(k,m):
            Rs.append(R)
    if simp(sum((R.H*R for R in Rs), s.zeros(m))) != s.eye(m):
        raise ArithmeticError('recovery is not trace preserving')
    scalar_weight = s.S(0)
    for R in Rs:
        for A in As:
            M = simp(R*A)
            if M != M[0,0]*s.eye(k):
                raise ArithmeticError('recovered logical channel has non-scalar Kraus')
            scalar_weight += s.conjugate(M[0,0])*M[0,0]
    if s.simplify(scalar_weight) != 1:
        raise ArithmeticError('logical identity channel normalization failed')
    return {'status': 'EXACT_RECOVERY', 'gram': C, 'syndrome_rank': len(Bs),
            'syndrome_projector': P, 'recovery_kraus': Rs, 'logical_scalar_weight': s.S(1),
            'scope': 'exact CPTP channel with admitted rational-complex Kraus operators; recovery to logical space, all logical states and entangled references, no physical implementation claim'}


if __name__ == '__main__':
    try:
        if len(sys.argv) != 2:
            raise ValueError('usage: exact_recovery.py input.json (or -)')
        if sys.argv[1] == '-':
            raw = sys.stdin.buffer.read(1000001)
        else:
            with Path(sys.argv[1]).open('rb') as f:
                raw = f.read(1000001)
        if len(raw) > 1000000:
            raise ValueError('input too large')
        print(json.dumps(solve(json.loads(raw, object_pairs_hook=unique)), default=dump, indent=2))
    except (ValueError, TypeError, KeyError, IndexError, ArithmeticError, OSError, RecursionError) as e:
        print(json.dumps({'status': 'INVALID_INPUT', 'reason': str(e)}), file=sys.stderr)
        sys.exit(2)
