#!/usr/bin/env python3
"""Advisory decision comparison for an explicitly reviewed finite reading menu.
No parsing of user intent, source authentication, permissions, dispatch, or actions.
"""
import argparse
import hashlib
import json
import re
from pathlib import Path

MAX_BYTES = 2_000_000
MAX_READINGS = 64
MAX_ACTIONS = 128
MAX_PROBES = 32
MAX_ANSWERS = 64
OUTCOMES = {'COMPLETE', 'ADVANCES', 'CONFLICT', 'UNKNOWN', 'NEUTRAL'}
ADMISSIONS = {'LOCAL_ALLOWED', 'EXTERNAL_PREFLIGHT', 'DENIED', 'UNKNOWN'}
AVAILABILITY = {'READY', 'UNAVAILABLE', 'UNKNOWN'}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def fields(value, names, label):
    require(isinstance(value, dict) and set(value) == set(names.split()), label + ': wrong fields')


def text(value, label):
    require(isinstance(value, str) and 0 < len(value) <= 4096 and value.strip(), label + ': nonblank bounded text required')
    return value


def enumeration(value, options, label):
    text(value, label)
    require(value in options, label + ': unknown value')


def sha(value, label):
    require(isinstance(value, str) and re.fullmatch('[0-9a-f]{64}', value) is not None, label + ': expected sha256')


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(',', ':'), allow_nan=False).encode('utf-8')).hexdigest()


def rows(value, maximum, label):
    require(isinstance(value, list) and len(value) <= maximum, label + ': bounded array required')
    return value


def keyed(value, maximum, label):
    result = {}
    for row in rows(value, maximum, label):
        require(isinstance(row, dict), label + ': object required')
        k = text(row.get('id'), label + ' id')
        require(k not in result, label + ': duplicate id')
        result[k] = row
    return result


def validate(model, observations, pin):
    sha(pin, 'independent model pin')
    require(digest(model) == pin, 'current reviewed model differs from independent pin')
    fields(model, 'schema_version scope coverage readings actions probes', 'model')
    require(type(model['schema_version']) is int and model['schema_version'] == 1, 'schema version must be 1')
    fields(model['scope'], 'project branch goal_revision request_sha256', 'scope')
    for k in ('project', 'branch', 'goal_revision'):
        text(model['scope'][k], k)
    sha(model['scope']['request_sha256'], 'request identity')
    enumeration(model['coverage'], {'DECLARED_MENU', 'OPEN'}, 'coverage')
    readings = keyed(model['readings'], MAX_READINGS, 'readings')
    actions = keyed(model['actions'], MAX_ACTIONS, 'actions')
    probes = keyed(model['probes'], MAX_PROBES, 'probes')
    require(bool(readings) and bool(actions), 'nonempty readings and action menu required')
    for action in actions.values():
        fields(action, 'id description admission availability', 'action')
        text(action['description'], 'action description')
        enumeration(action['admission'], ADMISSIONS, 'admission')
        enumeration(action['availability'], AVAILABILITY, 'availability')
    for reading in readings.values():
        fields(reading, 'id basis target outcomes', 'reading')
        text(reading['basis'], 'source basis')
        text(reading['target'], 'target')
        require(isinstance(reading['outcomes'], dict) and set(reading['outcomes']) == set(actions), 'complete reading/action matrix required')
        for v in reading['outcomes'].values():
            enumeration(v, OUTCOMES, 'outcome')
    for probe in probes.values():
        fields(probe, 'id kind description availability answers', 'probe')
        text(probe['description'], 'probe description')
        enumeration(probe['kind'], {'RECOVER_SOURCE', 'CLARIFY_USER'}, 'probe kind')
        enumeration(probe['availability'], AVAILABILITY, 'probe availability')
        answers = probe['answers']
        require(isinstance(answers, dict) and 0 < len(answers) <= MAX_ANSWERS, 'nonempty bounded answer mapping required')
        covered = set()
        for label, support in answers.items():
            text(label, 'answer label')
            support = rows(support, MAX_READINGS, 'answer support')
            names = [text(x, 'reading reference') for x in support]
            require(bool(names) and len(names) == len(set(names)) and set(names) <= set(readings), 'empty, duplicate or unknown reading support')
            covered.update(names)
        require(covered == set(readings), 'every reading needs a possible answer for each probe')
    fields(observations, 'model_sha256 answers', 'observations')
    require(observations['model_sha256'] == pin, 'observations do not bind current model')
    used = set()
    for obs in rows(observations['answers'], MAX_PROBES, 'observed answers'):
        fields(obs, 'probe answer evidence_ref', 'observation')
        k = text(obs['probe'], 'observed probe')
        require(k in probes and k not in used, 'unknown or repeated observed probe')
        require(probes[k]['availability'] == 'READY', 'observed probe not admitted ready')
        text(obs['answer'], 'actual answer label')
        text(obs['evidence_ref'], 'observation evidence locator')
        used.add(k)
    return readings, actions, probes


def evaluate(model, observations, expected_model_sha256):
    readings, actions, probes = validate(model, observations, expected_model_sha256)
    blocked = {}
    for k, a in actions.items():
        if a['admission'] != 'LOCAL_ALLOWED':
            blocked[k] = a['admission']
        elif a['availability'] != 'READY':
            blocked[k] = 'AVAILABILITY_' + a['availability']
    ready = set(actions) - set(blocked)
    active = set(readings)
    history = []
    problem = None
    for obs in observations['answers']:
        probe = probes[obs['probe']]
        if obs['answer'] not in probe['answers']:
            problem = 'UNMODELED_ANSWER'
            break
        active &= set(probe['answers'][obs['answer']])
        history.append(dict(obs, compatible_readings=sorted(active)))
        if not active:
            problem = 'INCONSISTENT_ANSWERS'
            break

    def common(ids):
        if not ids:
            return {'complete': [], 'progress': []}
        full, progress = [], []
        for k in sorted(ready):
            col = {readings[w]['outcomes'][k] for w in ids}
            if col == {'COMPLETE'}:
                full.append(k)
            elif col <= {'COMPLETE', 'ADVANCES'}:
                progress.append(k)
        return {'complete': full, 'progress': progress}

    # Do not infer a result from an empty or out-of-model compatible class.
    if problem:
        return {'schema_version':1,'scope':model['scope'],'model_sha256':expected_model_sha256,
                'decision':'REVIEW_MODEL','reason':problem,'coverage':model['coverage'],'compatible_readings':sorted(active),
                'unapplied_observations':observations['answers'][len(history):],
                'observations':history,'common_complete':[],'common_progress':[], 'candidate_action_ids':[],
                'blocked_actions':dict(sorted(blocked.items())), 'probes':{},'authorization_granted':False,'execution_performed':False}
    base = common(active)
    probes_out = {}
    used = {obs['probe'] for obs in observations['answers']}
    for k, p in sorted(probes.items()):
        if k in used or p['availability'] != 'READY':
            continue
        answer_cases = {}
        for label, support in sorted(p['answers'].items()):
            left = active & set(support)
            if left:
                answer_cases[label] = dict(common(left), compatible_readings=sorted(left))
        assert answer_cases  # total coverage on the remaining nonempty menu
        changed = any({'complete':a['complete'],'progress':a['progress']} != base for a in answer_cases.values())
        probes_out[k] = {'kind':p['kind'],'answer_cases':answer_cases,
            'guarantees_completion':all(a['complete'] for a in answer_cases.values()),
            'guarantees_progress':all(a['complete'] or a['progress'] for a in answer_cases.values()),
            'narrows_some':any(len(a['compatible_readings']) < len(active) for a in answer_cases.values()),
            'narrows_all':all(len(a['compatible_readings']) < len(active) for a in answer_cases.values()),
            'changes_action_options':changed}
    relevant_sources = [k for k,p in probes_out.items() if p['kind']=='RECOVER_SOURCE' and p['changes_action_options']]
    relevant_questions = [k for k,p in probes_out.items() if p['kind']=='CLARIFY_USER' and p['changes_action_options']]
    if model['coverage'] == 'OPEN':
        decision, candidates = 'CONDITIONAL_MENU', []
    elif base['complete']:
        decision, candidates = 'COMMON_COMPLETE', base['complete']
    elif base['progress']:
        decision, candidates = 'COMMON_PROGRESS', base['progress']
    elif relevant_sources:
        decision, candidates = 'RECOVER_CONTEXT', []
    elif relevant_questions:
        decision, candidates = 'CLARIFY_INTENT', []
    else:
        decision, candidates = 'CONDITIONAL_OR_BLOCKED', []
    return {'schema_version':1,'scope':model['scope'],'model_sha256':expected_model_sha256,
            'decision':decision,'coverage':model['coverage'],'compatible_readings':sorted(active),'observations':history,
            'common_complete':base['complete'],'common_progress':base['progress'],'candidate_action_ids':candidates,
            'per_reading':{k:dict(common({k}),target=readings[k]['target']) for k in sorted(active)},
            'blocked_actions':dict(sorted(blocked.items())),'probes':probes_out,
            'decision_relevant_source_probes':relevant_sources,'decision_relevant_questions':relevant_questions,
            'authorization_granted':False,'execution_performed':False,
            'limitations':'Declared static reading/action and answer menu only; no inferred intent, quality ranking, question effect, permission, joint action compatibility, or execution guarantee.'}


def load(path):
    require(path.stat().st_size <= MAX_BYTES, 'JSON exceeds supported size')
    def unique(pairs):
        d = {}
        for k,v in pairs:
            require(k not in d, 'duplicate JSON key')
            d[k] = v
        return d
    def bad(value):
        raise ValueError('nonfinite JSON constant')
    return json.loads(path.read_text(encoding='utf-8'), object_pairs_hook=unique, parse_constant=bad)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('model', type=Path)
    parser.add_argument('observations', type=Path)
    parser.add_argument('--model-sha256', required=True)
    a = parser.parse_args()
    try:
        result = evaluate(load(a.model), load(a.observations), a.model_sha256)
    except (ValueError, OSError, TypeError, KeyError, RecursionError) as exc:
        print(json.dumps({'status':'INVALID_INPUT','reason':str(exc)}, ensure_ascii=False, sort_keys=True))
        return 2
    print(json.dumps(result, indent=2, ensure_ascii=False, sort_keys=True))
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
