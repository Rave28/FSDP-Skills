#!/usr/bin/env python3
"""Recover declared full-slot writes over a source-bound, partial lineage.

Only explicitly selected local text copies. Not natural-language extraction,
authority adjudication, native ancestry authentication, or a task dispatcher.
"""
import argparse
import copy
import hashlib
import json
import re
import stat
import sys
from pathlib import Path

from inspect_lineage import Invalid, inspect, keys, require, string, interval, load, missing_ranges
from recover_context import split_lines

MAX_SOURCE = 2 * 1024 * 1024
MAX_TOTAL = 24 * 1024 * 1024
KINDS = {'BRANCH', 'GOVERNING', 'DEPENDENCY'}
ROLES = {'BRANCH':'LINEAGE', 'GOVERNING':'GOVERNING_CANDIDATE', 'DEPENDENCY':'DEPENDENCY_CANDIDATE'}
EVIDENCE = {'OWNER_DIRECTION_COPY','SOURCE_REPORTED','ASSISTANT_REPORTED','LOCAL_CHECKED','MANUALLY_PROJECTED','SYNTHETIC'}


def digest(obj):
    return hashlib.sha256(json.dumps(obj,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode('utf-8')).hexdigest()


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def is_hash(v):
    return isinstance(v,str) and re.fullmatch(r'[0-9a-f]{64}',v) is not None


def event_binding(record, segment, event):
    # Include full semantic annotation, exact source identity, position and scope.
    # An independently selected admission must not be replaceable by same ID.
    return digest({'record':record,'source':{k:segment[k] for k in ('project_id','branch_id','source_ref','revision')},'event':event})


def validate(intent,case,intent_pin,case_pin):
    require(is_hash(intent_pin) and digest(intent)==intent_pin,'independent intent digest mismatch')
    require(is_hash(case_pin) and digest(case)==case_pin,'independent case digest mismatch')
    keys(intent,'schema_version project_id branch_id target_segment target_through goal_revision slots admissions','intent')
    keys(case,'schema_version lineage source_paths annotations_complete_for_declared_slots events','case')
    require(type(intent['schema_version']) is int and intent['schema_version']==1,'intent schema_version')
    require(type(case['schema_version']) is int and case['schema_version']==1,'case schema_version')
    require(case['annotations_complete_for_declared_slots'] is True,'require explicit bounded annotation completeness declaration')
    for k in ('project_id','branch_id','target_segment','goal_revision'):string(intent[k],k)
    slots=intent['slots'];admissions=intent['admissions']
    require(isinstance(slots,dict) and 0<len(slots)<=256,'slots count')
    for k,v in slots.items():
        string(k,'slot id');require(isinstance(v,str) and v in KINDS,'slot kind')
    require(isinstance(admissions,dict) and set(admissions)<=set(slots),'invalid admission slots')
    for k,v in admissions.items():require(slots[k]!='BRANCH' and is_hash(v),'invalid separate admission')
    lineage=case['lineage']; declared=inspect(lineage)
    require(type(intent['target_through']) is int,'intent target_through')
    require(all(intent[k]==lineage[k] for k in ('project_id','target_segment','target_through')),'receiving target mismatch')
    segments=lineage['segments'];require(segments[lineage['target_segment']]['branch_id']==intent['branch_id'],'receiving branch mismatch')
    paths=case['source_paths'];events=case['events'];records={r['id']:r for r in lineage['records']}
    require(isinstance(paths,dict) and set(paths)<=set(segments),'unknown source path segment')
    for k,v in paths.items():string(v,'selected relative source path')
    require(isinstance(events,dict) and set(events)==set(records),'events must match declared record ids')
    for sid,seg in segments.items():
        require(seg['span'][0]==1,'local source coordinate must be LF line 1..N')
        if seg['access'] in {'OPENED','PARTIAL'}:require(is_hash(seg['revision']),'observed source requires exact sha256 revision')
    for rid,e in events.items():
        keys(e,'slot mode value span excerpt_sha256 evidence requires',rid)
        require(isinstance(e['slot'],str) and e['slot'] in slots,'unknown slot')
        require(e['mode'] in ('SET','WITHDRAW'),'full SET or WITHDRAW only')
        require(e['mode']!='WITHDRAW' or e['value'] is None,'withdraw must carry null')
        start,end=interval(e['span'],'event span');r=records[rid];seg=segments[r['segment']]
        require(seg['span'][0]<=start<=end==r['position']<=seg['span'][1],'event span must end at record position')
        require(is_hash(e['excerpt_sha256']),'excerpt digest required')
        require(isinstance(e['evidence'],str) and e['evidence'] in EVIDENCE,'unknown evidence label')
        deps=e['requires'];require(isinstance(deps,dict) and set(deps)<=set(slots),'unknown dependency slot')
        for dep,wanted in deps.items():
            require(isinstance(wanted,str) and wanted in events and events[wanted]['slot']==dep,'dependency must point to exact declared event in required slot')
        require(e['mode']!='WITHDRAW' or not deps,'withdraw has no support dependency')
    return declared,records


def read_source(root,rel,segment,budget):
    """Read trusted, explicitly selected local copies; no paths from source text."""
    if segment['access'] not in {'OPENED','PARTIAL'}:
        return {'status':segment['access']},None
    if rel is None:return {'status':'MISSING'},None
    p=Path(rel)
    if p.is_absolute() or '\\' in rel or ':' in rel or any(x in ('','.','..') for x in rel.split('/')):
        return {'status':'REJECTED_PATH'},None
    try:
        current=root
        for part in p.parts:
            current=current/part
            if current.is_symlink():return {'status':'REJECTED_PATH'},None
        p=current.resolve(strict=True)
        if not p.is_relative_to(root) or not stat.S_ISREG(p.stat().st_mode):return {'status':'REJECTED_PATH'},None
        size=p.stat().st_size
        if size>MAX_SOURCE or size+1>budget[0]:return {'status':'LIMIT'},None
        budget[0]-=size+1
        with p.open('rb') as f:raw=f.read(size+1)
        actual=sha(raw)
        if len(raw)!=size or actual!=segment['revision']:
            return {'status':'IDENTITY_MISMATCH','observed_sha256':actual},None
        if b'\x00' in raw:return {'status':'INVALID_TEXT','observed_sha256':actual},None
        lines=split_lines(raw.decode('utf-8-sig'))
        if len(lines)!=segment['span'][1]:return {'status':'SPAN_MISMATCH','observed_sha256':actual},None
        return {'status':'MATCH','observed_sha256':actual,'line_count':len(lines)},lines
    except FileNotFoundError:return {'status':'MISSING'},None
    except PermissionError:return {'status':'DENIED'},None
    except UnicodeError:return {'status':'INVALID_TEXT'},None
    except (OSError,RuntimeError,ValueError):return {'status':'READ_ERROR'},None


def recover(intent,case,root,intent_pin,case_pin):
    declared,records=validate(intent,case,intent_pin,case_pin)
    root=Path(root).resolve(strict=True);require(root.is_dir(),'root must be selected local directory')
    slots=intent['slots'];events=case['events'];lineage=case['lineage'];segments=lineage['segments']
    chain=list(reversed(declared['chain_current_to_ancestors']))
    chain_rank={x['segment']:i for i,x in enumerate(chain)}
    classification={r['id']:r['classification'] for r in declared['records']}
    binds={rid:event_binding(r,segments[r['segment']],events[rid]) for rid,r in records.items()}
    chosen={s:rid for s,pin in intent['admissions'].items() for rid in records
            if binds[rid]==pin and events[rid]['slot']==s and records[rid]['role']==ROLES[slots[s]]}
    # Never use a separately admitted source as ancestry. Never open an excluded
    # sibling or post-fork-only segment unless separately selected and observed.
    needed=set(chain_rank)|{records[rid]['segment'] for rid in chosen.values()
                           if classification[rid]=='SEPARATE_ADMISSION_REQUIRED'}
    source_checks={};source_lines={};budget=[MAX_TOTAL]
    for sid in sorted(needed):
        check,lines=read_source(root,case['source_paths'].get(sid),segments[sid],budget)
        source_checks[sid]=check
        if lines is not None:source_lines[sid]=lines
    rows={}
    for rid,r in records.items():
        e=events[rid];sid=r['segment'];kind=slots[e['slot']]
        row={'slot':e['slot'],'segment':sid,'position':r['position'],'classification':classification[rid],'event_sha256':binds[rid],'admission':'NOT_ACTIVE'}
        if r['role']!=ROLES[kind]:
            row['admission']='ROLE_MISMATCH'
        else:
            candidate=(kind=='BRANCH' and classification[rid]=='WITHIN_DECLARED_PREFIX') or (kind!='BRANCH' and chosen.get(e['slot'])==rid and classification[rid]=='SEPARATE_ADMISSION_REQUIRED')
            if candidate:
                start,end=e['span'];seg=segments[sid]
                limit=chain[chain_rank[sid]]['through'] if kind=='BRANCH' else seg['span'][1]
                if sid not in source_lines or end>limit or missing_ranges(seg['observed_ranges'],start,end):
                    row['admission']='SOURCE_REVIEW'
                else:
                    text=''.join(source_lines[sid][start-1:end])
                    if sha(text.encode('utf-8'))!=e['excerpt_sha256']:
                        row['admission']='SOURCE_REVIEW'
                    else:
                        row.update(admission='EXACT_SOURCE_SPAN',source_ref=seg['source_ref'],source_sha256=seg['revision'],span=e['span'],excerpt_sha256=e['excerpt_sha256'],excerpt=text,mode=e['mode'],value=e['value'],declared_evidence=e['evidence'],requires=e['requires'])
        rows[rid]=row
    # Replay only the established prefix in ancestor-to-child order, processing
    # gaps conservatively. A full later write can restore its own slot.
    branch=sorted(s for s,v in slots.items() if v=='BRANCH')
    current={s:{'status':'UNOBSERVED','record_id':None,'last_verified_record':None} for s in slots}
    def mark(s,status,detail,record=None):
        cur=current[s];current[s]={'status':status,'record_id':record,'last_verified_record':cur['last_verified_record'],'detail':detail}
    def write(s,rid):
        if rows[rid]['admission']!='EXACT_SOURCE_SPAN':mark(s,'SOURCE_REVIEW',{'record':rid},rid);return
        e=events[rid]
        current[s]={'status':'WITHDRAWN' if e['mode']=='WITHDRAW' else 'RECOVERED','record_id':rid,'last_verified_record':rid}
    gaps=[]
    for item in chain:
        sid=item['segment'];seg=segments[sid];through=item['through']
        ranges=seg['observed_ranges'] if sid in source_lines else []
        spans=missing_ranges(ranges,1,through)
        timeline=[(a,0,b) for a,b in spans]
        groups={}
        for rid,r in records.items():
            if r['segment']==sid and r['position']<=through and r['role']=='LINEAGE' and slots[events[rid]['slot']]=='BRANCH' and classification[rid] in {'WITHIN_DECLARED_PREFIX','SOURCE_NOT_OBSERVED'}:
                if any(a<=r['position']<=b for a,b in spans):continue
                groups.setdefault(r['position'],{}).setdefault(events[rid]['slot'],[]).append(rid)
        timeline.extend((pos,1,g) for pos,g in groups.items())
        for pos,kind,data in sorted(timeline,key=lambda x:(x[0],x[1])):
            if kind==0:
                gap={'segment':sid,'range':[pos,data],'possible_affected_slots':branch}
                gaps.append(gap)
                for s in branch:mark(s,'GAP',gap)
            else:
                for s,rids in sorted(data.items()):
                    if len(rids)!=1:mark(s,'CONFLICT',{'records':sorted(rids)})
                    else:write(s,rids[0])
    for s,kind in slots.items():
        if kind=='BRANCH':continue
        rid=chosen.get(s)
        if s not in intent['admissions']:mark(s,'NO_ADMISSION',{'role':kind})
        elif rid is None:mark(s,'ADMISSION_MISMATCH',{'expected_event_sha256':intent['admissions'][s]})
        else:write(s,rid)
    # Check current applicability dependencies as exact records, not just equal
    # values. A branch-derived write cannot cite a later branch record as its basis.
    # Fixed-point invalidation is monotone; cycles of otherwise supported rows
    # are separately marked rather than letting circular support pass.
    active={s for s,c in current.items() if c['status']=='RECOVERED'}
    def position(rid):
        r=records[rid];return (chain_rank[r['segment']],r['position'])
    for s in sorted(active):
        rid=current[s]['record_id'];e=events[rid]
        for d,wanted in sorted(e['requires'].items()):
            if slots[s]==slots[d]=='BRANCH' and records[wanted]['segment'] in chain_rank and position(wanted)>position(rid):
                mark(s,'DEPENDENCY_ORDER_UNRESOLVED',{'slot':d,'required_record':wanted},rid);break
    # Detect cycles in the graph of current matching records only.
    active={s for s,c in current.items() if c['status']=='RECOVERED'}
    graph={s:{d for d,wanted in events[current[s]['record_id']]['requires'].items() if d in active and current[d]['record_id']==wanted} for s in active}
    def reaches(origin):
        pending=list(graph[origin]);seen=set()
        while pending:
            d=pending.pop()
            if d==origin:return True
            if d not in seen:seen.add(d);pending.extend(graph[d])
        return False
    for s in sorted(graph):
        if reaches(s):mark(s,'DEPENDENCY_CYCLE',{'slot':s},current[s]['record_id'])
    changed=True
    while changed:
        changed=False
        for s,c in sorted(current.items()):
            if c['status']!='RECOVERED':continue
            for d,wanted in sorted(events[c['record_id']]['requires'].items()):
                other=current[d]
                if other['status']!='RECOVERED':
                    mark(s,'DEPENDENCY_UNRESOLVED',{'slot':d,'required_record':wanted,'observed_status':other['status']},c['record_id']);changed=True;break
                if other['record_id']!=wanted:
                    mark(s,'DEPENDENCY_CHANGED',{'slot':d,'required_record':wanted,'current_record':other['record_id']},c['record_id']);changed=True;break
    for s,c in current.items():
        if c['status']=='RECOVERED':
            row=rows[c['record_id']]
            c.update(value=row['value'],event_sha256=row['event_sha256'],source_sha256=row['source_sha256'],declared_evidence=row['declared_evidence'])
    return {'schema_version':1,'status':'DECLARED_PROJECTION_RECOVERED_OR_SCOPED_GAPS','intent_sha256':intent_pin,'case_sha256':case_pin,'scope':{k:intent[k] for k in ('project_id','branch_id','target_segment','target_through','goal_revision')},'source_checks':source_checks,'declared_lineage':declared,'effective_prefix_fully_observed_to_recorded_root':declared['termination']['status']=='ROOT_RECORDED' and not gaps,'gaps':gaps,'records':rows,'slots':current,'unresolved_slots':sorted(s for s,c in current.items() if c['status'] not in {'RECOVERED','WITHDRAWN'}),'annotation_completeness_verified':False,'semantic_admission_verified':False,'ancestry_authenticated':False,'native_history_complete_verified':False,'authority_verified':False,'action_authorized':False}


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('intent');p.add_argument('case');p.add_argument('--root',required=True);p.add_argument('--intent-sha256',required=True);p.add_argument('--case-sha256',required=True);a=p.parse_args()
    try:r=recover(load(a.intent),load(a.case),a.root,a.intent_sha256,a.case_sha256)
    except (ValueError,TypeError,KeyError,OSError,UnicodeError,RecursionError) as exc:
        print(json.dumps({'status':'INVALID_INPUT','error':str(exc)},ensure_ascii=False));return 2
    print(json.dumps(r,ensure_ascii=False,indent=2,sort_keys=True));return 0

if __name__=='__main__':sys.exit(main())
