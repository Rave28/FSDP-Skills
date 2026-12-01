"""Exact finite passive observation-tree design with a decision deadline.

Scope: explicitly supplied deterministic static worlds, one-use serial
measurements, world-dependent eligibility, fixed ready times and durations.
Minimize worst-case number of measurements before the declared deadline.
No physical actuation, state transitions, statistical noise or field claims.
"""
import argparse
from functools import lru_cache
import json
import sys

from finite_target_design import atom

MAX_MODELS = 64
MAX_MEASUREMENTS = 12
MAX_STATES = 50000


class SearchLimit(Exception):
    pass


def integer(value, label, minimum=0):
    if type(value) is not int or value < minimum:
        raise ValueError(f'{label} must be an integer >= {minimum}.')
    return value


def analyze(payload):
    if not isinstance(payload, dict) or set(payload) != {'models','measurements','start_time','deadline'}:
        raise ValueError('Expected exactly models, measurements, start_time and deadline.')
    start = integer(payload['start_time'], 'start_time')
    deadline = integer(payload['deadline'], 'deadline', start)
    if not isinstance(payload['models'], list) or not isinstance(payload['measurements'], dict):
        raise ValueError('models must be a list and measurements an object.')
    targets = {}
    for m in payload['models']:
        if not isinstance(m, dict) or set(m) != {'id','target'}:
            raise ValueError('Each model requires exactly id and target.')
        w = m['id']
        if not isinstance(w,str) or not w or w in targets:
            raise ValueError('Model IDs must be unique nonempty strings.')
        atom(m['target'])
        targets[w] = m['target']
    measurements = {}
    for name, spec in payload['measurements'].items():
        if not isinstance(name,str) or not name or not isinstance(spec,dict) or not {'outcomes','duration'} <= set(spec) or set(spec)-{'outcomes','duration','ready_at'}:
            raise ValueError('Each measurement requires outcomes, duration and optional ready_at.')
        outcomes = spec['outcomes']
        if not isinstance(outcomes,dict) or set(outcomes)-set(targets):
            raise ValueError('Outcome IDs must be declared model IDs; omissions mean explicit ineligibility.')
        for value in outcomes.values():
            atom(value)
        measurements[name] = (outcomes, integer(spec.get('ready_at',0),'ready_at'), integer(spec['duration'],'duration',1))
    result = {'scope':'EXACT_SUPPLIED_STATIC_FINITE_WORLDS_ONLY',
              'design_class':'SERIAL_ONE_USE_DETERMINISTIC_PASSIVE_OBSERVATION_TREES',
              'objective':'MINIMUM_WORST_CASE_MEASUREMENT_COUNT_BY_DEADLINE',
              'start_time':start,'deadline':deadline,'model_count':len(targets)}
    if not targets:
        return dict(result,status='INCONSISTENT_DATA')
    if len({atom(v) for v in targets.values()}) == 1:
        return dict(result,status='TARGET_IDENTIFIED',minimum_worst_count=0,
                    tree={'target':next(iter(targets.values())), 'decision_time':start,'compatible_models':sorted(targets)})
    if len(targets)>MAX_MODELS or len(measurements)>MAX_MEASUREMENTS:
        return dict(result,status='SEARCH_LIMIT',reason='MODEL_OR_MEASUREMENT_LIMIT',limits={'models':MAX_MODELS,'measurements':MAX_MEASUREMENTS,'states':MAX_STATES})
    choices = {}
    visited = 0

    def partitions(C, name):
        groups = {}
        for w in C:
            value = measurements[name][0][w]
            groups.setdefault(atom(value),[]).append(w)
        return [tuple(v) for v in groups.values()]

    @lru_cache(maxsize=None)
    def optimum(C, remaining, t):
        nonlocal visited
        visited += 1
        if visited > MAX_STATES:
            raise SearchLimit()
        if len({atom(targets[w]) for w in C}) == 1:
            return 0
        best = None
        for name in remaining:
            outcomes, ready, duration = measurements[name]
            end = max(t,ready)+duration
            if end>deadline or any(w not in outcomes for w in C):
                continue
            groups = partitions(C,name)
            # No information, no state change, no readiness advantage from consuming time.
            if len(groups)==1:
                continue
            rest = tuple(m for m in remaining if m!=name)
            child_depths=[]
            for group in groups:
                depth=optimum(group,rest,end)
                if depth is None:
                    break
                child_depths.append(depth)
            if len(child_depths)==len(groups):
                value=1+max(child_depths)
                if best is None or value<best:
                    best=value
                    choices[(C,remaining,t)]=(name,end)
                if best==1:
                    break
        return best

    def build(C,remaining,t):
        if len({atom(targets[w]) for w in C})==1:
            return {'target':targets[C[0]],'compatible_models':list(C),'decision_time':t}
        name,end=choices[(C,remaining,t)]
        rest=tuple(m for m in remaining if m!=name)
        return {'measurement':name,'start_time':end-measurements[name][2], 'available_at':end,
                'branches':[{'outcome':measurements[name][0][g[0]],'next':build(g,rest,end)} for g in partitions(C,name)]}

    C=tuple(sorted(targets)); remaining=tuple(sorted(measurements))
    try:
        depth=optimum(C,remaining,start)
    except SearchLimit:
        return dict(result,status='SEARCH_LIMIT',reason='STATE_LIMIT',states_examined=visited-1)
    if depth is None:
        return dict(result,status='IMPOSSIBLE_IN_DECLARED_CLASS',states_examined=visited)
    return dict(result,status='MINIMUM_FOUND',minimum_worst_count=depth,states_examined=visited,tree=build(C,remaining,start))


def unique_object(pairs):
    result={}
    for k,v in pairs:
        if k in result:
            raise ValueError(f'Duplicate JSON key: {k}')
        result[k]=v
    return result


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input',required=True)
    args=parser.parse_args()
    try:
        with open(args.input,encoding='utf-8') as stream:
            result=analyze(json.load(stream,object_pairs_hook=unique_object))
    except (ValueError,OSError) as exc:
        print(json.dumps({'status':'INPUT_ERROR','message':str(exc)}),file=sys.stderr)
        return 2
    print(json.dumps(result,indent=2,ensure_ascii=False))
    return 0


if __name__=='__main__':
    sys.exit(main())
