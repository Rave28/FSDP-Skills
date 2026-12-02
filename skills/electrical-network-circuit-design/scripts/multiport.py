"""Exact coupled passive RLC port loading and attainable-power certificates."""
import copy
import json
import sys
import sympy as s
from circuits import run as nodal, q, z, pair, exact


def vec(v):
    return [pair(x) for x in v]


def mat(A):
    return [vec(A.row(i)) for i in range(A.rows)]


def clean(A):
    return A.applyfunc(exact)


def zero(A):
    return all(x == 0 for x in clean(A))


def run(d):
    if 'port' in d or 'load' in d:
        raise ValueError('use ports and loads, not mixed one-port schema')
    ports, loads = d['ports'], d['loads']
    if (not isinstance(ports, list) or not 1 <= len(ports) <= 4
            or not isinstance(loads, list) or len(loads) != len(ports)):
        raise ValueError('1..4 ordered ports with one load entry per port')
    nodes = d['nodes']
    for p in ports:
        if (not isinstance(p, list) or len(p) != 2 or p[0] == p[1]
                or any(type(k) is not str or k not in nodes for k in p)):
            raise ValueError('ports require distinct admitted node endpoints')
    omega = q(d.get('omega', 0))
    L = [None if x is None else z(x) for x in loads]
    if any(x is not None and (x == 0 or s.re(x) < 0 or
                              (omega == 0 and s.im(x) != 0)) for x in L):
        raise ValueError('finite nonzero passive load; DC load real; null means open')
    base = copy.deepcopy(d)
    del base['ports'], base['loads']
    # The incumbent nodal solver validates the original circuit and solves all
    # unit-test excitations with its established source-reaction convention.
    opened = nodal(base)
    idx = {k: i for i, k in enumerate(nodes)}
    m = len(ports)
    B = s.zeros(len(nodes), m)
    for j, (a, b) in enumerate(ports):
        B[idx[a], j], B[idx[b], j] = 1, -1
    v0 = s.Matrix([z(opened['voltage'][k]) for k in nodes])
    u = clean(B.T*v0)
    test = copy.deepcopy(base)
    test['fixed'] = {k: 0 for k in base['fixed']}
    columns = []
    for j in range(m):
        test['injections'] = {k: pair(B[i,j]) for i,k in enumerate(nodes) if B[i,j] != 0}
        o = nodal(test)
        columns.append(s.Matrix([z(o['voltage'][k]) for k in nodes]))
    U = s.Matrix.hstack(*columns)
    Z = clean(B.T*U)
    if not zero(Z-Z.T):
        raise ArithmeticError('reciprocity certificate failed')
    H = clean((Z+Z.conjugate().T)/2)
    # Re(Z) is a Gram matrix over resistor voltage drops. No numerical
    # eigenvalue test is used; capacitors and inductors dissipate no real power.
    gram = s.zeros(m)
    for e in base['branches']:
        if e['type'] == 'R':
            D = U.row(idx[e['a']])-U.row(idx[e['b']])
            gram += D.conjugate().T*D/q(e['value'])
    if not zero(H-gram):
        raise ArithmeticError('passivity Gram certificate failed')
    active = [j for j,x in enumerate(L) if x is not None]
    i = s.zeros(m,1)
    if active:
        A = Z.extract(active,active)+s.diag(*(L[j] for j in active))
        if exact(A.det()) == 0:
            raise ValueError('singular loaded port system; no arbitrary regularization')
        ia = clean(A.inv()*u.extract(active,[0]))
        for j,x in zip(active,ia): i[j] = x
    v = clean(u-Z*i)
    if any(exact(v[j]-L[j]*i[j]) != 0 for j in active):
        raise ArithmeticError('load equation certificate failed')
    # Lift the solution to all original node voltages and recheck with KCL.
    lifted = clean(v0-U*i)
    e = copy.deepcopy(base)
    original = e.get('injections', {})
    net = clean(s.Matrix([z(original.get(k,0)) for k in nodes])-B*i)
    e['injections'] = {k:pair(net[j]) for j,k in enumerate(nodes)}
    check = nodal(e)
    if not zero(lifted-s.Matrix([z(check['voltage'][k]) for k in nodes])):
        raise ArithmeticError('nodal lift certificate failed')
    p = [exact(s.re(v[j]*s.conjugate(i[j]))) for j in range(m)]
    total = exact(sum(p))
    if any(x < 0 for x in p) or exact(total-(s.re((i.conjugate().T*u)[0])-(i.conjugate().T*H*i)[0])) != 0:
        raise ArithmeticError('real load power certificate failed')
    diagonal = []
    for j in range(m):
        if L[j] is None: diagonal.append(pair(u[j]))
        elif exact(Z[j,j]+L[j]) == 0: diagonal.append(None)
        else: diagonal.append(pair(exact(L[j]*u[j]/(Z[j,j]+L[j]))))
    # Completing the square over all complex current vectors yields an upper
    # bound. Claim attainment only for an explicitly feasible load witness.
    bound = {'status':'NO_POSITIVE_DEFINITE_BOUND_CERTIFICATE'}
    if all(exact(H[:k,:k].det()) > 0 for k in range(1,m+1)):
        star = clean(H.inv()*u/2)
        vs = clean(u-Z*star)
        maximum = exact((u.conjugate().T*H.inv()*u)[0]/4)
        gap = exact(((i-star).conjugate().T*H*(i-star))[0])
        if maximum-total != gap and exact(maximum-total-gap) != 0:
            raise ArithmeticError('power upper bound certificate failed')
        witness, outside = [], []
        for j in range(m):
            if star[j] == 0:
                witness.append(None)
            else:
                x = exact(vs[j]/star[j]);witness.append(pair(x))
                if x == 0 or s.re(x) < 0 or (omega == 0 and s.im(x) != 0):
                    outside.append(j)
        bound = {'status':'BOUND_ONLY_OUTSIDE_ADMITTED_LOADS' if outside else 'ATTAINED_BY_ADMITTED_LOADS',
                 'upper_bound':str(maximum),'gap_at_supplied_loads':str(gap),
                 'relaxed_optimal_current':vec(star),'relaxed_optimal_voltage':vec(vs),
                 'loads':witness,'outside_ports':outside}
    return {'open_voltage':vec(u),'impedance':mat(Z),'loaded_voltage':vec(v),
            'load_current':vec(i),'average_load_power':[str(x) for x in p],
            'total_average_load_power':str(total),'diagonal_only_voltage':diagonal,
            'loaded_node_voltage':{k:pair(lifted[j]) for j,k in enumerate(nodes)},
            'reciprocity_verified':True,'passivity_gram_verified':True,'lift_verified':True,
            'power_bound':bound}


def main():
    try:
        with open(sys.argv[1], encoding='utf-8') as f:
            print(json.dumps(run(json.load(f)),indent=2))
    except (ValueError,TypeError,KeyError,IndexError,ZeroDivisionError,ArithmeticError) as e:
        print(json.dumps({'error':str(e)}));sys.exit(2)

if __name__ == '__main__': main()
