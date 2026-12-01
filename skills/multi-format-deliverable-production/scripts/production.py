#!/usr/bin/env python3
"""Declared semantic dependencies and revision-bound handoff observations.
No artifact authoring, inference, authentication, or semantic extraction.
"""
import hashlib
import json
import re
import sys
from pathlib import Path

LIMIT = 4_000_000
MAX_NODES = 500
MAX_ANCHORS = 2000
HEX = re.compile(r'[0-9a-f]{64}\Z')
ID = re.compile(r'[A-Za-z0-9][A-Za-z0-9_.-]{0,127}\Z')


def need(ok, message):
    if not ok:
        raise ValueError(message)


def digest(value):
    # A canonical digest of the supplied JSON value, not an actual file digest.
    return hashlib.sha256(json.dumps(value,ensure_ascii=False,sort_keys=True,
                       separators=(',',':'),allow_nan=False).encode('utf-8')).hexdigest()


def valid_id(x): return isinstance(x,str) and ID.fullmatch(x) is not None

def valid_hash(x): return isinstance(x,str) and HEX.fullmatch(x) is not None

def text(x): return isinstance(x,str) and bool(x.strip()) and len(x)<=4096


def unique_ids(xs, label):
    need(isinstance(xs,list) and all(valid_id(x) for x in xs),f'invalid {label}')
    need(len(set(xs))==len(xs),f'duplicate {label}')
    return set(xs)


def check_anchors(anchors):
    need(isinstance(anchors,dict) and 0<len(anchors)<=MAX_ANCHORS,'invalid anchor map')
    for k,v in anchors.items():
        need(valid_id(k) and isinstance(v,dict) and 'value' in v and text(v.get('state')),
             'anchor requires ID, value and state')
        digest(v) # reject non-JSON and nonfinite values


def validate(contract):
    need(isinstance(contract,dict) and set(contract)=={'anchors','nodes'},'expected anchors and nodes')
    anchors=contract['anchors']; check_anchors(anchors)
    ns=contract['nodes']; need(isinstance(ns,list) and 0<len(ns)<=MAX_NODES,'invalid node list')
    nodes={}
    for n in ns:
        need(isinstance(n,dict) and set(n)=={'id','format','reads','shows','parents','required'},'invalid node fields')
        k=n['id']; need(valid_id(k) and k not in nodes,'duplicate or invalid node ID')
        need(text(n['format']) and type(n['required']) is bool,'invalid format/required')
        reads=unique_ids(n['reads'],'reads'); shows=unique_ids(n['shows'],'shows'); unique_ids(n['parents'],'parents')
        need(reads<=anchors.keys() and shows<=reads,'shown anchors must be declared inputs; unknown anchor')
        nodes[k]=n
    for n in ns: need(set(n['parents'])<=nodes.keys(),'unknown parent')
    ordered=[]; pending=dict(nodes)
    while pending:
        ready=sorted(k for k,n in pending.items() if all(p in ordered for p in n['parents']))
        need(bool(ready),'cyclic dependency')
        for k in ready: ordered.append(k); del pending[k]
    return nodes,ordered


def plan(contract,new_anchors):
    nodes,order=validate(contract); check_anchors(new_anchors)
    old=contract['anchors']
    need(set(old)==set(new_anchors),'anchor universe changed; revise production contract explicitly')
    changes=sorted(k for k in old if digest(old[k])!=digest(new_anchors[k]))
    dirty={}
    for k in order:
        n=nodes[k]; direct=sorted(set(n['reads'])&set(changes)); parents=[p for p in n['parents'] if p in dirty]
        if direct or parents: dirty[k]={'anchors_changed':direct,'parents_affected':parents}
    return {'status':'REBUILD_OR_REVALIDATE_PLAN','changed_anchors':changes,
            'affected':[k for k in order if k in dirty], 'retained':[k for k in order if k not in dirty],
            'reasons':dirty,'limits':'Only declared dependencies. A retained node needs its ordinary format QA; an affected node may be retained after justified revalidation. No file reads or execution.'}


def audit(contract,receipts):
    nodes,order=validate(contract); anchors=contract['anchors']
    need(isinstance(receipts,dict) and set(receipts)<=nodes.keys(),'invalid or unknown receipt IDs')
    result={}
    for k in order:
        n=nodes[k]; r=receipts.get(k)
        issues=[]; status='MATCH'
        blocked=[p for p in n['parents'] if result[p]['status']!='MATCH']
        if blocked:
            status='BLOCKED_BY_PARENT'; issues=blocked
        elif r is None:
            status='NOT_OBSERVED'; issues=['receipt missing']
        elif not isinstance(r,dict) or set(r)!={'sha256','inputs','parents','observations'} or not valid_hash(r.get('sha256')) or not all(isinstance(r.get(x),dict) for x in ('inputs','parents','observations')):
            status='UNRESOLVED'; issues=['missing or malformed receipt fields']
        else:
            expected_inputs={a:digest(anchors[a]) for a in n['reads']}
            expected_parents={p:receipts[p]['sha256'] for p in n['parents']}
            if r['inputs']!=expected_inputs or r['parents']!=expected_parents:
                status='STALE_INPUT'; issues=['input-anchor or parent digest map does not match current contract']
            else:
                obs=r['observations']; missing=[]; conflicts=[]
                # Extra observations are deliberately not covered; report, never silently claim review.
                extra=sorted(set(obs)-set(n['shows']))
                for a in n['shows']:
                    o=obs.get(a)
                    if not isinstance(o,dict) or set(o)!={'value','locator'} or not text(o.get('locator')): missing.append(a)
                    elif digest(o['value'])!=digest(anchors[a]): conflicts.append(a)
                if conflicts: status='SEMANTIC_CONFLICT'; issues+=['conflict:'+a for a in conflicts]
                elif missing: status='UNRESOLVED'
                issues+=['unobserved:'+a for a in missing]
                issues+=['outside declared observation scope:'+a for a in extra]
        result[k]={'status':status,'required':n['required'],'issues':issues}
    required=[k for k in order if nodes[k]['required']]
    return {'status':'DECLARED_HANDOFFS_MATCH' if all(result[k]['status']=='MATCH' for k in required) else 'UNRESOLVED',
            'nodes':result,'required':required,
            'limits':'Checks supplied normalized observations and dependency receipts only. Does not read artifacts, prove extraction accuracy, inspect rendered layouts, verify source truth, authenticate remote actions, or establish human interpretation.'}


def no_dups(items):
    out={}
    for k,v in items:
        need(k not in out,'duplicate JSON key'); out[k]=v
    return out


def read_json(path):
    with Path(path).open('rb') as f: raw=f.read(LIMIT+1)
    need(len(raw)<=LIMIT,'input too large')
    def reject(x): raise ValueError('nonfinite constant')
    return json.loads(raw,object_pairs_hook=no_dups,parse_constant=reject)


def main():
    try:
        need(len(sys.argv)==4 and sys.argv[1] in ('plan','audit'),'usage: production.py plan|audit CONTRACT.json SECOND.json')
        c=read_json(sys.argv[2]); other=read_json(sys.argv[3]); result=(plan if sys.argv[1]=='plan' else audit)(c,other)
        print(json.dumps(result,ensure_ascii=False,indent=2)); return 0
    except (OSError,ValueError,TypeError,RecursionError) as e:
        print(json.dumps({'status':'INVALID_INPUT','reason':str(e)})); return 2
if __name__=='__main__': sys.exit(main())
