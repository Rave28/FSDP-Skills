"""Exact history-conditioned inverse of parallel scalar EPP response.

A stress endpoint represents a monotone segment, not a dynamic load law.
The inverse can be unique, a saturation ray, or empty. Never select a
state on a ray implicitly. Reuse the direct strain-history ledger.
"""
import json
from exact import q, need, arr, obj, encode, main
from hysteresis import solve as direct


def parse(d):
    need(set(obj(d)) == {'elastic_k', 'strain0', 'elements', 'steps'},
         'required fields: elastic_k,strain0,elements,steps')
    k0, e = q(d['elastic_k']), q(d['strain0'])
    need(k0 >= 0, 'nonnegative elastic stiffness')
    elements = []
    plastic = []
    for el in arr(d['elements'], 1, 32, 'elements'):
        need(set(obj(el)) == {'k', 'yield', 'plastic0'}, 'invalid element fields')
        k, y, p = map(q, (el['k'], el['yield'], el['plastic0']))
        need(k > 0 and y > 0 and abs(k*(e-p)) <= y, 'inadmissible element or initial state')
        elements.append((k, y)); plastic.append(p)
    steps = []
    for s in arr(d['steps'], 0, 200, 'steps'):
        need(set(obj(s)) == {'control', 'target'}, 'invalid step fields')
        need(s['control'] in ('strain', 'stress'), 'control must be strain or stress')
        steps.append((s['control'], q(s['target'])))
    return k0, e, elements, plastic, steps


def stress(k0, elements, plastic, strain):
    return k0*strain + sum(max(-y, min(y, k*(strain-p)))
                           for (k, y), p in zip(elements, plastic))


def return_state(elements, plastic, strain):
    return [max(strain-y/k, min(strain+y/k, p))
            for (k, y), p in zip(elements, plastic)]


def terminal_certificate(k0, elements, plastic, target, index):
    """Exact obstruction/ray theorem, without performing the inverse."""
    if k0 > 0:
        return None
    capacity = sum(y for k, y in elements)
    if abs(target) < capacity:
        return None
    common = {'step_index': index, 'target_stress': target,
              'stress_domain': [-capacity, capacity]}
    if abs(target) > capacity:
        return dict(common, status='INFEASIBLE_STRESS_ENDPOINT')
    radius = min(y/k for k, y in elements)
    if target > 0:
        bound = max(p+y/k for (k, y), p in zip(elements, plastic))
        interval = [bound, None]; second = bound+radius
    else:
        bound = min(p-y/k for (k, y), p in zip(elements, plastic))
        interval = [None, bound]; second = bound-radius
    witnesses = [{'strain': t, 'plastic': return_state(elements, plastic, t),
                  'stress': stress(k0, elements, plastic, t)} for t in (bound, second)]
    return dict(common, status='AMBIGUOUS_STRESS_ENDPOINT',
                strain_interval=interval, witnesses=witnesses)


def inverse(k0, elements, plastic, target):
    """Unique admitted endpoint. Caller excludes the saturation cases."""
    knots = sorted({p+d*y/k for (k, y), p in zip(elements, plastic) for d in (-1, 1)})
    values = [stress(k0, elements, plastic, x) for x in knots]
    if target < values[0]:
        need(k0 > 0, 'outside unique inverse domain')
        return knots[0]+(target-values[0])/k0
    if target > values[-1]:
        need(k0 > 0, 'outside unique inverse domain')
        return knots[-1]+(target-values[-1])/k0
    for x, v in zip(knots, values):
        if v == target:
            return x
    for a, b, u, v in zip(knots, knots[1:], values, values[1:]):
        if u < target < v:
            return a+(b-a)*(target-u)/(v-u)
    raise ValueError('unique inverse not found')


def ledger(d, path, terminal):
    need(all(len(str(e)) <= 256 for e in path),
         'derived strain exceeds inherited exact-ledger representation bound')
    old = direct({'elastic_k': d['elastic_k'], 'elements': d['elements'],
                  'strain_path': [str(e) for e in path]})
    # The old fixed-cycle theorem is about a prescribed strain history,
    # not an arbitrary repeated stress or mixed-control protocol.
    return {'status': terminal['status'] if terminal else 'EXACT_MIXED_HISTORY',
            'completed_steps': len(path)-1, 'terminal': terminal,
            **{k: old[k] for k in ('records', 'total_work', 'total_dissipation', 'stored_energy_change')}}


def solve(d):
    k0, e, elements, plastic, steps = parse(d)
    path = [e]; terminal = None
    for i, (kind, target) in enumerate(steps):
        if kind == 'stress':
            terminal = terminal_certificate(k0, elements, plastic, target, i)
            if terminal is not None:
                break
            f = inverse(k0, elements, plastic, target)
            need(stress(k0, elements, plastic, f) == target, 'inverse witness failure')
        else:
            f = target
        plastic = return_state(elements, plastic, f)
        path.append(f)
    return ledger(d, path, terminal)


def verify(d, certificate):
    """Replay claimed strains, verify all controls and the first terminal gate.

    Does not call the inverse or solve. Uses the direct constitutive ledger
    and the analytic saturation theorem. Accepts the canonical JSON form.
    """
    k0, e, elements, plastic, steps = parse(d)
    try:
        c = obj(certificate)
        n = c['completed_steps']
        need(type(n) is int and 0 <= n <= len(steps), 'invalid completed steps')
        records = arr(c['records'], n+1, n+1, 'records')
        path = [q(obj(r)['strain']) for r in records]
        need(path[0] == e, 'initial strain mismatch')
        for i, (kind, target) in enumerate(steps[:n]):
            f = path[i+1]
            if kind == 'strain':
                need(f == target, 'strain target mismatch')
            else:
                need(terminal_certificate(k0, elements, plastic, target, i) is None,
                     'resolved an ambiguous or infeasible step')
                need(stress(k0, elements, plastic, f) == target, 'stress target mismatch')
            plastic = return_state(elements, plastic, f)
        terminal = None
        if n < len(steps):
            kind, target = steps[n]
            need(kind == 'stress', 'unjustified early stop')
            terminal = terminal_certificate(k0, elements, plastic, target, n)
            need(terminal is not None, 'unjustified terminal')
        return json.dumps(encode(ledger(d, path, terminal)), sort_keys=True) == json.dumps(c, sort_keys=True)
    except (ValueError, KeyError, TypeError, IndexError, ArithmeticError):
        return False


def dispatch(d):
    if d.get('mode') == 'verify':
        need(set(d) == {'mode', 'model', 'certificate'}, 'invalid verify request')
        return {'status': 'CERTIFICATE_VALID' if verify(d['model'], d['certificate']) else 'CERTIFICATE_INVALID'}
    return solve(d)


if __name__ == '__main__':
    main(dispatch)
