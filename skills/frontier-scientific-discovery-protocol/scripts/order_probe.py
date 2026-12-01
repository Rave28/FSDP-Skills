"""Exact affine order contrasts and shortest common revealing suffixes.

Finite rational model only. Does not infer actions, prepare a physical state,
certify action feasibility, or execute interventions. Words are chronological.
"""
from fractions import Fraction
from collections import deque


def _rational(value):
    if isinstance(value, bool) or not isinstance(value, (int, Fraction)):
        raise ValueError('exact int or Fraction required')
    return Fraction(value)


def _vector(value, n=None):
    if not isinstance(value, (tuple, list)) or not value:
        raise ValueError('nonempty vector required')
    v = tuple(_rational(x) for x in value)
    if n is not None and len(v) != n:
        raise ValueError('vector dimension mismatch')
    return v


def _matrix(value, n):
    if not isinstance(value, (tuple, list)) or len(value) != n:
        raise ValueError('square matrix required')
    return tuple(_vector(r, n) for r in value)


def _affine(value, n):
    if not isinstance(value, (tuple, list)) or len(value) != 2:
        raise ValueError('affine map must be (matrix, offset)')
    return _matrix(value[0], n), _vector(value[1], n)


def _dot(a, b):
    return sum((x*y for x, y in zip(a,b)), Fraction(0))


def _mv(m, x):
    return tuple(_dot(r, x) for r in m)


def order_difference(first, second, state):
    """G(F(x))-F(G(x)) for F=(A,a), G=(B,b), using the commutator identity."""
    x = _vector(state)
    A, a = _affine(first, len(x))
    B, b = _affine(second, len(x))
    bax, abx = _mv(B, _mv(A, x)), _mv(A, _mv(B, x))
    ba, ab = _mv(B, a), _mv(A, b)
    return tuple(u-v+p-q+r-s for u,v,p,q,r,s in zip(bax,abx,ba,ab,b,a))


def shortest_suffix(difference, readout, library):
    """Search the row orbit using a breadth-first independent basis.

    library: sequence of (unique nonempty string, square linear part).
    Return a shortest chronological word and signed contrast, or an invariant
    row-span certificate of blindness under *all* words in the given library.
    Affine offsets of common suffix maps cancel in the difference dynamics.
    """
    d = _vector(difference)
    n = len(d)
    c = _vector(readout, n)
    if not isinstance(library, (tuple, list)):
        raise ValueError('library must be a sequence')
    actions, names = [], set()
    for item in library:
        if not isinstance(item, (tuple, list)) or len(item) != 2:
            raise ValueError('library entries must be (label, matrix)')
        name, matrix = item
        if not isinstance(name, str) or not name.strip() or name in names:
            raise ValueError('unique nonempty labels required')
        names.add(name)
        actions.append((name, tuple(zip(*_matrix(matrix,n)))))
    basis, echelon, queue = [], [], deque()

    def admit(row, word):
        residual = list(row)
        for pivot, normal in echelon:
            factor = residual[pivot]
            residual = [v-factor*u for v,u in zip(residual, normal)]
        pivot = next((i for i,v in enumerate(residual) if v), None)
        if pivot is None:
            return False
        scale = residual[pivot]
        echelon.append((pivot, tuple(v/scale for v in residual)))
        basis.append(row)
        queue.append((row,word))
        return True

    admit(c, ())
    while queue:
        row, word = queue.popleft()
        contrast = _dot(row,d)
        if contrast:
            return {'status':'REVEALING_SUFFIX', 'word':word,
                    'contrast':contrast, 'basis':tuple(basis)}
        for name, columns in actions:
            # Right-multiply row, which PREPENDS the action chronologically.
            admit(tuple(_dot(row,col) for col in columns), (name,)+word)
    return {'status':'BLIND_FOR_ALL_WORDS', 'word':None,
            'contrast':Fraction(0), 'basis':tuple(basis)}
