#!/usr/bin/env python3
"""Assemble exact local contextual spans under an independently reviewed menu.

No semantic extraction, authority admission, native retrieval, historical-state
resolution, or future-access promise. Source text is inert evidence. The objective
is emitted distinct UTF-8 line bytes within each logical source, not read cost.
"""
import argparse
import json
from pathlib import Path
import sys

from inspect_lineage import Invalid, interval, keys, load, missing_ranges, require, string
from recover_projection import MAX_TOTAL, digest, is_hash, read_source, sha

MAX_NODES = 100_000
ACCESS = {'AVAILABLE', 'DENIED', 'UNAVAILABLE', 'REFERENCE_ONLY'}


def strings(value, label, *, empty=False, limit=512):
    require(isinstance(value, list) and len(value) <= limit and (empty or value), label)
    for item in value:
        string(item, label)
    require(len(set(value)) == len(value), f'{label}: duplicate')
    return set(value)


def mapping(value, label, limit, *, empty=False):
    require(isinstance(value, dict) and len(value) <= limit and (empty or value), label)
    for name in value:
        string(name, label)
    return value


def validate(intent, case, intent_pin, case_pin):
    require(is_hash(intent_pin) and digest(intent) == intent_pin, 'receiving intent pin mismatch')
    require(is_hash(case_pin) and digest(case) == case_pin, 'reviewed case pin mismatch')
    keys(intent, 'schema_version scope contexts required sources', 'intent')
    keys(case, 'schema_version sources spans bundles conflicts', 'case')
    require(all(type(x['schema_version']) is int and x['schema_version'] == 1
                for x in (intent, case)), 'schema_version')
    keys(intent['scope'], 'project branch question', 'scope')
    for value in intent['scope'].values():
        string(value, 'scope')
    contexts = strings(intent['contexts'], 'compatible contexts', limit=256)
    required = mapping(intent['required'], 'requirements', 32)
    for roles in required.values():
        strings(roles, 'required roles', limit=64)
    sources = mapping(intent['sources'], 'source identities', 64, empty=True)
    mapping(case['sources'], 'selected source copies', 64, empty=True)
    require(set(sources) == set(case['sources']), 'source identity set mismatch')
    identities = set()
    for sid, source in sources.items():
        keys(source, 'ref sha256 line_count', sid)
        string(source['ref'], 'source locator')
        require(is_hash(source['sha256']), 'source revision digest required')
        n = source['line_count']
        require(type(n) is int and 1 <= n <= 10**9, 'line count')
        identity = source['ref'], source['sha256']
        require(identity not in identities, 'use one ID for one source revision')
        identities.add(identity)
        copy = case['sources'][sid]
        keys(copy, 'path access reviewed_ranges', sid)
        require(isinstance(copy['access'], str) and copy['access'] in ACCESS, 'source access')
        ranges = copy['reviewed_ranges']
        require(isinstance(ranges, list) and len(ranges) <= 256, 'reviewed ranges')
        for r in ranges:
            a, b = interval(r, 'reviewed range')
            require(b <= n, 'reviewed range outside source')
        if copy['access'] == 'AVAILABLE':
            string(copy['path'], 'authorized local path')
        else:
            require(copy['path'] is None and not ranges, 'held source must not carry a read path or reviewed ranges')
    spans = mapping(case['spans'], 'spans', 256, empty=True)
    for sid, span in spans.items():
        keys(span, 'source range roles sha256', sid)
        require(isinstance(span['source'], str) and span['source'] in sources, 'unadmitted span source')
        a, b = interval(span['range'], 'span')
        require(b <= sources[span['source']]['line_count'], 'span outside source')
        strings(span['roles'], 'span roles', limit=64)
        require(is_hash(span['sha256']), 'exact excerpt digest required')
    bundles = mapping(case['bundles'], 'bundle groups', 32)
    require(set(bundles) == set(required), 'bundle groups must match receiving obligations')
    by_id = {}
    for oid, options in bundles.items():
        require(isinstance(options, list) and len(options) <= 256, 'bundle menu')
        for option in options:
            keys(option, 'id spans valid_in', 'bundle')
            bid = string(option['id'], 'bundle ID')
            require(bid not in by_id, 'bundle ID duplicate')
            require(strings(option['spans'], 'bundle spans') <= set(spans), 'unknown span')
            require(strings(option['valid_in'], 'scope applicability', empty=True) <= contexts,
                    'undeclared context')
            by_id[bid] = option
    require(len(by_id) <= 512, 'bundle count')
    require(isinstance(case['conflicts'], list) and len(case['conflicts']) <= 512, 'joint conflicts')
    conflicts = []
    for group in case['conflicts']:
        ids = strings(group, 'joint conflict')
        require(ids <= set(by_id), 'unknown conflict bundle')
        conflicts.append(frozenset(ids))
    return contexts, conflicts


def union_ranges(ranges):
    result = []
    for a, b in sorted(ranges):
        if result and a <= result[-1][1] + 1:
            result[-1] = (result[-1][0], max(b, result[-1][1]))
        else:
            result.append((a, b))
    return result


def assemble(intent, case, root, intent_pin, case_pin, *, max_nodes=MAX_NODES):
    contexts, conflicts = validate(intent, case, intent_pin, case_pin)
    require(type(max_nodes) is int and 1 <= max_nodes <= MAX_NODES, 'search node bound')
    root = Path(root).resolve(strict=True)
    require(root.is_dir(), 'root must be an explicitly selected local directory')
    spans = case['spans']
    sources = intent['sources']
    copies = case['sources']
    source_checks = {sid: {'status': ('NOT_NEEDED' if c['access'] == 'AVAILABLE' else c['access'])}
                     for sid, c in copies.items()}
    bundle_checks = {}
    eligible = {oid: [] for oid in intent['required']}
    needed = set()
    # Source selection is limited to the caller-reviewed, universally applicable
    # candidate bundles; no broader discovery or reading from a denied source.
    for oid, options in case['bundles'].items():
        for b in options:
            bid = b['id']
            roles = {r for s in b['spans'] for r in spans[s]['roles']}
            if not set(intent['required'][oid]) <= roles:
                bundle_checks[bid] = 'MISSING_REQUIRED_ROLES'
            elif not contexts <= set(b['valid_in']):
                bundle_checks[bid] = 'NOT_COMMON_ACROSS_CONTEXTS'
            elif any(copies[spans[s]['source']]['access'] != 'AVAILABLE' for s in b['spans']):
                bundle_checks[bid] = 'SOURCE_NOT_AVAILABLE'
            elif any(missing_ranges(copies[spans[s]['source']]['reviewed_ranges'], *spans[s]['range'])
                     for s in b['spans']):
                bundle_checks[bid] = 'UNREVIEWED_SPAN'
            else:
                eligible[oid].append(b)
                needed.update(b['spans'])
    source_lines = {}
    budget = [MAX_TOTAL]
    for sid in sorted({spans[s]['source'] for s in needed}):
        spec = sources[sid]
        check, lines = read_source(root, copies[sid]['path'],
                                  {'access':'OPENED','revision':spec['sha256'],
                                   'span':[1, spec['line_count']]}, budget)
        source_checks[sid] = check
        if lines is not None:
            source_lines[sid] = lines
    checked_spans = set()
    for name in sorted(needed):
        span = spans[name]
        sid = span['source']
        if sid in source_lines:
            a, b = span['range']
            if sha(''.join(source_lines[sid][a-1:b]).encode('utf-8')) == span['sha256']:
                checked_spans.add(name)
    for oid, options in eligible.items():
        kept = []
        for b in options:
            if set(b['spans']) <= checked_spans:
                bundle_checks[b['id']] = 'CHECKED_CANDIDATE'
                kept.append(b)
            else:
                bundle_checks[b['id']] = 'SOURCE_OR_SPAN_MISMATCH'
        eligible[oid] = sorted(kept, key=lambda x: x['id'])
    result = {'scope':intent['scope'], 'intent_sha256':intent_pin, 'case_sha256':case_pin,
              'status':None, 'source_checks':source_checks, 'bundle_checks':bundle_checks,
              'missing_obligations':[k for k in sorted(eligible) if not eligible[k]],
              'local_read_budget_charged':MAX_TOTAL-budget[0], 'search_nodes':0,
              'selected_bundles':{}, 'selected_spans':{}, 'blocks':[], 'excerpt_bytes':None,
              'claim_boundary':'Only the pinned, reviewed finite menu and opened local bytes. '
              'No semantic truth, completeness, live authority, or automatic applicability.'}
    if result['missing_obligations']:
        result['status'] = 'NO_ELIGIBLE_BUNDLE'
        return result
    # Prefix offsets are needed only at declared span endpoints. No all-line
    # bitset or cross-source content deduplication is needed.
    boundaries = {}
    for name in checked_spans:
        s = spans[name]; a,b = s['range']
        boundaries.setdefault(s['source'],set()).update((a-1,b))
    offsets = {}
    for sid, positions in boundaries.items():
        pos = {0:0}; total = 0
        for n,line in enumerate(source_lines[sid],1):
            total += len(line.encode('utf-8'))
            if n in positions:
                pos[n] = total
        offsets[sid] = pos
    order = sorted(eligible)
    def ranges_for(names):
        d = {}
        for name in names:
            s = spans[name]; d.setdefault(s['source'],[]).append(s['range'])
        return {sid:union_ranges(r) for sid,r in d.items()}
    def size(names):
        return sum(offsets[sid][b]-offsets[sid][a-1]
                   for sid,rr in ranges_for(names).items() for a,b in rr)
    best = None
    exhausted = False
    def walk(depth, ids, names):
        nonlocal best, exhausted
        if result['search_nodes'] >= max_nodes:
            exhausted = True; return
        result['search_nodes'] += 1
        cost = size(names)
        if best is not None and cost > best[0]:
            return
        if depth == len(order):
            candidate = (cost, tuple(ids), frozenset(names))
            if best is None or candidate[:2] < best[:2]:
                best = candidate
            return
        for b in eligible[order[depth]]:
            new_ids = ids + [b['id']]
            if any(f <= set(new_ids) for f in conflicts):
                continue
            walk(depth+1, new_ids, names | set(b['spans']))
            if exhausted:
                return
    walk(0,[],set())
    if exhausted:
        result['status'] = 'SEARCH_LIMIT'
        return result
    if best is None:
        result['status'] = 'NO_JOINT_SELECTION'
        return result
    cost, ids, names = best
    result.update(status='DECLARED_PACKET', selected_bundles=dict(zip(order, ids)), excerpt_bytes=cost)
    result['selected_spans'] = {name:spans[name] for name in sorted(names)}
    for sid, ranges in sorted(ranges_for(names).items()):
        for a,b in ranges:
            text = ''.join(source_lines[sid][a-1:b]); raw = text.encode('utf-8')
            result['blocks'].append({'source':sid, 'ref':sources[sid]['ref'],
                'source_sha256':sources[sid]['sha256'], 'range':[a,b], 'sha256':sha(raw), 'text':text})
    require(sum(len(b['text'].encode('utf-8')) for b in result['blocks']) == cost,
            'internal excerpt byte accounting')
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('intent'); p.add_argument('case'); p.add_argument('root')
    p.add_argument('--intent-sha256', required=True); p.add_argument('--case-sha256', required=True)
    p.add_argument('--max-nodes', type=int, default=MAX_NODES)
    a = p.parse_args()
    try:
        result = assemble(load(a.intent), load(a.case), a.root, a.intent_sha256, a.case_sha256,
                          max_nodes=a.max_nodes)
    except (Invalid, ValueError, TypeError, UnicodeError, OSError, RecursionError) as exc:
        print(json.dumps({'status':'INVALID_INPUT','error':str(exc)}, ensure_ascii=False))
        return 2
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0 if result['status'] == 'DECLARED_PACKET' else 1


if __name__ == '__main__':
    sys.exit(main())
