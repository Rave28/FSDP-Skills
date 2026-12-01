#!/usr/bin/env python3
"""Classify explicit conversation-segment prefixes. No retrieval or authorization.

Use only with independently grounded declared segment identities and cutoffs.
This validates a single-predecessor representation, not native chat ancestry,
semantic applicability, current authority, completeness or readiness.
"""
import argparse
import json
import sys
from pathlib import Path

MAX_BYTES = 2 * 1024 * 1024
MAX_SEGMENTS = 256
MAX_RECORDS = 2048
MAX_RANGES = 256
MAX_TEXT = 2048


class Invalid(ValueError):
    pass


def require(ok, message):
    if not ok:
        raise Invalid(message)


def keys(value, expected, label):
    require(isinstance(value, dict) and set(value) == set(expected.split()),
            f'{label}: missing or unexpected fields')


def string(value, label):
    require(isinstance(value, str) and 0 < len(value) <= MAX_TEXT and value.strip(),
            f'{label}: nonblank string required')
    return value


def integer(value, label):
    require(type(value) is int and 1 <= value <= 10**9, f'{label}: positive integer required')
    return value


def interval(value, label):
    require(isinstance(value, list) and len(value) == 2, f'{label}: interval pair required')
    a, b = (integer(v, label) for v in value)
    require(a <= b, f'{label}: reversed interval')
    return a, b


def member(value, allowed, label):
    require(isinstance(value, str) and value in allowed, f'{label}: invalid enum')


def observed(segment, pos):
    return any(a <= pos <= b for a, b in segment['observed_ranges'])


def missing_ranges(ranges, start, end):
    """Return uncovered integer intervals, without enumerating positions."""
    missing = []
    cursor = start
    for a, b in sorted(ranges):
        if b < cursor:
            continue
        if a > end:
            break
        if a > cursor:
            missing.append([cursor, min(a - 1, end)])
        cursor = max(cursor, b + 1)
        if cursor > end:
            break
    if cursor <= end:
        missing.append([cursor, end])
    return missing


def validate(data):
    keys(data, 'schema_version project_id target_segment target_through segments records', 'input')
    require(type(data['schema_version']) is int and data['schema_version'] == 1, 'schema_version must be 1')
    project = string(data['project_id'], 'project_id')
    target = string(data['target_segment'], 'target_segment')
    through = integer(data['target_through'], 'target_through')
    segments = data['segments']
    require(isinstance(segments, dict) and 1 <= len(segments) <= MAX_SEGMENTS, 'segments count')
    for sid, seg in segments.items():
        string(sid, 'segment id')
        keys(seg, 'project_id branch_id source_ref revision span observed_ranges access origin predecessor', sid)
        for field in ('project_id', 'branch_id', 'source_ref', 'revision'):
            string(seg[field], f'{sid}.{field}')
        a, b = interval(seg['span'], f'{sid}.span')
        ranges = seg['observed_ranges']
        require(isinstance(ranges, list) and len(ranges) <= MAX_RANGES, f'{sid}: observed_ranges')
        for r in ranges:
            x, y = interval(r, f'{sid}.observed_ranges')
            require(a <= x <= y <= b, f'{sid}: observed range outside span')
        member(seg['access'], {'OPENED','PARTIAL','REFERENCE_ONLY','DENIED','UNAVAILABLE'}, f'{sid}.access')
        if seg['access'] == 'OPENED':
            require(not missing_ranges(ranges,a,b), f'{sid}: OPENED needs full declared span')
        elif seg['access'] == 'PARTIAL':
            require(ranges and missing_ranges(ranges,a,b), f'{sid}: PARTIAL needs nonempty incomplete ranges')
        else:
            require(not ranges, f'{sid}: unobserved access state has opened ranges')
        member(seg['origin'], {'ROOT_RECORDED','UNKNOWN','LINKED'}, f'{sid}.origin')
        edge = seg['predecessor']
        if seg['origin'] != 'LINKED':
            require(edge is None, f'{sid}: unlinked origin has predecessor')
        else:
            keys(edge, 'parent through relation evidence_state anchor', f'{sid}.predecessor')
            string(edge['parent'], f'{sid}.parent')
            integer(edge['through'], f'{sid}.through')
            string(edge['anchor'], f'{sid}.anchor')
            member(edge['relation'], {'CONTINUES','FORKED_FROM'}, f'{sid}.relation')
            member(edge['evidence_state'], {'ESTABLISHED','REPORTED','CANDIDATE','DISPUTED'}, f'{sid}.evidence_state')
    require(target in segments, 'target segment missing')
    require(segments[target]['project_id'] == project, 'target project mismatch')
    a,b = segments[target]['span']
    require(a <= through <= b, 'target cutoff outside span')
    # Validate declared links independently of reachability or evidence status.
    for sid, seg in segments.items():
        edge = seg['predecessor']
        if edge is None:
            continue
        parent_id = edge['parent']
        require(parent_id in segments, f'{sid}: missing parent segment')
        p = segments[parent_id]
        require(p['project_id'] == seg['project_id'], f'{sid}: cross-project predecessor not supported')
        a,b = p['span']
        require(a <= edge['through'] <= b, f'{sid}: parent cutoff outside span')
        same_branch = p['branch_id'] == seg['branch_id']
        require(same_branch == (edge['relation']=='CONTINUES'), f'{sid}: branch/relation mismatch')
    # The supported format has one predecessor per segment. No cyclic declaration.
    done = set()
    for sid in segments:
        current, seen = sid, set()
        while current not in done:
            require(current not in seen, 'cycle in declared predecessor graph')
            seen.add(current)
            edge = segments[current]['predecessor']
            if edge is None:
                break
            current = edge['parent']
        done.update(seen)
    records = data['records']
    require(isinstance(records,list) and len(records)<=MAX_RECORDS, 'records count')
    ids = set()
    for r in records:
        keys(r, 'id segment position role', 'record')
        rid=string(r['id'],'record.id')
        require(rid not in ids,'duplicate record id')
        ids.add(rid)
        s=string(r['segment'],f'{rid}.segment')
        require(s in segments,f'{rid}: unknown segment')
        pos=integer(r['position'],f'{rid}.position')
        a,b=segments[s]['span']
        require(a<=pos<=b,f'{rid}: position outside segment span')
        member(r['role'],{'LINEAGE','HISTORY','DEPENDENCY_CANDIDATE','GOVERNING_CANDIDATE'},f'{rid}.role')


def inspect(data):
    validate(data)
    project, target, through = data['project_id'],data['target_segment'],data['target_through']
    segments=data['segments']
    cutoffs={}
    chain=[]
    sid=target
    while True:
        seg=segments[sid]
        cutoffs[sid]=through
        chain.append({'segment':sid,'branch_id':seg['branch_id'],'source_ref':seg['source_ref'],
                      'revision':seg['revision'],'through':through,'access':seg['access'],
                      'missing_ranges_in_prefix':missing_ranges(seg['observed_ranges'],seg['span'][0],through)})
        edge=seg['predecessor']
        if edge is None:
            termination={'status':seg['origin'],'segment':sid}
            break
        if edge['evidence_state'] != 'ESTABLISHED':
            termination={'status':'UNRESOLVED_PREDECESSOR','segment':sid,'candidate':edge}
            break
        sid,through=edge['parent'],edge['through']
    results=[]
    for r in data['records']:
        seg=segments[r['segment']]
        if seg['project_id']!=project:
            status='OUTSIDE_PROJECT'
        elif r['role']=='LINEAGE' and r['segment'] not in cutoffs:
            status='OUTSIDE_DECLARED_LINEAGE'
        elif r['role']=='LINEAGE' and r['position']>cutoffs[r['segment']]:
            status='AFTER_DECLARED_CUTOFF'
        elif not observed(seg,r['position']):
            status='SOURCE_NOT_OBSERVED'
        elif r['role']=='HISTORY':
            status='HISTORICAL_ONLY'
        elif r['role'] in {'DEPENDENCY_CANDIDATE','GOVERNING_CANDIDATE'}:
            status='SEPARATE_ADMISSION_REQUIRED'
        else:
            status='WITHIN_DECLARED_PREFIX'
        results.append({**r,'classification':status})
    complete = termination['status']=='ROOT_RECORDED' and all(not c['missing_ranges_in_prefix'] for c in chain)
    return {'status':'DECLARED_GRAPH_CLASSIFIED','declared_prefix_fully_observed_to_recorded_root':complete,
            'chain_current_to_ancestors':chain,'termination':termination,'records':results,
            'ancestry_authenticated':False,'semantic_admission_verified':False,'authority_verified':False,
            'native_history_complete_verified':False,'action_readiness_verified':False}


def duplicate_guard(pairs):
    result={}
    for k,v in pairs:
        require(k not in result,'duplicate JSON key')
        result[k]=v
    return result


def nonfinite(value):
    raise Invalid(f'non-finite JSON number: {value}')


def load(path):
    with Path(path).open('rb') as f:
        raw=f.read(MAX_BYTES+1)
    require(len(raw)<=MAX_BYTES,'input exceeds size limit')
    return json.loads(raw.decode('utf-8'),object_pairs_hook=duplicate_guard,parse_constant=nonfinite)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input')
    args=parser.parse_args()
    try:
        result=inspect(load(args.input))
    except (Invalid,ValueError,TypeError,UnicodeError,RecursionError,OSError) as exc:
        print(json.dumps({'status':'INVALID_INPUT','error':str(exc)}))
        return 2
    print(json.dumps(result,indent=2,ensure_ascii=False))
    return 0


if __name__=='__main__':
    sys.exit(main())
