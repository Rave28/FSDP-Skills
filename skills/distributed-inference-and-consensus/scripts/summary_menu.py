"""Minimum-cost fixed one-round menu of lawful finite summaries."""
from itertools import product
from math import prod
from distributed import labels
from w15_io import cli, keys, arr, obj, integer


def solve(d):
    keys(d, ['nodes','worlds','links'])
    nodes = labels(d['nodes'], 8)
    worlds = arr(d['worlds'])
    if not 1 <= len(worlds) <= 24:
        raise ValueError('world count 1..24')
    for w in worlds:
        keys(w, ['id','observations','acceptable'])
        keys(w['observations'], nodes)
        labels(w['acceptable'], 32)
        if any(type(v) is not str or len(v) > 100 for v in w['observations'].values()):
            raise ValueError('invalid observation')
    ids = labels([w['id'] for w in worlds], 24)
    links = arr(d['links'])
    if len(links) > 8:
        raise ValueError('link count <=8')
    pairs = set()
    for l in links:
        keys(l, ['sender','receiver','options'])
        a,b = l['sender'],l['receiver']
        if a not in nodes or b not in nodes or a == b or (a,b) in pairs:
            raise ValueError('invalid or duplicate directed link')
        pairs.add((a,b))
        options = arr(l['options'])
        if not 1 <= len(options) <= 6:
            raise ValueError('1..6 offered summaries per link')
        domain = {w['observations'][a] for w in worlds}
        for o in options:
            keys(o,['cost','table'])
            integer(o['cost'],0,1000000)
            if set(obj(o['table'])) != domain or any(type(v) is not str or len(v)>100 for v in o['table'].values()):
                raise ValueError('summary must be a total string map on sender opening records')
    counts = [len(l['options'])+1 for l in links]
    if prod(counts) > 10000:
        raise ValueError('exact menu cap 10000 plans')
    best = None
    examined = feasible = 0
    first_obstruction = None
    for plan in product(*(range(c) for c in counts)):
        examined += 1
        cost = sum(l['options'][i-1]['cost'] for l,i in zip(links,plan) if i)
        parent = list(range(len(worlds)))
        def find(i):
            while parent[i] != i:
                i = parent[i]
            return i
        groups = {}
        edges = []
        for node in nodes:
            local = {}
            for j,w in enumerate(worlds):
                record = [w['observations'][node]]
                for l,i in zip(links,plan):
                    if i and l['receiver']==node:
                        record.append(l['options'][i-1]['table'][w['observations'][l['sender']]])
                local.setdefault(tuple(record),[]).append(j)
            groups[node] = local
            for record, group in local.items():
                for j in group[1:]:
                    a,b = find(group[0]),find(j)
                    if a != b:
                        parent[b] = a
                        edges.append({'node':node,'worlds':[ids[group[0]],ids[j]],'record':list(record)})
        comps = {}
        for i in range(len(worlds)):
            comps.setdefault(find(i),[]).append(i)
        allowed = {r:set.intersection(*(set(worlds[j]['acceptable']) for j in js)) for r,js in comps.items()}
        bad = next((r for r, actions in allowed.items() if not actions),None)
        if bad is not None:
            if first_obstruction is None:
                bad_ids = {ids[j] for j in comps[bad]}
                first_obstruction = {'selected':list(plan),'worlds':sorted(bad_ids),
                                     'common_actions':[], 'spanning_links':[e for e in edges if set(e['worlds'])<=bad_ids]}
            continue
        feasible += 1
        if best is None or cost < best['minimum_cost']:
            decoders = {node:[{'record':list(record),'worlds':[ids[j] for j in js],
                               'action':min(allowed[find(js[0])])} for record,js in sorted(local.items())]
                        for node,local in groups.items()}
            best = {'minimum_cost':cost, 'selected':list(plan), 'decoders':decoders}
    out = {'plans_examined':examined, 'feasible_plans':feasible,
           'scope':'fixed publicly known one-round plan, reliable authorized summaries of opening records only; no adaptive/world-dependent selection or real disclosure; costs are declared communication-resource units'}
    if best is None:
        return {'status':'NO_FEASIBLE_PLAN','example_obstruction':first_obstruction,**out}
    return {'status':'MINIMUM_COST_COMMON_ACTION_PLAN',**best,**out}


if __name__ == '__main__':
    cli(solve)
