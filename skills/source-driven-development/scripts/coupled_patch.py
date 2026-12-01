#!/usr/bin/env python3
"""Pure, revision-bound batch plan for exact group-count-preserving unit transfers.

No write, permission grant, source authentication, or claim of distributed atomicity.
Use the complete declared snapshot and independently supplied intent pin. The
storage owner must check the current state and commit the full plan atomically.
"""
from collections import Counter
import argparse
import json
from pathlib import Path
from migration_compat import Contract, digest, obj, require, strict_json

MAX_PATCHES = 256


def text(v):
    return type(v) is str and 0 < len(v) <= 65536 and bool(v.strip())


def balance(edges):
    net = Counter()
    for _, a, b in edges:
        net[a] -= 1
        net[b] += 1
    return {k: v for k, v in sorted(net.items()) if v}


def cycle_partition(edges):
    """Inclusion-minimal count-neutral groups; not globally optimal partition.

    An edge is (record_id, from_group, to_group). Self loops not offered.
    """
    require(type(edges) is list and len(edges) <= MAX_PATCHES, 'edge limit')
    require(all(type(e) in (tuple, list) and len(e) == 3 and
                all(text(v) for v in e) and e[1] != e[2] for e in edges),
            'invalid transfer or no-op')
    by_id = {e[0]: tuple(e) for e in edges}
    require(len(by_id) == len(edges), 'duplicate transfer identity')
    require(not balance(edges), 'unbalanced transfers')
    remaining = dict(sorted(by_id.items()))
    out = []
    while remaining:
        first = next(iter(remaining.values()))
        vertex = first[1]
        seen = {vertex: 0}
        path = []
        while True:
            # The initial residual graph is balanced; the chosen walk may
            # reuse edges in principle, but first repetition closes a cycle.
            edge = next((e for e in remaining.values() if e[1] == vertex), None)
            require(edge is not None, 'cycle construction failed')
            path.append(edge[0]); vertex = edge[2]
            if vertex in seen:
                ids = path[seen[vertex]:]
                # Rotate for deterministic output across source row order.
                k = ids.index(min(ids)); ids = ids[k:] + ids[:k]
                group = [by_id[i] for i in ids]
                require(len(set(ids)) == len(ids) and
                        len({e[1] for e in group}) == len(ids) and
                        all(group[i][2] == group[(i+1) % len(ids)][1]
                            for i in range(len(ids))), 'invalid cycle witness')
                for i in ids:
                    del remaining[i]
                out.append(ids)
                break
            seen[vertex] = len(path)
    return sorted(out)


def plan_batch(spec, records, intent, expected_intent_sha256):
    """Admit exact one-field legacy edits and final counts; never mutate records."""
    obj(intent, {'contract_sha256','snapshot_sha256','policy','patches'})
    require(type(expected_intent_sha256) is str and digest(intent) == expected_intent_sha256,
            'intent pin mismatch')
    c = Contract(spec)
    require(intent['contract_sha256'] == c.contract_sha256, 'storage contract mismatch')
    before = c.snapshot(records)
    require(intent['snapshot_sha256'] == digest(before), 'stale snapshot')
    policy = obj(intent['policy'], {'kind','field','counts'})
    require(policy['kind'] == 'EXACT_COUNTS' and text(policy['field']), 'unsupported count policy')
    field = policy['field']
    require(field in spec['fields'] and spec['fields'][field]['type'] == 'string' and
            not spec['fields'][field].get('optional') and not spec['fields'][field].get('nullable'),
            'count field must be required non-null string')
    old_fields = [k for k,v in spec['legacy_fields'].items() if v == field and k in spec['writable']]
    require(len(old_fields) == 1, 'count field not uniquely legacy-writable')
    old_field = old_fields[0]
    expected = obj(policy['counts'])
    require(0 < len(expected) <= 10000 and all(text(k) and type(v) is int and 0 <= v <= len(before)
                                             for k,v in expected.items()), 'invalid group counts')
    def counts(rows):
        actual = Counter(e['record'][field] for e in rows)
        require(set(actual) <= set(expected), 'unknown group in snapshot')
        return {k: actual[k] for k in sorted(expected)}
    require(counts(before) == expected, 'initial counts do not match policy')
    patches = intent['patches']
    require(type(patches) is list and 1 <= len(patches) <= MAX_PATCHES, 'invalid batch size')
    key = spec['key']; by_id = {e['record'][key]: e for e in before}
    current = dict(by_id); edges=[]; seen=set()
    for p in patches:
        obj(p, {'id','token','changes'})
        require(text(p['id']) and p['id'] in by_id, 'unknown patch identity')
        require(p['id'] not in seen, 'duplicate patch identity'); seen.add(p['id'])
        obj(p['changes'], {old_field})
        old = by_id[p['id']]
        new = c.patch(old,p['token'],p['changes'])
        a,b = old['record'][field],new['record'][field]
        require(a != b, 'no-op transfer')
        require(text(a) and text(b) and b in expected, 'unknown destination group')
        current[p['id']] = new
        edges.append((p['id'],a,b))
    after = c.snapshot(list(current.values()))
    require(counts(after) == expected, 'final counts do not match policy')
    cycles = cycle_partition(edges)
    require(sorted(i for cycle in cycles for i in cycle) == sorted(seen), 'cycle coverage mismatch')
    return {'status':'READY_FOR_ATOMIC_LOCAL_CHECK', 'authority':'NOT_GRANTED',
            'contract_sha256':c.contract_sha256,'intent_sha256':expected_intent_sha256,
            'before_sha256':digest(before),'after_sha256':digest(after),
            'after':after,'cycles':cycles,'changed_ids':sorted(seen),
            'counts':counts(after),
            'limits':'Declared complete local snapshot; exact counts only. Other invariants, authorization and atomic commit require separate checks.'}


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('bundle'); ap.add_argument('--intent-sha256', required=True)
    args=ap.parse_args(); p=Path(args.bundle)
    require(p.stat().st_size<=4_000_000,'input too large')
    d=strict_json(p.read_text(encoding='utf-8')); obj(d,{'spec','records','intent'})
    print(json.dumps(plan_batch(d['spec'],d['records'],d['intent'],args.intent_sha256),indent=2,sort_keys=True,ensure_ascii=False))


if __name__=='__main__':
    try: main()
    except (OSError,ValueError,TypeError,KeyError) as e:
        import sys
        print('invalid input: '+str(e),file=sys.stderr);sys.exit(2)
