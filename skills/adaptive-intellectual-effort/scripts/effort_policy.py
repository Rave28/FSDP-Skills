#!/usr/bin/env python3
"""Advisory exact finite policy for declared intellectual operations.

No tool execution, native model introspection, source validation or permissions.
A missing transition/terminal means unavailable IN THE MODEL, not in reality.
"""
import argparse
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import sys

MAX_BYTES = 1_048_576
MAX_STATES = 24
MAX_OPERATIONS = 12
MAX_TERMINALS = 16
MAX_BUDGET = 12
MAX_SUBPROBLEMS = 100_000
MAX_OUTPUT_NODES = 10_000
MAX_RANK = 100

class InvalidModel(ValueError):
    pass

class LimitExceeded(RuntimeError):
    pass

class OutsideModel(ValueError):
    pass


def reject_duplicates(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise InvalidModel(f"duplicate JSON key: {key!r}")
        result[key] = value
    return result


def load_json(path):
    with Path(path).open('rb') as f:
        data = f.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise InvalidModel('input exceeds byte limit')
    def bad_constant(value):
        raise InvalidModel(f'non-finite JSON constant: {value}')
    return json.loads(data.decode('utf-8'), object_pairs_hook=reject_duplicates,
                      parse_constant=bad_constant)


def mapping(value, label):
    if type(value) is not dict:
        raise InvalidModel(f'{label} must be an object')
    return value


def ident(value, label):
    if type(value) is not str or not value.strip() or len(value) > 128:
        raise InvalidModel(f'{label} must be nonblank text of at most 128 characters')
    return value


def integer(value, low, high, label):
    if type(value) is not int or not low <= value <= high:
        raise InvalidModel(f'{label} must be integer in [{low}, {high}]')
    return value


def exact_keys(value, expected, label):
    mapping(value, label)
    if set(value) != set(expected):
        raise InvalidModel(f'{label} fields must be exactly {sorted(expected)}')


def validate(model):
    exact_keys(model, ['schema_version', 'model_id', 'target', 'budget',
                       'initial', 'operations', 'states'], 'model')
    integer(model['schema_version'], 1, 1, 'schema_version')
    ident(model['model_id'], 'model_id')
    if type(model['target']) is not str or not model['target'].strip() or len(model['target']) > 4000:
        raise InvalidModel('target must be nonblank text up to 4000 characters')
    integer(model['budget'], 0, MAX_BUDGET, 'budget')
    states = mapping(model['states'], 'states')
    ops = mapping(model['operations'], 'operations')
    if not 1 <= len(states) <= MAX_STATES or len(ops) > MAX_OPERATIONS:
        raise InvalidModel('state or operation count outside supported bounds')
    for op, cost in ops.items():
        ident(op, 'operation ID')
        integer(cost, 1, MAX_BUDGET, 'operation effort')
    for state in states:
        ident(state, 'state ID')
    initial = model['initial']
    if type(initial) is not list or not initial:
        raise InvalidModel('initial must contain one or more compatible states')
    for s in initial:
        ident(s, 'initial state')
        if s not in states:
            raise InvalidModel('unknown initial state')
    if len(set(initial)) != len(initial):
        raise InvalidModel('duplicate initial state')
    terminal_names = set()
    for sid, state in states.items():
        exact_keys(state, ['transitions', 'terminals'], f'state {sid}')
        for op, edge in mapping(state['transitions'], 'transitions').items():
            if op not in ops:
                raise InvalidModel(f'unknown operation {op}')
            exact_keys(edge, ['next', 'observation'], 'transition')
            if ident(edge['next'], 'next state') not in states:
                raise InvalidModel('unknown next state')
            ident(edge['observation'], 'observation')
        for terminal, rank in mapping(state['terminals'], 'terminals').items():
            ident(terminal, 'terminal ID')
            if terminal in ops:
                raise InvalidModel('terminal and operation IDs must be disjoint')
            terminal_names.add(terminal)
            integer(rank, 0, MAX_RANK, 'terminal rank')
    if not terminal_names or len(terminal_names) > MAX_TERMINALS:
        raise InvalidModel('terminal ID count outside supported bounds')
    return model


def common_keys(model, belief, field):
    return set.intersection(*(set(model['states'][s][field]) for s in belief))


def branches(model, belief, op):
    groups = {}
    for s in belief:
        edge = model['states'][s]['transitions'][op]
        groups.setdefault(edge['observation'], set()).add(edge['next'])
    return {o: tuple(sorted(g)) for o, g in sorted(groups.items())}


def model_digest(model):
    """Identity of canonical model content, not authentication of its truth."""
    data = json.dumps(model, sort_keys=True, separators=(',', ':'), ensure_ascii=True,
                      allow_nan=False).encode('utf-8')
    return hashlib.sha256(data).hexdigest()


def trace_steps(model, trace):
    if trace is None:
        return []
    exact_keys(trace, ['schema_version', 'model_id', 'model_sha256', 'steps'], 'trace')
    integer(trace['schema_version'], 1, 1, 'trace schema_version')
    if trace['model_id'] != model['model_id'] or trace['model_sha256'] != model_digest(model):
        raise OutsideModel('trace is not bound to this exact declared model revision')
    return trace['steps']


def replay(model, trace):
    trace = trace_steps(model, trace)
    if type(trace) is not list or len(trace) > MAX_BUDGET:
        raise InvalidModel('trace must be a list of bounded length')
    belief = tuple(sorted(model['initial']))
    remaining = model['budget']
    for step in trace:
        exact_keys(step, ['operation', 'observation'], 'trace step')
        op = ident(step['operation'], 'trace operation')
        obs = ident(step['observation'], 'trace observation')
        if op not in model['operations']:
            raise OutsideModel(f'undeclared operation {op!r}')
        cost = model['operations'][op]
        if cost > remaining or op not in common_keys(model, belief, 'transitions'):
            raise OutsideModel(f'operation {op!r} not jointly admitted within remaining model effort')
        groups = branches(model, belief, op)
        if obs not in groups:
            raise OutsideModel(f'observation {obs!r} absent from declared compatible successors')
        belief = groups[obs]
        remaining -= cost
    return belief, remaining


def solve(model, trace=None):
    validate(model)
    belief, remaining = replay(model, trace)
    ranks = sorted({r for s in model['states'].values() for r in s['terminals'].values()}, reverse=True)
    ops = model['operations']
    subproblems = 0
    # For each fixed threshold, find minimum WORST effort. Optimizing each child
    # lexicographically by its own best rank could waste resources above the
    # bottleneck child's achievable rank. The threshold is common to all.
    @lru_cache(maxsize=None)
    def need(b, budget, threshold):
        nonlocal subproblems
        subproblems += 1
        if subproblems > MAX_SUBPROBLEMS:
            raise LimitExceeded('subproblem cap reached; exact comparison incomplete')
        terminals = sorted(t for t in common_keys(model, b, 'terminals')
                           if all(model['states'][s]['terminals'][t] >= threshold for s in b))
        if terminals:
            return (0, tuple(('terminal', t) for t in terminals))
        best = None
        choices = []
        for op in sorted(common_keys(model, b, 'transitions')):
            c = ops[op]
            if c > budget:
                continue
            values = []
            for child in branches(model, b, op).values():
                result = need(child, budget - c, threshold)
                if result is None:
                    break
                values.append(result[0])
            else:
                value = c + max(values)
                if best is None or value < best:
                    best, choices = value, [('operation', op)]
                elif value == best:
                    choices.append(('operation', op))
        return None if best is None else (best, tuple(choices))

    output = {'model_id': model['model_id'], 'scope': 'DECLARED_FINITE_MODEL_ONLY',
              'target': model['target'], 'remaining_effort': remaining,
              'model_sha256': model_digest(model), 'compatible_states': list(belief), 'trace_steps': len(trace_steps(model, trace))}
    for rank in ranks:
        optimum = need(belief, remaining, rank)
        if optimum is not None:
            nodes = 0
            def witness(b, budget):
                nonlocal nodes
                nodes += 1
                if nodes > MAX_OUTPUT_NODES:
                    raise LimitExceeded('witness cap reached; full policy not emitted')
                effort, choices = need(b, budget, rank)
                kind, action = choices[0]
                node = {'kind': kind, 'action': action, 'compatible_states': list(b),
                        'worst_effort': effort, 'optimal_first_choices': [dict(kind=k, action=a) for k,a in choices]}
                if kind == 'terminal':
                    node['worst_terminal_rank'] = min(model['states'][s]['terminals'][action] for s in b)
                else:
                    node['on_observation'] = {obs: witness(child, budget - ops[action])
                                              for obs, child in branches(model,b,action).items()}
                return node
            output.update(status='POLICY_FOUND_IN_MODEL', guaranteed_rank=rank,
                          worst_additional_effort=optimum[0], policy=witness(belief, remaining),
                          subproblems=subproblems)
            return output
    output.update(status='NO_COMMON_TERMINAL_POLICY_IN_DECLARED_BOUND', subproblems=subproblems)
    return output


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('model')
    parser.add_argument('--trace', help='revision-bound JSON trace with observed operation/observation pairs')
    args = parser.parse_args(argv)
    try:
        model = load_json(args.model)
        trace = load_json(args.trace) if args.trace else None
        if args.trace and trace is None:
            raise InvalidModel('explicit trace cannot be null')
        result = solve(model, trace)
    except OutsideModel as exc:
        result = {'status': 'OUTSIDE_DECLARED_MODEL', 'detail': str(exc)}
        code = 1
    except LimitExceeded as exc:
        result = {'status': 'INCOMPLETE_LIMIT', 'detail': str(exc)}
        code = 1
    except (OSError, UnicodeError, ValueError, RecursionError) as exc:
        result = {'status': 'INVALID_INPUT', 'detail': str(exc)}
        code = 2
    else:
        code = 0 if result['status'] == 'POLICY_FOUND_IN_MODEL' else 1
    print(json.dumps(result, indent=2, ensure_ascii=True, allow_nan=False))
    return code

if __name__ == '__main__':
    sys.exit(main())
