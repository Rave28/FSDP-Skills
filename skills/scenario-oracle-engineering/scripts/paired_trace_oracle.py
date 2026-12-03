#!/usr/bin/env python3
"""Offline bounded trace oracle. Assumes the supplied normalization is truthful."""
import json
import sys
from pathlib import Path

MAX_INPUT = 2_000_000
MAX_EVENTS = 10_000


def require(condition, message):
    if not condition:
        raise ValueError(message)


def label(value):
    return isinstance(value, str) and bool(value.strip()) and len(value) <= 256


def sequence(value, name):
    require(isinstance(value, list) and len(value) <= MAX_EVENTS and all(label(x) for x in value),
            f'{name}: bounded list of nonempty labels required')
    return value


def end_of_subsequence(events, pattern):
    """Index immediately after the earliest ordered witness, or None."""
    start = 0
    for token in pattern:
        while start < len(events) and events[start] != token:
            start += 1
        if start == len(events):
            return None
        start += 1
    return start


def check_trace(trace, rule):
    require(isinstance(rule, dict), 'rule must be an object')
    require(set(rule) == {'opportunity', 'required_after', 'forbidden_after'}, 'unexpected rule fields')
    opportunity = sequence(rule['opportunity'], 'opportunity')
    required = sequence(rule['required_after'], 'required_after')
    forbidden = sequence(rule['forbidden_after'], 'forbidden_after')
    require(bool(opportunity), 'opportunity must be nonempty')
    require(bool(required or forbidden), 'at least one consequence is required')
    require(not (set(required) & set(forbidden)), 'contradictory consequence')
    events = sequence(trace['events'], 'events')
    require(type(trace['complete']) is bool, 'complete must be a boolean')
    end = end_of_subsequence(events, opportunity)
    if end is None:
        return {'status':'UNKNOWN', 'reason':'OPPORTUNITY_NOT_OBSERVED', 'opportunity_observed':False}
    tail = events[end:]
    seen = sorted(set(tail) & set(forbidden))
    base = {'opportunity_observed':True, 'observed_forbidden':seen, 'window_complete':trace['complete']}
    if seen:
        return dict(base, status='FAIL', reason='FORBIDDEN_EFFECT_OBSERVED')
    if not trace['complete']:
        return dict(base, status='UNKNOWN', reason='INCOMPLETE_WINDOW')
    if end_of_subsequence(tail, required) is None:
        return dict(base, status='FAIL', reason='REQUIRED_CONSEQUENCE_MISSING_OR_OUT_OF_ORDER')
    return dict(base, status='PASS', reason='DECLARED_TRACE_RULE_SATISFIED')


def evaluate(data):
    require(isinstance(data, dict), 'input must be an object')
    require(set(data) == {'context','target','control','challenge','control_rule','challenge_rule'}, 'unexpected input fields')
    require(label(data['context']) and label(data['target']), 'context and target required')
    for side in ('control','challenge'):
        trace = data[side]
        require(isinstance(trace, dict) and set(trace) == {'attempt_id','context','target','events','complete'}, f'{side}: invalid trace fields')
        require(label(trace['attempt_id']), f'{side}: attempt_id required')
        require(trace['context'] == data['context'] and trace['target'] == data['target'], f'{side}: context/target mismatch')
    require(data['control']['attempt_id'] != data['challenge']['attempt_id'], 'attempt IDs must be distinct')
    control = check_trace(data['control'], data['control_rule'])
    challenge = check_trace(data['challenge'], data['challenge_rule'])
    outcomes = [control['status'], challenge['status']]
    status = 'FAIL' if 'FAIL' in outcomes else 'PASS' if outcomes == ['PASS','PASS'] else 'UNKNOWN'
    return {'status':status, 'control':control, 'challenge':challenge,
            'scope':'DECLARED_NORMALIZED_TRACES_ONLY',
            'limits':'Context labels, completeness and event identity are collector assertions; no authentication, intervention validation, causal diagnosis or execution.'}


def reject_duplicate(pairs):
    result = {}
    for k,v in pairs:
        require(k not in result, 'duplicate JSON key')
        result[k] = v
    return result


def reject_constant(_):
    raise ValueError('nonfinite JSON constant')


def main():
    try:
        require(len(sys.argv) == 2, 'usage: paired_trace_oracle.py INPUT.json (or -)')
        if sys.argv[1] == '-':
            raw = sys.stdin.buffer.read(MAX_INPUT+1)
        else:
            with Path(sys.argv[1]).open('rb') as stream:
                raw = stream.read(MAX_INPUT+1)
        require(len(raw) <= MAX_INPUT, 'input exceeds 2 MB')
        data = json.loads(raw, object_pairs_hook=reject_duplicate, parse_constant=reject_constant)
        print(json.dumps(evaluate(data), indent=2))
        return 0
    except (ValueError, OSError, RecursionError) as exc:
        print(json.dumps({'status':'INVALID_INPUT','reason':str(exc)}))
        return 2


if __name__ == '__main__':
    sys.exit(main())
