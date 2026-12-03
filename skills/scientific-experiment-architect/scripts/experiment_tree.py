#!/usr/bin/env python3
"""Exact bounded synthesis of finite, state-changing experiments.

Pure local Python, no dependencies beyond the standard library. See
references/finite-experiment-planner.md for the model and limitations.
"""
import argparse
import json
import sys
from functools import lru_cache
from pathlib import Path


class InvalidModel(ValueError):
    pass


class SearchLimit(Exception):
    pass


def require(ok, msg):
    if not ok:
        raise InvalidModel(msg)


def object_keys(obj, keys, where):
    require(type(obj) is dict and set(obj) == set(keys), f'{where}: expected exactly {sorted(keys)}')


def token(x):
    return type(x) is str and 0 < len(x) <= 120 and x == x.strip()


def integer(x, lo, hi):
    return type(x) is int and lo <= x <= hi


def load_json(path):
    def pairs(items):
        out = {}
        for k, v in items:
            require(k not in out, f'duplicate JSON key: {k}')
            out[k] = v
        return out
    def bad_constant(value):
        raise InvalidModel(f'invalid JSON constant: {value}')
    p = Path(path)
    require(p.stat().st_size <= 2_000_000, 'input exceeds 2 MB local helper limit')
    return json.loads(p.read_text(encoding='utf-8'), object_pairs_hook=pairs, parse_constant=bad_constant)


def validate(m):
    object_keys(m, ['schema_version', 'deadline', 'worlds', 'actions', 'states', 'initial'], 'model')
    require(type(m['schema_version']) is int and m['schema_version'] == 1, 'schema_version must be integer 1')
    require(integer(m['deadline'], 0, 24), 'deadline: integer 0..24')
    worlds, actions, states = m['worlds'], m['actions'], m['states']
    require(type(worlds) is dict and 1 <= len(worlds) <= 64, 'worlds: 1..64 entries')
    require(type(actions) is dict and len(actions) <= 12, 'actions: at most 12 entries')
    require(type(states) is dict and 1 <= len(states) <= 128, 'states: 1..128 entries')
    for w, target in worlds.items():
        require(token(w) and token(target), 'world IDs and immutable target labels must be nonempty strings')
    for a, dur in actions.items():
        require(token(a) and integer(dur, 1, 24), 'actions: nonempty names and integer durations 1..24')
    for sid, state in states.items():
        require(token(sid), 'invalid state ID')
        object_keys(state, ['world', 'transitions'], f'state {sid}')
        require(token(state['world']) and state['world'] in worlds, f'{sid}: unknown world')
        trans = state['transitions']
        require(type(trans) is dict and set(trans) <= set(actions), f'{sid}: invalid action map')
        for act, outcomes in trans.items():
            require(type(outcomes) is list and 1 <= len(outcomes) <= 32, f'{sid}/{act}: 1..32 possible outcomes required')
            seen = set()
            for o in outcomes:
                object_keys(o, ['observation', 'next'], f'{sid}/{act} outcome')
                obs, nxt = o['observation'], o['next']
                require(token(obs) and token(nxt) and nxt in states, f'{sid}/{act}: invalid observation or next state')
                # Validate destination's identity without relying on iteration order.
                require(type(states[nxt]) is dict and states[nxt].get('world') == state['world'], f'{sid}/{act}: cannot change hidden world/initial target')
                require((obs, nxt) not in seen, f'{sid}/{act}: duplicate outcome')
                seen.add((obs, nxt))
    init = m['initial']
    require(type(init) is list and init and all(token(s) and s in states for s in init), 'initial: nonempty known state IDs')
    require(len(set(init)) == len(init), 'initial: duplicate state')
    require({states[s]['world'] for s in init} == set(worlds), 'every declared world must have an initial state')
    return m


def synthesize(m, mode='adaptive', max_nodes=20000):
    """Minimize worst-case elapsed ticks, or return a scoped non-result.

    Fixed mode means one precommitted action sequence, optionally stopping
    earlier once the target is known. Both modes require safe/legal actions
    in every still-possible state and correct decisions on all outcomes.
    """
    validate(m)
    require(mode in ('adaptive', 'fixed'), 'mode must be adaptive or fixed')
    require(integer(max_nodes, 1, 100000), 'max_nodes must be 1..100000')
    worlds, actions, states = m['worlds'], m['actions'], m['states']
    steps = {s: st['transitions'] for s, st in states.items()}
    target_of = {s: worlds[st['world']] for s, st in states.items()}
    explored = 0
    choices = {}
    initial = tuple(sorted(m['initial']))
    deadline = m['deadline']

    def targets(B):
        return {target_of[s] for s in B}

    def tick():
        nonlocal explored
        if explored >= max_nodes:
            raise SearchLimit
        explored += 1

    def branches(B, a):
        out = {}
        for s in B:
            for o in steps[s][a]:
                out.setdefault(o['observation'], set()).add(o['next'])
        return {o: tuple(sorted(v)) for o, v in sorted(out.items())}

    def legal(B, t):
        return [a for a in sorted(actions) if actions[a] <= t and all(a in steps[s] for s in B)]

    @lru_cache(None)
    def adaptive(B, t):
        tick()
        if len(targets(B)) == 1:
            return 0
        best, decision = None, None
        for a in legal(B, t):
            d = actions[a]
            bs = branches(B, a)
            remaining = [adaptive(b, t-d) for b in bs.values()]
            if any(v is None for v in remaining):
                continue
            val = d + max(remaining)
            if best is None or val < best:
                best, decision = val, (a, bs)
        if decision is not None:
            choices[B, t] = decision
        return best

    def unresolved(Bs):
        return tuple(sorted(set(b for b in Bs if len(targets(b)) > 1)))

    @lru_cache(None)
    def fixed(Bs, t):
        tick()
        if not Bs:
            return 0
        possible = tuple(sorted(set(s for B in Bs for s in B)))
        best, decision = None, None
        for a in legal(possible, t):
            d = actions[a]
            next_Bs = unresolved(b for B in Bs for b in branches(B, a).values())
            v = fixed(next_Bs, t-d)
            if v is not None and (best is None or d+v < best):
                best, decision = d+v, (a, next_Bs)
        if decision is not None:
            choices[Bs, t] = decision
        return best

    result = {'mode': mode, 'deadline': deadline, 'scope': 'declared finite transition model only; no probability or field guarantee'}
    try:
        if mode == 'adaptive':
            value = adaptive(initial, deadline)
        else:
            value = fixed(unresolved([initial]), deadline)
    except SearchLimit:
        return dict(result, status='SEARCH_LIMIT', explored_nodes=explored, worst_case_ticks=None)
    result['explored_nodes'] = explored
    if value is None:
        return dict(result, status='NO_POLICY_WITHIN_BUDGET', worst_case_ticks=None)
    result.update(status='OPTIMAL_WITHIN_DECLARED_CLASS', worst_case_ticks=value)
    if mode == 'fixed':
        seq = []
        Bs, t = unresolved([initial]), deadline
        while Bs:
            a, Bs = choices[Bs, t]
            seq.append(a)
            t -= actions[a]
        result['sequence'] = seq
    else:
        nodes, ids = {}, {}
        def render(B, t):
            key = (B, t)
            if key in ids:
                return ids[key]
            ident = str(len(ids))
            ids[key] = ident
            node = {'compatible_states': list(B), 'remaining_ticks': t}
            nodes[ident] = node
            if len(targets(B)) == 1:
                node['decision'] = next(iter(targets(B)))
            else:
                a, bs = choices[key]
                node.update(action=a, duration=actions[a], branches={o: render(b, t-actions[a]) for o, b in bs.items()})
            return ident
        result['root'] = render(initial, deadline)
        result['nodes'] = nodes
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('model', help='path to the finite experiment model JSON')
    p.add_argument('--mode', choices=('adaptive', 'fixed', 'both'), default='both')
    p.add_argument('--max-nodes', type=int, default=20000)
    args = p.parse_args()
    try:
        m = load_json(args.model)
        result = [synthesize(m, mode, args.max_nodes) for mode in ('adaptive', 'fixed')] if args.mode == 'both' else synthesize(m, args.mode, args.max_nodes)
        print(json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False))
    except (ValueError, OSError, UnicodeError, RecursionError) as e:
        print(json.dumps({'status': 'INVALID_INPUT', 'error': str(e)}, ensure_ascii=False))
        return 2
    return 0


if __name__ == '__main__':
    sys.exit(main())
