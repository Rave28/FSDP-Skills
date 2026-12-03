#!/usr/bin/env python3
"""Compare declared dependency closures without accessing or executing a Skill."""
import argparse
from collections import deque
import hashlib
import json
from pathlib import Path
import re


def require(ok,msg):
    if not ok:raise ValueError(msg)


def sha(x):return isinstance(x,str) and re.fullmatch('[0-9a-f]{64}',x) is not None


def names(x):return isinstance(x,list) and len(x)<=256 and all(isinstance(y,str) and 0<len(y)<=512 and y.strip() for y in x) and len(x)==len(set(x))


def validate(snapshot):
    require(isinstance(snapshot,dict) and set(snapshot)=={'context_sha256','entrypoints','nodes'} and sha(snapshot['context_sha256']),'invalid snapshot')
    require(names(snapshot['entrypoints']) and snapshot['entrypoints'],'nonempty unique entrypoints required')
    nodes=snapshot['nodes'];require(isinstance(nodes,dict) and len(nodes)<=256 and names(list(nodes)),'invalid node map')
    for n,r in nodes.items():require(isinstance(r,dict) and set(r)=={'sha256','dependencies'} and sha(r['sha256']) and names(r['dependencies']),'invalid node '+n)


def reach(snapshot,roots):
    paths={};todo=deque((r,[r]) for r in sorted(roots))
    while todo:
        n,path=todo.popleft()
        if n in paths:continue
        paths[n]=path
        for d in sorted(snapshot['nodes'].get(n,{}).get('dependencies',[])):
            if d not in paths:todo.append((d,path+[d]))
    return paths


def binding(snapshot,node):
    paths=reach(snapshot,[node]);nodes=snapshot['nodes']
    if any(n not in nodes for n in paths):return None
    record={'context_sha256':snapshot['context_sha256'],'root':node,'closure':{n:{'sha256':nodes[n]['sha256'],'dependencies':sorted(nodes[n]['dependencies'])} for n in sorted(paths)}}
    return hashlib.sha256(json.dumps(record,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def closure_binding(snapshot,node):
    validate(snapshot);require(node in snapshot['nodes'],'unknown node');return binding(snapshot,node)


def analyze(model):
    require(isinstance(model,dict) and set(model)=={'old','new','prior_reviews'},'invalid fields')
    old,new=model['old'],model['new'];validate(old);validate(new);prior=model['prior_reviews'];require(isinstance(prior,dict) and set(prior)<=set(old['nodes']),'invalid prior review map')
    statuses={'NO_ISSUE_IN_INSPECTED_SCOPE','OBSERVED_HIGH_RISK','OBSERVED_REVIEW_REQUIRED','UNINSPECTED_DEPENDENCY'}
    for n,r in prior.items():require(isinstance(r,dict) and set(r)=={'binding','status','evidence_ref'} and (r['binding'] is None or sha(r['binding'])) and r['status'] in statuses and isinstance(r['evidence_ref'],str) and r['evidence_ref'].strip(),'invalid prior review '+n)
    a,b=old['nodes'],new['nodes'];oldreach=reach(old,old['entrypoints']);newreach=reach(new,new['entrypoints']);changed={n for n in set(a)|set(b) if n not in a or n not in b or a[n]['sha256']!=b[n]['sha256'] or set(a[n]['dependencies'])!=set(b[n]['dependencies'])}
    context_changed=old['context_sha256']!=new['context_sha256'];missing=sorted(set(newreach)-set(b));review=[];reusable=[];rows={};findings=[]
    for n,r in sorted(prior.items()):
        if r['status']!='NO_ISSUE_IN_INSPECTED_SCOPE':findings.append(n)
    for n in sorted(set(newreach)&set(b)):
        oldbind=binding(old,n) if n in a else None;newbind=binding(new,n);r=prior.get(n);valid_prior=bool(r and oldbind and r['binding']==oldbind and n in oldreach)
        can_reuse=bool(valid_prior and newbind==oldbind and r['status']=='NO_ISSUE_IN_INSPECTED_SCOPE')
        # Consider both dependency graphs, including removed edges and missing targets.
        ps=reach(new,[n]);ps_old=reach(old,[n]);paths=[p for k,p in list(ps.items())+list(ps_old.items()) if k in changed]
        rows[n]={'old_binding':oldbind,'new_binding':newbind,'valid_prior_binding':valid_prior,'entrypoint_path':newreach[n],'changed_dependency_path':min(paths,key=lambda p:(len(p),p)) if paths else None,'status':'REUSABLE_INSPECTION_EVIDENCE_ONLY' if can_reuse else 'REVIEW_REQUIRED'}
        (reusable if can_reuse else review).append(n)
    return {'status':'DECLARED_MANIFEST_DELTA','context_changed':context_changed,'changed_nodes':sorted(changed),'removed_reachable_nodes':sorted(set(oldreach)-set(newreach)),'missing_reachable_nodes':missing,'review_required':review,'reusable_inspection_evidence':reusable,'prior_findings_requiring_disposition':findings,'nodes':rows,'recommendation':'HOLD' if missing or findings else 'CONDITIONAL_REVIEW' if review else 'NO_NEW_BLOCKER_IN_DECLARED_DELTA','installation_authorized':False,'execution_performed':False,'scope':'Declared graph and context digest comparison only. No package opened, provenance authenticated, review truth validated, or approval transferred.'}


def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('input',type=Path);a=ap.parse_args()
    try:
        require(a.input.stat().st_size<=2000000,'input too large')
        def unique(pairs):
            d={}
            for k,v in pairs:require(k not in d,'duplicate key');d[k]=v
            return d
        print(json.dumps(analyze(json.loads(a.input.read_text(),object_pairs_hook=unique)),indent=2,sort_keys=True))
    except (ValueError,KeyError,TypeError,OSError) as e:print(json.dumps({'status':'INVALID_INPUT','reason':str(e)}));return 2
    return 0
if __name__=='__main__':raise SystemExit(main())
