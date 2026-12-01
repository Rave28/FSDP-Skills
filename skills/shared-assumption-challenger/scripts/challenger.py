"""Exact contrasts on a declared finite set of worlds; never an empirical oracle."""
import argparse
import copy
import itertools
import hashlib
import json
from pathlib import Path


def require(ok, message):
    if not ok:
        raise ValueError(message)


def label(value):
    require(isinstance(value, str) and bool(value.strip()), 'expected nonempty identifier')
    return value


def scalar(value):
    require(type(value) in (str, int, bool, type(None)), 'use exact JSON scalars, not floats')
    return json.dumps(value, ensure_ascii=True)


def mapping(value):
    require(isinstance(value, dict), 'expected object')
    return value


def sequence(value):
    require(isinstance(value, list), 'expected list')
    return value


def unique_labels(values):
    values = [label(v) for v in sequence(values)]
    require(len(values) == len(set(values)), 'duplicate identifier')
    return set(values)


def by_id(rows):
    result = {}
    for row in sequence(rows):
        key = label(mapping(row)['id'])
        require(key not in result, 'duplicate row identifier')
        result[key] = row
    return result


def observations(row):
    return {label(k): scalar(v) for k, v in mapping(row).items()}


def analyze(case):
    """Evaluate a selected common premise and offered measurement protocols.

    The input is a model supplied by a researcher, not authenticated evidence.
    World feasibility, completeness and protocol realization remain external.
    """
    case = mapping(case)
    claim_id, scope = label(case['claim_id']), label(case['scope'])
    premise = label(case['premise'])
    required = unique_labels(case['required'])
    relaxable = unique_labels(case['relaxable'])
    require(relaxable <= required and premise in relaxable, 'selected premise is not relaxable')
    observed = observations(case['observed'])
    require(bool(observed), 'declare the common observed information')
    asserted = scalar(case['asserted_target'])
    checks = by_id(case['checks'])
    require(len(checks) >= 2, 'need at least two checks for this contract')
    statuses = {'OBSERVED_SHARED', 'PLAUSIBLE_SHARED', 'INDEPENDENT_ON_THIS_EDGE', 'UNKNOWN'}
    for c in checks.values():
        require(c['status'] in statuses, 'invalid dependency status')
        label(c['source'])
    known = sum(c['status'] == 'OBSERVED_SHARED' for c in checks.values())
    plausible = sum(c['status'] in ('OBSERVED_SHARED', 'PLAUSIBLE_SHARED') for c in checks.values())
    dependence = ('OBSERVED_SHARED' if known >= 2 else 'PLAUSIBLE_SHARED' if plausible >= 2
                  else 'INDEPENDENCE_UNRESOLVED')
    worlds = by_id(case['worlds'])
    targets, excluded, original, relaxed = {}, {}, [], []
    for key, world in sorted(worlds.items()):
        assignment = mapping(world['premises'])
        require(set(assignment) == required and all(type(v) is bool for v in assignment.values()),
                'declare one Boolean value for every required premise')
        obs = observations(world['observations'])
        require(set(observed) <= set(obs), 'world missing an observed field')
        targets[key] = scalar(world['target'])
        if any(obs[k] != v for k, v in observed.items()):
            excluded[key] = 'OBSERVATION_MISMATCH'
        elif any(not assignment[p] for p in required - {premise}):
            excluded[key] = 'OTHER_REQUIRED_PREMISE_FALSE'
        elif assignment[premise]:
            original.append(key)
        else:
            relaxed.append(key)
    support = [w for w in original if targets[w] == asserted]
    counter = [w for w in original if targets[w] != asserted]
    baseline = ('IN_SCOPE_COUNTEREXAMPLE' if counter else 'NO_COUNTEREXAMPLE_IN_LISTED_WORLDS'
                if original else 'NO_LISTED_BASELINE_WORLD')
    boundary = [[a,b] for a in support for b in relaxed if targets[a] != targets[b]]
    challenge = ('ROBUSTNESS_BOUNDARY_WITNESS' if boundary else 'NO_LISTED_BOUNDARY_WITNESS'
                 if support else 'NO_SUPPORTING_BASELINE_ANCHOR')
    viable = sorted(original + relaxed)
    pairs = [(a,b) for a,b in itertools.combinations(viable, 2) if targets[a] != targets[b]]
    cross = [(a,b) for a,b in pairs if (a in original) != (b in original)]
    protocols = []
    for key, protocol in by_id(case['protocols']).items():
        outcomes = {}
        for w, values in mapping(protocol['outcomes']).items():
            require(w in worlds, 'unknown world in protocol')
            vals = {scalar(v) for v in sequence(values)}
            require(bool(vals), 'empty outcome set is not evidence of separation')
            outcomes[w] = vals
        separated, overlap, unknown = [], [], []
        for a,b in pairs:
            if a not in outcomes or b not in outcomes:
                unknown.append((a,b))
            elif outcomes[a].isdisjoint(outcomes[b]):
                separated.append((a,b))
            else:
                overlap.append((a,b))
        protocols.append({'id': key, 'separated_pairs': [list(p) for p in separated],
                          'overlap_pairs': [list(p) for p in overlap],
                          'unknown_pairs': [list(p) for p in unknown],
                          'separates_cross_scope': all(p in separated for p in cross) if cross else None,
                          'identifies_target': len(separated) == len(pairs) if pairs else None})
    return {'case_sha256': hashlib.sha256(json.dumps(case, sort_keys=True, separators=(',', ':'), allow_nan=False).encode('utf-8')).hexdigest(),
            'claim_id': claim_id, 'scope': scope, 'premise': premise,
            'asserted_target': case['asserted_target'], 'dependence': dependence,
            'checks': copy.deepcopy(list(checks.values())), 'baseline': baseline,
            'baseline_worlds': original, 'baseline_counterexamples': counter,
            'relaxed_worlds': relaxed, 'excluded_worlds': excluded,
            'challenge': challenge, 'boundary_witnesses': boundary,
            'cross_scope_pairs': [list(p) for p in cross],
            'different_target_pairs': [list(p) for p in pairs], 'protocols': protocols,
            'execution': 'FINITE_MODEL_CHECK_ONLY',
            'limits': 'Declared worlds and outcome sets only; no empirical independence, completeness, authorization or physical execution established.'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case', type=Path)
    args = parser.parse_args()
    print(json.dumps(analyze(json.loads(args.case.read_text(encoding='utf-8'))), indent=2))


if __name__ == '__main__':
    main()
