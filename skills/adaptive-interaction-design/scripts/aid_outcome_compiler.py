"""Bounded, pure outcome-plan compiler. No external calls, authority or effects."""
import argparse
import itertools
import json
from pathlib import Path


def compile_outcomes(model, selected, budget, retained=()):
    costs = model['costs']
    raw_routes = model['routes']
    if any(type(x) is not int or x < 0 for x in costs.values()):
        raise ValueError('costs must be nonnegative integers')
    if type(budget) is not int or budget < 0:
        raise ValueError('budget must be a nonnegative integer')
    known = set(costs)
    keep = frozenset(retained)
    if not keep <= known:
        raise ValueError('unknown retained operation')
    goals = tuple(sorted(set(selected)))
    if not set(goals) <= set(raw_routes):
        raise ValueError('unknown target')
    if len(goals) > 10:
        raise ValueError('limit: 10 selected targets, not infeasibility')
    menus = tuple(frozenset(p) for p in model['panels'])
    routes = {g: tuple(frozenset(r) for r in rs) for g, rs in raw_routes.items()}
    if any(not p <= known for p in menus) or any(not r <= known for rs in routes.values() for r in rs):
        raise ValueError('unknown operation in declared route or panel')
    def allowed(s):
        return any(s <= p for p in menus)
    def cost(s):
        return sum(costs[x] for x in s - keep)
    # A retained operation still has to be compatible with the current panel.
    # It costs zero only because the caller declares an already admitted result.
    viable = {g: tuple(r for r in routes[g] if allowed(r)) for g in goals}
    combinations_bound = 1
    for g in goals:
        combinations_bound *= 1 + len(viable[g])
    if combinations_bound > 100000:
        raise ValueError('search limit exceeded, not infeasibility')
    def find(gs, offered=viable):
        best, witnesses = None, set()
        for combo in itertools.product(*(offered[g] for g in gs)):
            union = frozenset().union(*combo)
            if not allowed(union):
                continue
            c = cost(union)
            if best is None or c < best:
                best, witnesses = c, {union}
            elif c == best:
                witnesses.add(union)
        return best, sorted([sorted(w) for w in witnesses])
    full, plans = find(goals)
    minimums = {g: min(map(cost, viable[g]), default=None) for g in goals}
    separate = sum(minimums.values()) if all(c is not None for c in minimums.values()) else None
    individual = {g: tuple(r for r in viable[g] if cost(r) == minimums[g]) for g in goals}
    dedup, _ = find(goals, individual)
    feasible = []
    for n in range(len(goals)+1):
        for gs in itertools.combinations(goals, n):
            c, ws = find(gs)
            if c is not None and c <= budget:
                feasible.append({'goals': list(gs), 'cost': c, 'plans': ws})
    maximal = [r for r in feasible if not any(set(r['goals']) < set(s['goals']) for s in feasible)]
    return {'selected': list(goals), 'budget': budget, 'retained': sorted(keep),
            'minimum_full_cost': full, 'optimal_full_plans': plans,
            'full_within_budget': full is not None and full <= budget,
            'individual_minimum_costs': minimums, 'separate_cost': separate,
            'best_union_of_individual_minima': dedup,
            'maximal_within_budget': maximal}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('model', type=Path)
    parser.add_argument('--budget', type=int, required=True)
    parser.add_argument('--goals', nargs='*')
    parser.add_argument('--retained', nargs='*', default=[])
    a = parser.parse_args()
    m = json.loads(a.model.read_text())
    print(json.dumps(compile_outcomes(m, list(m['routes']) if a.goals is None else a.goals, a.budget, a.retained), indent=2))
