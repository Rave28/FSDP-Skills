#!/usr/bin/env python3
"""Read-only, finite exchange review over externally admitted records.

No transport, authentication, permission grant, effect execution, or exactly-once
claim. A request candidate still needs the actual action owner and current host
checks; a result match does not establish scientific truth or effect completion.
"""
import argparse
import hashlib
import json
import re
from pathlib import Path

HEX = re.compile(r'[0-9a-f]{64}\Z')
TASK = {'task_id', 'revision', 'issuer', 'worker', 'action', 'effect_id', 'mode',
        'payload_sha256', 'grant_ref', 'classification'}
ACTION = {'account', 'workspace', 'resource', 'operation'}
MESSAGE = {'schema', 'kind', 'message_id', 'idempotency_key', 'sender', 'recipient',
           'attempt_id', 'task_sha256', 'payload_sha256', 'expires_at', 'route'}
STATES = {'IN_FLIGHT', 'UNKNOWN', 'EFFECT_OBSERVED', 'NO_EFFECT_FINAL', 'READ_ONLY_COMPLETE'}
KINDS = {'REQUEST', 'ACK', 'RESULT', 'REFUSAL'}


def need(ok, why):
    if not ok:
        raise ValueError(why)


def canon_hash(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':'),
                                     ensure_ascii=False, allow_nan=False).encode('utf-8')).hexdigest()


def nonblank(value):
    return isinstance(value, str) and bool(value.strip())


def sha(value):
    return isinstance(value, str) and HEX.fullmatch(value) is not None


def exact(obj, fields, label):
    need(isinstance(obj, dict) and set(obj) == fields, f'invalid {label} fields')


def check_task(t):
    exact(t, TASK, 'task')
    need(all(nonblank(t[k]) for k in TASK - {'action', 'effect_id', 'payload_sha256'}), 'invalid task text')
    need(t['issuer'] != t['worker'], 'principals must differ')
    exact(t['action'], ACTION, 'action')
    need(all(nonblank(v) for v in t['action'].values()), 'invalid action identity')
    need(sha(t['payload_sha256']), 'invalid task payload hash')
    need(t['mode'] in ('READ_ONLY', 'SIDE_EFFECT'), 'invalid mode')
    need(nonblank(t['effect_id']) if t['mode'] == 'SIDE_EFFECT' else t['effect_id'] is None,
         'effect identity must be declared for side effects only')


def check_message(m):
    exact(m, MESSAGE, 'message')
    need(type(m['schema']) is int and m['schema'] == 1 and m['kind'] in KINDS, 'invalid message contract')
    need(all(nonblank(m[k]) for k in ('message_id', 'idempotency_key', 'sender', 'recipient', 'attempt_id')), 'invalid message text')
    need(sha(m['task_sha256']) and sha(m['payload_sha256']), 'invalid message hash')
    need(type(m['expires_at']) is int, 'invalid expiry')
    need(isinstance(m['route'], list) and len(m['route']) >= 2 and all(nonblank(v) for v in m['route']), 'invalid route')


def bound(m, t):
    roles = (t['issuer'], t['worker']) if m['kind'] == 'REQUEST' else (t['worker'], t['issuer'])
    return ((m['sender'], m['recipient']) == roles and m['task_sha256'] == canon_hash(t)
            and (m['kind'] != 'REQUEST' or m['payload_sha256'] == t['payload_sha256']))


def route_ok(m, max_hops):
    r = m['route']
    return r[0] == m['sender'] and r[-1] == m['recipient'] and len(r) == len(set(r)) and len(r)-1 <= max_hops


def key(m):
    return m['sender'], m['recipient'], m['idempotency_key']


def message_key(m):
    return m['sender'], m['message_id']


def review(packet):
    required = {'schema', 'task', 'message', 'history', 'as_of', 'expected_attempt_id',
                'max_hops', 'observations', 'history_coverage'}
    need(isinstance(packet, dict) and required <= set(packet) <= required | {'result_observation'}, 'invalid packet')
    need(type(packet['schema']) is int and packet['schema'] == 1, 'invalid packet schema')
    t, m, hist, cutoff = (packet[k] for k in ('task', 'message', 'history', 'as_of'))
    check_task(t); check_message(m)
    need(type(cutoff) is int and type(packet['max_hops']) is int and packet['max_hops'] >= 1, 'invalid review cutoff or hop limit')
    need(nonblank(packet['expected_attempt_id']), 'missing expected attempt')
    need(isinstance(hist, list), 'invalid history')
    old_attempts, old_ids, old_keys = set(), set(), set()
    for h in hist:
        exact(h, {'task', 'request', 'state', 'source'}, 'history record')
        ht, hm, state = h['task'], h['request'], h['state']
        check_task(ht); check_message(hm)
        need(hm['kind'] == 'REQUEST' and bound(hm, ht), 'unbound historical request')
        need(nonblank(h['source']) and state in STATES, 'invalid history observation')
        need(state in ({'IN_FLIGHT', 'UNKNOWN', 'READ_ONLY_COMPLETE', 'NO_EFFECT_FINAL'} if ht['mode'] == 'READ_ONLY' else STATES - {'READ_ONLY_COMPLETE'}), 'invalid mode/state pair')
        need(hm['attempt_id'] not in old_attempts and message_key(hm) not in old_ids and key(hm) not in old_keys, 'conflicting historical identities')
        old_attempts.add(hm['attempt_id']); old_ids.add(message_key(hm)); old_keys.add(key(hm))

    mid = canon_hash(m)
    def out(status, witnesses=()):
        return {'status': status, 'task_sha256': canon_hash(t), 'message_sha256': mid,
                'attempt_id': m['attempt_id'], 'effect_id': t['effect_id'],
                'witnesses': [{'attempt_id': h['request']['attempt_id'], 'state': h['state'],
                               'source': h['source']} for h in witnesses],
                'execution_state': 'NOT_EXECUTED', 'authority': 'ADVISORY_ONLY',
                'delivery_guarantee': 'AT_LEAST_ONCE_OR_UNKNOWN'}

    if not bound(m, t) or m['attempt_id'] != packet['expected_attempt_id']:
        return out('REJECT_BINDING')
    if not route_ok(m, packet['max_hops']):
        return out('REJECT_ROUTE')
    if cutoff >= m['expires_at']:
        return out('EXPIRED')
    o = packet['observations']
    if not isinstance(o, dict) or o.get('message_sha256') != mid or type(o.get('as_of')) is not int or o['as_of'] != cutoff or not nonblank(o.get('source')):
        return out('HOLD_CURRENT_OBSERVATIONS')
    if o.get('origin') != 'MATCHED':
        return out('HOLD_ORIGIN')
    if o.get('data_scope') != 'ALLOW':
        return out('HOLD_DATA_SCOPE')
    if o.get('recipient_permission') != 'ALLOW':
        return out('HOLD_PERMISSION')

    if m['kind'] != 'REQUEST':
        # A response is evidence about one exact accepted request, not a fresh
        # authorization of that request. No mutation or downstream execution.
        matches = [h for h in hist if h['request']['attempt_id'] == m['attempt_id']]
        if not matches or matches[0]['task'] != t:
            return out('HOLD_REQUEST_RECORD', matches)
        if message_key(m) in old_ids or key(m) in old_keys:
            return out('IDENTITY_CONFLICT', matches)
        if m['kind'] == 'ACK':
            return out('RECEIPT_ONLY', matches)
        if m['kind'] == 'REFUSAL':
            return out('PEER_REFUSAL_REPORTED', matches)
        e = packet.get('result_observation')
        if isinstance(e, dict) and e.get('message_sha256') == mid and e.get('state') == 'MATCHED' and nonblank(e.get('source')):
            return out('MATCHED_RESULT_EVIDENCE', matches)
        return out('PEER_REPORTED', matches)

    collisions = [h for h in hist if h['request']['attempt_id'] == m['attempt_id'] or message_key(h['request']) == message_key(m) or key(h['request']) == key(m)]
    if collisions:
        if len(collisions) == 1 and collisions[0]['request'] == m and collisions[0]['task'] == t:
            return out('DUPLICATE_NO_ACTION', collisions)
        return out('IDENTITY_CONFLICT', collisions)
    if t['mode'] == 'SIDE_EFFECT':
        same_effect = sorted((h for h in hist if h['task']['effect_id'] == t['effect_id']), key=lambda h:h['request']['attempt_id'])
        if any(h['task']['action'] != t['action'] for h in same_effect):
            return out('EFFECT_ID_CONFLICT', same_effect)
        completed = [h for h in same_effect if h['state'] == 'EFFECT_OBSERVED']
        if completed:
            return out('EFFECT_ALREADY_OBSERVED', completed)
        unresolved = [h for h in same_effect if h['state'] != 'NO_EFFECT_FINAL']
        if unresolved:
            return out('HOLD_RECONCILE_EFFECT', unresolved)
        c = packet['history_coverage']
        context = {'schema': 1, 'effect_id': t['effect_id'], 'action': t['action'],
                   'message_sha256': mid, 'as_of': cutoff, 'records': same_effect}
        if not (isinstance(c, dict) and c.get('state') == 'ADMITTED_COMPLETE_FOR_EFFECT'
                and c.get('context_sha256') == canon_hash(context) and nonblank(c.get('source'))):
            return out('HOLD_HISTORY', same_effect)
    return out('REQUEST_CANDIDATE')


def unique_pairs(pairs):
    result = {}
    for k, v in pairs:
        need(k not in result, 'duplicate JSON key: '+k)
        result[k] = v
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('packet', type=Path)
    args = p.parse_args()
    try:
        result = review(json.loads(args.packet.read_text(encoding='utf-8'), object_pairs_hook=unique_pairs))
        print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
    except (ValueError, TypeError, OSError, KeyError) as e:
        p.exit(2, 'ERROR: '+str(e)+'\n')

if __name__ == '__main__':
    main()
