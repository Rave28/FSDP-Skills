#!/usr/bin/env python3
"""Compare admitted, finite per-scope discovery and permission observations.

No discovery, authentication, schema inclusion, authorization or tool execution.
"""
import argparse
import hashlib
import json
import re
from pathlib import Path


def require(condition, message):
    if not condition:
        raise ValueError(message)


def text(value):
    return isinstance(value, str) and bool(value.strip()) and len(value) <= 4096


def sha(value):
    return isinstance(value, str) and re.fullmatch(r'[0-9a-f]{64}', value) is not None


def digest(value):
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True,
                                    separators=(',', ':'), allow_nan=False).encode()).hexdigest()


def fields(value, keys, label):
    require(isinstance(value, dict) and set(value) == set(keys), 'invalid ' + label)


SCOPE = ('host', 'scope', 'session', 'server')


def assess(doc, expected_intent_sha256):
    fields(doc, ('intent', 'snapshot', 'authority'), 'bundle')
    i, s, a = (doc[k] for k in ('intent', 'snapshot', 'authority'))
    fields(i, (*SCOPE, 'tool', 'target', 'arguments', 'definition_sha256'), 'intent')
    require(all(text(i[k]) for k in (*SCOPE, 'tool', 'target')), 'invalid intent identity')
    require(isinstance(i['arguments'], dict) and sha(i['definition_sha256']) and sha(expected_intent_sha256),
            'invalid intent payload or pin')
    fields(s, (*SCOPE, 'revision', 'complete', 'catalog', 'offered', 'found'), 'snapshot')
    require(all(text(s[k]) for k in (*SCOPE, 'revision')) and type(s['complete']) is bool,
            'invalid snapshot identity or coverage')
    require(isinstance(s['catalog'], dict) and len(s['catalog']) <= 4096 and
            all(text(k) and isinstance(v, dict) and bool(v) for k, v in s['catalog'].items()), 'invalid catalog')
    require(isinstance(s['offered'], list) and all(text(k) for k in s['offered']) and
            len(set(s['offered'])) == len(s['offered']), 'invalid offered inventory')
    # A found record may be stale or outside the currently listed scope; preserve that distinction.
    require(isinstance(s['found'], dict) and len(s['found']) <= 4096, 'invalid found inventory')
    for name, receipt in s['found'].items():
        require(text(name), 'invalid found name')
        fields(receipt, (*SCOPE, 'definition_sha256'), 'found receipt')
        require(all(text(receipt[k]) for k in SCOPE) and sha(receipt['definition_sha256']), 'invalid found binding')
    fields(a, ('intent_sha256', 'snapshot_sha256', 'state'), 'authority observation')
    require(sha(a['intent_sha256']) and sha(a['snapshot_sha256']) and
            a['state'] in ('permitted', 'denied', 'unknown'), 'invalid authority observation')
    ip, sp = digest(i), digest(s)
    n = i['tool']; current = s['catalog'].get(n); found = s['found'].get(n)
    dp = digest(current) if current is not None else None
    same_scope = all(i[k] == s[k] for k in SCOPE)
    found_matches = found is not None and all(found[k] == s[k] for k in SCOPE) and found['definition_sha256'] == dp
    authority_matches = a['intent_sha256'] == ip and a['snapshot_sha256'] == sp
    if ip != expected_intent_sha256:
        status = 'INTENT_MISMATCH'
    elif not same_scope:
        status = 'SCOPE_MISMATCH'
    elif current is None:
        status = 'ABSENT_IN_DECLARED_SCOPE' if s['complete'] else 'CATALOG_INCOMPLETE'
    elif dp != i['definition_sha256']:
        status = 'CONTRACT_CHANGED'
    elif n not in s['offered'] and not found_matches:
        status = 'REDISCOVER' if found is not None else 'DISCOVER_REQUIRED'
    elif not authority_matches or a['state'] == 'unknown':
        status = 'AUTHORITY_UNRESOLVED'
    elif a['state'] == 'denied':
        status = 'AUTHORITY_DENIED'
    else:
        status = 'READY_FOR_NATIVE_PREFLIGHT'
    return {'status':status, 'intent_sha256':ip,'snapshot_sha256':sp,
            'current_definition_sha256':dp,'catalog_present':current is not None,
            'offered':n in s['offered'],'found_matches':found_matches,
            'authority_matches':authority_matches,'execution':'NOT_EXECUTED',
            'limits':'Admitted finite observations and exact digests only. No authentication, schema validation or inclusion, atomic commit, provider-side enforcement, or granted authority. Use native per-call preflight.'}


def pairs(items):
    out={}
    for k,v in items:
        require(k not in out,'duplicate JSON key'); out[k]=v
    return out


def load(path):
    p=Path(path); require(p.stat().st_size<=4_000_000,'input too large')
    return json.loads(p.read_text(),object_pairs_hook=pairs,
                      parse_constant=lambda x: (_ for _ in ()).throw(ValueError('nonfinite constant')))


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('bundle'); parser.add_argument('--intent-sha256',required=True)
    args=parser.parse_args()
    print(json.dumps(assess(load(args.bundle),args.intent_sha256),indent=2,sort_keys=True))
