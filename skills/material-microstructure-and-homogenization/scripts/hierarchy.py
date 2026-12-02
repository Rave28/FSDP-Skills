"""Exact joint inverse design for two reciprocal scalar 2-D homogenized laws.

Use rational feasibility inequalities and an algebraic two-level laminate
witness. No evaluation of expression strings; no numerical solver or search.
The two laws share geometry and a fixed phase inventory. See hierarchy.md.
"""
from dataclasses import dataclass
from fractions import Fraction as F
import re
from exact_io import arr, cli, keys, obj, q


@dataclass(frozen=True)
class Model:
    mode: str
    phases: tuple
    fraction: F
    primary: F
    secondary: F
    cap: F
    primary_boundary: str
    secondary_boundary: str
    error: F
    H: F
    V: F

    @property
    def d(self):
        return self.H * self.V

    @property
    def both_gradient(self):
        return self.primary_boundary == self.secondary_boundary == 'gradient'

    @property
    def lower_pair(self):
        """Necessary nominal targets, clipped to the spectral lower bounds."""
        return max(self.H, self.primary), max(1 / self.V, self.secondary / (1 - self.error))


def model(d):
    obj(d)
    mode = d.get('mode')
    if mode not in ('pair', 'thresholds'):
        raise ValueError('mode must be pair or thresholds')
    optional = ['coupling_max']
    if mode == 'thresholds':
        optional += ['primary_boundary', 'secondary_boundary', 'reciprocal_error']
    keys(d, ['mode', 'phase_values', 'fraction', 'primary', 'secondary'], optional)
    k1, k2 = (q(v) for v in arr(d['phase_values'], 2))
    f, p, s = (q(d[k]) for k in ('fraction', 'primary', 'secondary'))
    cap, error = q(d.get('coupling_max', 1)), q(d.get('reciprocal_error', 0))
    pb, sb = d.get('primary_boundary', 'gradient'), d.get('secondary_boundary', 'gradient')
    if min(k1, k2, p, s) <= 0 or not 0 <= f <= 1:
        raise ValueError('positive phases and targets; fraction in [0,1]')
    if not 0 <= cap <= 1 or not 0 <= error < 1:
        raise ValueError('coupling cap in [0,1] and reciprocal error in [0,1)')
    if pb not in ('gradient', 'blocked') or sb not in ('gradient', 'blocked'):
        raise ValueError('boundaries must be gradient or blocked')
    H = 1 / (f / k1 + (1-f) / k2)
    V = f*k1 + (1-f)*k2
    return Model(mode, (k1, k2), f, p, s, cap, pb, sb, error, H, V)


def pair_violations(m, p, s):
    """All entries are exact contradictory necessary inequalities."""
    bad = {}
    def need(code, left, right):
        if left > right:
            bad[code] = {'required': 'left <= right', 'left': str(left), 'right': str(right)}
    need('PRIMARY_BELOW_HARMONIC', m.H, p)
    need('PRIMARY_ABOVE_ARITHMETIC', p, m.V)
    need('SECONDARY_BELOW_INVERSE_ARITHMETIC', 1/m.V, s)
    need('SECONDARY_ABOVE_INVERSE_HARMONIC', s, 1/m.H)
    need('RECIPROCAL_PRODUCT', F(1), p*s)
    need('TRACE_BOUND', p + m.d*s, m.V+m.H)
    need('COUPLING_CAP', p*s*(1-m.cap*m.cap), F(1))
    return bad


def obstruction(m):
    if m.mode == 'pair':
        return pair_violations(m, m.primary, m.secondary)
    p, s = m.lower_pair
    # For thresholds only lower-bound violations that remain necessary for
    # every possible witness. Never require lower target product >= 1.
    bad = {}
    def need(code, left, right):
        if left > right:
            bad[code] = {'required': 'left <= right', 'left': str(left), 'right': str(right)}
    need('PRIMARY_ABOVE_ARITHMETIC', p, m.V)
    need('SECONDARY_ABOVE_INVERSE_HARMONIC', s, 1/m.H)
    if m.both_gradient:
        need('TRACE_BOUND', p+m.d*s, m.V+m.H)
        need('COUPLING_CAP', p*s*(1-m.cap*m.cap), F(1))
    else:
        need('BLOCKED_JOINT_PRODUCT', p*s, F(1))
    return bad


def bounds(m):
    return {'harmonic':str(m.H), 'arithmetic':str(m.V), 'product':str(m.d)}


def reject(m, bad):
    return {'status':'INFEASIBLE_TARGETS','bounds':bounds(m),'violations':bad,
            'scope':'RECIPROCAL_SCALAR_2D_IDEAL_HOMOGENIZATION'}


def minimum_coupling(m):
    if m.mode == 'pair':
        return 1-1/(m.primary*m.secondary)
    if not m.both_gradient:
        return F(0)
    p,s=m.lower_pair
    return max(F(0), 1-1/(p*s))


def witness(m, p, s):
    """Encode the exact algebraic construction, not a rounded orientation."""
    if pair_violations(m,p,s):
        raise ValueError('inadmissible gradient witness')
    d=m.d; y=d*s; cross=d*(p*s-1); tau=p+y; disc=tau*tau-4*d
    # det K=d, discriminant=(p-y)^2+4 cross, exact spectral bounds
    # follow from positive trace <= V+H and fixed determinant V H.
    if p*y-cross!=d or disc!=(p-y)**2+4*cross or disc<0:
        raise ArithmeticError('inconsistent spectral witness')
    eta=1-1/(p*s)
    if eta!=minimum_coupling(m):
        raise ValueError('witness does not attain minimum coupling')
    pb,sb=1/s,1/p
    responses=[p if m.primary_boundary=='gradient' else pb,
               s if m.secondary_boundary=='gradient' else sb]
    guaranteed=[responses[0],(1-m.error)*responses[1]]
    if m.mode=='pair' and (p,s)!=(m.primary,m.secondary):
        raise ValueError('incorrect exact pair')
    if m.mode=='thresholds' and (guaranteed[0]<m.primary or guaranteed[1]<m.secondary):
        raise ValueError('threshold witness insufficient')
    if m.V==m.H:
        design={'kind':'UNIFORM','eigenvalue_gap_squared':'0','trace':str(tau),
                'constant_coefficient':str(m.V)}
    else:
        # Normal = high eigenvector; t mixes diag(V,H) with diag(H,V).
        # lambda_-=(tau-sqrt(disc))/2; t=(V-lambda_-)/(V-H).
        design={'kind':'TWO_LEVEL_ORTHOGONAL_LAMINATE','trace':str(tau),
                'eigenvalue_gap_squared':str(disc),
                'axis':'HIGH_EIGENPROJECTOR' if disc else 'FIXED_X',
                'first_level_fraction':str(m.fraction),
                'phase_values':[str(v) for v in m.phases],
                'outer_fraction':{'constant':str((m.V-tau/2)/(m.V-m.H)),
                                  'sqrt_coefficient':str(1/(2*(m.V-m.H))),
                                  'radicand':str(disc)}}
    return {'status':'EXACT_HIERARCHY_WITNESS','bounds':bounds(m),
            'gradient_response':[str(p),str(s)],'blocked_response':[str(pb),str(sb)],
            'primary_tensor':{'diagonal':[str(p),str(y)],'offdiag_squared':str(cross),'offdiag_sign':'NONNEGATIVE'},
            'reciprocal_tensor':{'diagonal':[str(p/d),str(s)],'offdiag_squared':str(cross/(d*d)),'offdiag_sign':'NONNEGATIVE'},
            'coupling_squared':str(eta),'minimum_coupling_squared':str(minimum_coupling(m)),
            'hierarchy':design,'boundary_modes':[m.primary_boundary,m.secondary_boundary],
            'nominal_boundary_response':[str(v) for v in responses],
            'guaranteed_response':[str(v) for v in guaranteed],
            'reciprocal_error':str(m.error),
            'scope':'RECIPROCAL_SCALAR_2D_IDEAL_HOMOGENIZATION'}


_CERT_NUMBER=re.compile(r'(?:0|[1-9][0-9]{0,2047})(?:/[1-9][0-9]{0,2047})?\Z')


def certificate_positive(x):
    # Generated rational quantities may exceed the 100-digit INPUT bound.
    # Admit only bounded, canonical, positive integer/fraction strings.
    if type(x) is not str or not _CERT_NUMBER.fullmatch(x):
        raise ValueError('invalid certificate rational')
    a=F(x)
    if a<=0 or str(a)!=x:
        raise ValueError('noncanonical certificate rational')
    return a


def verify(request, certificate):
    """Verify an offered witness/obstruction directly, without calling solve."""
    m=model(request)
    if type(certificate) is not dict:
        return False
    bad=obstruction(m)
    if certificate.get('status')=='INFEASIBLE_TARGETS':
        return bool(bad) and certificate==reject(m,bad)
    if certificate.get('status')!='EXACT_HIERARCHY_WITNESS' or bad:
        return False
    try:
        p,s=(certificate_positive(v) for v in arr(certificate['gradient_response'],2))
        return certificate==witness(m,p,s)
    except (ValueError,KeyError,TypeError,ArithmeticError):
        return False


def solve(request):
    m=model(request)
    bad=obstruction(m)
    if bad:
        return reject(m,bad)
    if m.mode=='pair':
        p,s=m.primary,m.secondary
    else:
        p,s=m.lower_pair
        if not m.both_gradient or p*s<1:
            s=1/p
    return witness(m,p,s)


def run(d):
    obj(d)
    if d.get('mode')=='verify':
        keys(d,['mode','request','certificate'])
        return {'status':'VERIFIED_CERTIFICATE' if verify(d['request'],d['certificate']) else 'INVALID_CERTIFICATE'}
    return solve(d)


if __name__=='__main__': cli(run)
