"""Two symmetric three-state CTMC stages, common uniform equilibrium.
Analytic sharp bound + numerical witness; exact rational support control.
See references/protocol-reversal-spectrum.md for assumptions and CLI contract.
"""
import json
import math
import sys
from fractions import Fraction
from pathlib import Path

import numpy as np
from scipy.linalg import expm
from scipy.optimize import brentq

PI = math.pi
TOL = 2e-10
MAX_DIMENSIONLESS = 1e4  # explicit ordinary numerical implementation envelope
E = np.array([1., -1., 0.]) / math.sqrt(2)
W = np.array([1., 1., -2.]) / math.sqrt(6)
J = np.ones((3, 3)) / 3
EDGES = [(0, 1), (0, 2), (1, 2)]


def require(obj, keys):
    if not isinstance(obj, dict) or set(obj) != set(keys):
        raise ValueError(f'expected exactly fields {sorted(keys)}')


def rational(x):
    if isinstance(x, bool) or not isinstance(x, (int, float, str)):
        raise ValueError('expected a finite number or rational string')
    try:
        return Fraction(str(x))
    except (ValueError, ZeroDivisionError, OverflowError) as exc:
        raise ValueError('invalid finite rational') from exc


def real(q):
    v = float(q)
    if not math.isfinite(v) or (q != 0 and v == 0):
        raise ValueError('number outside numerical representation')
    return v


def spectrum(raw):
    if not isinstance(raw, list) or len(raw) != 2:
        raise ValueError('spectrum must contain [a,b]')
    a, b = map(rational, raw)
    if not 0 <= a <= b:
        raise ValueError('require 0 <= a <= b')
    af, bf = real(a), real(b)
    if a != b and af == bf:
        raise ValueError('distinct eigenvalues collapse in floating point')
    if b and a and af / bf < 1e-12:
        raise ValueError('positive spectral ratio outside numerical witness envelope')
    return af, bf


def positive(raw):
    q = rational(raw)
    if q <= 0:
        raise ValueError('duration must be strictly positive')
    return real(q)


def delta(a, b):
    if b == 0 or a / b >= 1/3:
        return PI / 6
    if a == 0:
        return 0.
    r = a / b
    return max(0., (PI/3 - math.acos((1+r)/(2*(1-r))))/2)


def angles(s1, s2):
    d1, d2 = delta(*s1), delta(*s2)
    D = d1 + d2
    x = min(d1, PI/12)
    if D >= PI/12:
        y = PI/12 - x
        return (x, PI/3-y), (d1, d2), 1.
    return (d1, PI/3-d2), (d1,d2), math.sin(2*(PI/3-D))


def laplacian(rates):
    L = np.zeros((3, 3))
    for (i,j), r in zip(EDGES, rates):
        L[i,j] = L[j,i] = -r
        L[i,i] += r
        L[j,j] += r
    return L


def design_rates(a, b, theta):
    if b == 0:
        return [0.,0.,0.], 0., 0.
    r = a/b
    v = math.cos(theta)*E + math.sin(theta)*W
    normalized = [r/3-(1-r)*v[i]*v[j] for i,j in EDGES]
    if min(normalized) < -32*np.finfo(float).eps:
        raise ArithmeticError('constructed axis fails rate-sign condition')
    # Snap only boundary roundoff in normalized units; verify actual spectrum.
    clipped = max(0., -min(normalized))
    normalized = [max(0., w) for w in normalized]
    # Disconnected a=0 has exact one-edge support, not spurious tiny positive edges.
    if a == 0:
        normalized = [0.5 if k == int(np.argmax(normalized)) else 0. for k in range(3)]
    rates = [b*w for w in normalized]
    if any(not math.isfinite(w) or (n>0 and w==0) for n,w in zip(normalized,rates)):
        raise ArithmeticError('witness edge rates not representable')
    eig = np.linalg.eigvalsh(laplacian([w/b for w in rates]))
    residual = float(np.max(np.abs(eig - np.array([0.,r,1.]))))
    if residual > TOL:
        raise ArithmeticError('realized spectrum does not match target numerically')
    return rates, residual, clipped


def graph_support(rates):
    # Exact zeros of rates, not a threshold on computed transition entries.
    S = np.eye(3, dtype=bool)
    for (i,j), w in zip(EDGES, rates):
        if w > 0:
            S[i,j] = S[j,i] = True
    for k in range(3):
        S |= S[:,k,None] & S[k,None,:]
    return S


def transition(rates, t):
    scaled = [w*t for w in rates]
    if any(not math.isfinite(w) or w > MAX_DIMENSIONLESS or (r>0 and w==0) for r,w in zip(rates,scaled)):
        raise ValueError('rate-duration product outside numerical expm envelope')
    S = graph_support(rates)
    P = expm(-laplacian(scaled))
    if not np.all(np.isfinite(P)) or np.min(P) < -TOL:
        raise ArithmeticError('invalid computed transition')
    if np.max(np.abs(P[~S]), initial=0.) > TOL:
        raise ArithmeticError('transition violates exact graph support')
    P[~S] = 0.
    if (np.max(np.abs(P.sum(axis=1)-1)) > TOL or
            np.max(np.abs(P.sum(axis=0)-1)) > TOL or
            np.max(np.abs(P-P.T)) > TOL):
        raise ArithmeticError('computed transition violates stochasticity or symmetry')
    return P, S


def gap(a,b,t):
    x,y=a*t,(b-a)*t
    if not math.isfinite(x) or not math.isfinite(y) or max(x,y)>MAX_DIMENSIONLESS:
        raise ValueError('spectral rate-duration outside numerical envelope')
    return math.exp(-x)*(-math.expm1(-y))


def witness_info(rates):
    L = laplacian(rates)
    if not np.all(np.isfinite(L)):
        raise ArithmeticError('generator matrix outside numerical representation')
    return {'edge_order':['12','13','23'], 'edge_rates':rates, 'laplacian':L.tolist(),
            'nonnegative_rates':True, 'connected':bool(graph_support(rates).all())}


def protocol(r1,t1,r2,t2):
    P,S = transition(r1,t1); Q,U = transition(r2,t2)
    M,R = P@Q,Q@P
    support = (S.astype(int)@U.astype(int))>0
    reverse_support = (U.astype(int)@S.astype(int))>0
    if not np.array_equal(reverse_support,support.T):
        raise ArithmeticError('protocol support reversal failed')
    rev_err = float(np.max(np.abs(R-M.T)))
    if rev_err>TOL:
        raise ArithmeticError('numerical protocol reversal mismatch')
    C = (M-M.T)/3
    if np.max(np.abs(C.sum(axis=1)))>TOL:
        raise ArithmeticError('current balance failed')
    mismatch = np.argwhere(support & ~support.T)
    if len(mismatch):
        kl = {'status':'INFINITE_EXACT_SUPPORT','value':None,
              'witness_pairs_1_based':(mismatch+1).tolist()}
    elif np.any(M[support]<=0):
        kl = {'status':'NUMERICAL_UNRESOLVED_POSITIVE_SUPPORT','value':None}
    else:
        # Symmetric support: pair expression avoids subtracting large KL terms.
        k = sum(float((M[i,j]-M[j,i])*(math.log(M[i,j])-math.log(M[j,i]))/3)
                for i,j in EDGES if support[i,j])
        kl = {'status':'FINITE_NUMERICAL','value':k}
    return {'stage_transitions':[P.tolist(),Q.tolist()], 'forward':M.tolist(),
            'reversed_protocol':R.tolist(), 'endpoint_current':C.tolist(),
            'support':support.tolist(), 'same_protocol_endpoint_kl':kl,
            'reversed_protocol_endpoint_kl':{'status':'ZERO_BY_MODEL_IDENTITY','value':0},
            'reversal_transpose_max_residual':rev_err,
            'model_microscopic_jump_entropy_production':0,
            'apparatus_work_or_dissipation':'NOT_INFERRED'}


def fixed(s1,s2,t1,t2):
    th,ds,m = angles(s1,s2)
    g1,g2=gap(*s1,t1),gap(*s2,t2)
    bound=g1*g2*m/(6*math.sqrt(3))
    built=[design_rates(*s,angle) for s,angle in zip((s1,s2),th)]
    r1,r2=[v[0] for v in built]
    p=protocol(r1,t1,r2,t2)
    observed=abs(p['endpoint_current'][0][1])
    err=abs(observed-bound)
    if err>TOL:
        raise ArithmeticError('attaining witness fails current check')
    total=t1+t2
    per_time=bound/total if math.isfinite(total) else None
    if per_time is not None and not math.isfinite(per_time):
        per_time=None
    return {'target':'MAX_ABS_ENDPOINT_CURRENT_PER_CYCLE_FIXED_DURATIONS',
            'theorem':'SHARP_ANALYTICAL_UNDER_DECLARED_MODEL',
            'spectra':[list(s1),list(s2)],'durations':[t1,t2],
            'angular_half_widths_radians':list(ds),'attaining_axes_radians':list(th),
            'angular_factor':m,'ideal_angle_attainable':sum(ds)>=PI/12,
            'unrestricted_rotation_bound':g1*g2/(6*math.sqrt(3)),
            'sharp_bound_numerical':bound,'observed_abs_C12':observed,
            'witnesses':[witness_info(r1),witness_info(r2)],
            'numerical_checks':{'normalized_spectrum_residuals':[v[1] for v in built],
                'normalized_negative_rate_roundoff_clipped':[v[2] for v in built],
                'bound_witness_absolute_residual':err,'absolute_tolerance':TOL,
                'resolution':'BELOW_ABSOLUTE_CHECK_TOLERANCE' if bound<=TOL else 'NUMERICALLY_CHECKED'},
            'per_time_at_this_witness':per_time,'per_time_optimality':'NOT_CLAIMED',**p}


def free_time(s):
    a,b=s
    if a==b: return 1.,0.
    if a==0: return None,1.
    t=math.log1p((b-a)/a)/(b-a)
    if not math.isfinite(t) or t<=0:
        raise ValueError('free-cycle maximizing duration not representable')
    return t,gap(a,b,t)


def free_cycle(s1,s2):
    th,ds,m=angles(s1,s2)
    if s1[0]==s1[1] or s2[0]==s2[1]:
        return {'target':'FREE_DURATION_PER_CYCLE','sharp_supremum':0.,
                'finite_attainment':True,'reason':'ISOTROPIC_ZERO_ALL_DURATIONS',
                'per_time_optimality':'NOT_CLAIMED'}
    t,g=free_time(s1); u,h=free_time(s2)
    if t is not None and u is not None:
        result=fixed(s1,s2,t,u)
        result.update(target='FREE_DURATION_PER_CYCLE',finite_attainment=True,
                      sharp_supremum=result['sharp_bound_numerical'])
        return result
    return {'target':'FREE_DURATION_PER_CYCLE','sharp_supremum':g*h*m/(6*math.sqrt(3)),
            'finite_attainment':False,'duration_limits':[t,u],
            'null_duration_means':'INFINITE_TIME_LIMIT','angular_factor':m,
            'limiting_orientation_witnesses':[witness_info(design_rates(*s,k)[0])
                                              for s,k in zip((s1,s2),th)],
            'per_time_optimality':'NOT_CLAIMED'}


def total_time(s1,s2,T):
    if any(a==b for a,b in (s1,s2)) or s1==s2:
        x=.5
    else:
        A,B=s1[0]*T,(s1[1]-s1[0])*T
        C,D=s2[0]*T,(s2[1]-s2[0])*T
        if not all(math.isfinite(k) and k<=MAX_DIMENSIONLESS for k in (A,B,C,D)) or min(B,D)<=0:
            raise ValueError('total-time spectrum outside numerical envelope')
        def deriv(a,b,z):
            w=b*z
            if w>700: return -a
            if w==0: return 1/z-a
            return -a+b/math.expm1(w)
        def f(z): return deriv(A,B,z)-deriv(C,D,1-z)
        lo,hi=1e-14,1-1e-14
        if f(lo)<=0 or f(hi)>=0:
            raise ValueError('optimal split outside numerical root bracket')
        x=brentq(f,lo,hi,xtol=1e-14)
    t=T*x; u=T-t
    if min(t,u)<=0: raise ValueError('split not representable')
    result=fixed(s1,s2,t,u)
    result.update(target='FIXED_TOTAL_DURATION_PER_CYCLE',total_duration=T,
                  split_rule='ANY_POSITIVE_SPLIT_ZERO' if any(a==b for a,b in (s1,s2)) else 'LOG_GAP_CONCAVITY')
    return result


def parse_laplacian(raw):
    if not isinstance(raw,list) or len(raw)!=3 or any(not isinstance(row,list) or len(row)!=3 for row in raw):
        raise ValueError('Laplacian must be exactly 3 by 3')
    L=[[rational(x) for x in row] for row in raw]
    for i in range(3):
        if sum(L[i])!=0 or L[i][i]<0:
            raise ValueError('Laplacian requires exact zero row sums and nonnegative diagonal')
        for j in range(3):
            if L[i][j]!=L[j][i] or (i!=j and L[i][j]>0):
                raise ValueError('Laplacian requires symmetry and nonpositive off-diagonals')
    return [real(-L[i][j]) for i,j in EDGES]


def exact_one_edge(h,k):
    h,k=map(rational,(h,k))
    if not (0<h<Fraction(1,2) and 0<k<Fraction(1,2)):
        raise ValueError('exchange probabilities must be strictly between 0 and 1/2')
    P=[[1-h,h,0],[h,1-h,0],[0,0,1]]
    Q=[[1,0,0],[0,1-k,k],[0,k,1-k]]
    def product(A,B): return [[sum(A[i][l]*B[l][j] for l in range(3)) for j in range(3)] for i in range(3)]
    def encode(A): return [[str(x) for x in row] for row in A]
    M,R=product(P,Q),product(Q,P)
    C=[[Fraction(M[i][j]-M[j][i],3) for j in range(3)] for i in range(3)]
    assert R==[list(row) for row in zip(*M)] and C[0][2]==h*k/3
    return {'target':'EXACT_ONE_EDGE_COUNTEREXAMPLE',
            'rate_duration_realization':['b1*t1=-log('+str(1-2*h)+')','b2*t2=-log('+str(1-2*k)+')'],
            'forward_exact':encode(M),'reversed_protocol_exact':encode(R),
            'endpoint_current_exact':encode(C),'C13_exact':str(h*k/3),
            'same_protocol_endpoint_kl':{'status':'INFINITE_EXACT_SUPPORT','value':None,'witness_pairs_1_based':[[1,3]]},
            'reversed_protocol_endpoint_kl':{'status':'ZERO_BY_MODEL_IDENTITY','value':0},
            'model_microscopic_jump_entropy_production':0,'apparatus_work_or_dissipation':'NOT_INFERRED'}


def solve(data):
    if not isinstance(data,dict): raise ValueError('object required')
    mode=data.get('mode')
    if mode=='one_edge':
        require(data,['mode','exchange_probabilities'])
        h=data['exchange_probabilities']
        if not isinstance(h,list) or len(h)!=2: raise ValueError('need two exchange probabilities')
        out=exact_one_edge(*h)
    elif mode in ('fixed','free_cycle','fixed_total'):
        keys=['mode','spectra']+({'fixed':['durations'],'fixed_total':['total_duration'],'free_cycle':[]}[mode])
        require(data,keys)
        s=data['spectra']
        if not isinstance(s,list) or len(s)!=2: raise ValueError('need two spectra')
        s1,s2=map(spectrum,s)
        if mode=='fixed':
            t=data['durations']
            if not isinstance(t,list) or len(t)!=2: raise ValueError('need two durations')
            out=fixed(s1,s2,*map(positive,t))
        elif mode=='free_cycle': out=free_cycle(s1,s2)
        else: out=total_time(s1,s2,positive(data['total_duration']))
    elif mode=='evaluate':
        require(data,['mode','laplacians','durations'])
        L,t=data['laplacians'],data['durations']
        if not isinstance(L,list) or len(L)!=2 or not isinstance(t,list) or len(t)!=2:
            raise ValueError('need exactly two Laplacians and durations')
        r1,r2=map(parse_laplacian,L); t1,t2=map(positive,t)
        out={'target':'EVALUATE_SPECIFIED_PROTOCOL_NO_OPTIMUM','durations':[t1,t2],
             'witnesses':[witness_info(r1),witness_info(r2)],**protocol(r1,t1,r2,t2)}
    else:
        raise ValueError('unsupported mode; per-time optimization and changed model not implemented')
    out.update(model='TWO_3_STATE_SYMMETRIC_CTMC_STAGES_COMMON_UNIFORM_INITIAL_EQUILIBRIUM',
               evidence='EXACT_RATIONAL' if mode=='one_edge' else 'ANALYTICAL_MODEL_RELATIONS_ORDINARY_NUMERICS',
               scope_limit='No hidden work, nonuniform law, extra states/stages, or field certification.')
    return out


if __name__=='__main__':
    try:
        data=json.loads(Path(sys.argv[1]).read_text() if len(sys.argv)>1 else sys.stdin.read())
        print(json.dumps(solve(data),indent=2,allow_nan=False))
    except (ValueError,ArithmeticError,OverflowError,TypeError,OSError) as exc:
        print(json.dumps({'status':'INPUT_OR_NUMERICAL_SCOPE_REJECTED','reason':str(exc)}),file=sys.stderr)
        sys.exit(2)
