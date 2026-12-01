#!/usr/bin/env python3
"""Read-only, locally deterministic portfolio dependency impact map.

This tool does NOT authenticate event evidence, install or edit Skills,
change user settings, or run live agents. It produces review suggestions only.
"""
import argparse
import json
from collections import deque
from pathlib import Path

EVENT_STATUSES = {
    'source_updated': 'REVIEW_REFERENCE',
    'owner_decision': 'REVIEW_REFERENCE',
    'routing_failure': 'RETEST_ROUTE',
    'negative_transfer': 'RETEST_ROUTE',
    'tool_changed': 'REVIEW_REFERENCE',
    'capability_changed': 'PROPOSE_REVISION',
}


def map_impact(registry, event):
    caps=registry.get('capabilities')
    if not isinstance(caps,list):
        raise ValueError('registry.capabilities must be an array')
    by_id={}
    for c in caps:
        if not isinstance(c,dict):
            raise ValueError('capability entry must be an object')
        cid=c.get('id')
        if not isinstance(cid,str) or not cid.strip() or cid in by_id:
            raise ValueError('capability ids must be unique nonblank strings')
        owner=c.get('owner')
        dependencies=c.get('consumes',[])
        if not isinstance(owner,str) or not owner.strip() or not isinstance(dependencies,list) or not all(isinstance(x,str) for x in dependencies):
            raise ValueError('owner must be a string and consumes must be a list of ids')
        by_id[cid]=c
    etype=event.get('event_type')
    if etype not in EVENT_STATUSES:
        raise ValueError('unknown event_type; no action is inferred')
    targets=event.get('affected')
    if not isinstance(targets,list) or not all(isinstance(t,str) for t in targets):
        raise ValueError('event.affected must be a list of ids')
    graph={k:[] for k in by_id}
    missing_edges=[]
    for cid,c in by_id.items():
        for upstream in c.get('consumes',[]):
            if upstream in by_id:
                graph[upstream].append(cid)
            else:
                missing_edges.append({'consumer':cid,'missing_upstream':upstream})
    for row in graph.values():row.sort()
    known=sorted(set(t for t in targets if t in by_id))
    unknown=sorted(set(t for t in targets if t not in by_id))
    reach={}
    for root in known:
        seen=set()
        todo=deque([(root,0)])
        while todo:
            cid,depth=todo.popleft()
            if cid in seen:
                continue
            seen.add(cid)
            item=reach.setdefault(cid,{'depth':depth,'roots':set()})
            item['depth']=min(item['depth'],depth)
            item['roots'].add(root)
            todo.extend((dep,depth+1) for dep in graph[cid] if dep not in seen)
    impacted=[]
    for cid in sorted(reach,key=lambda k:(reach[k]['depth'],k)):
        depth=reach[cid]['depth']
        impacted.append({'id':cid,'owner':by_id[cid]['owner'],
            'status':EVENT_STATUSES[etype] if depth==0 else 'DEPENDENCY_REVIEW',
            'depth':depth,'affected_by':sorted(reach[cid]['roots'])})
    return {'event_type':etype,'source_claim':event.get('source',''),
            'impacted':impacted,'unknown_targets':unknown,
            'unknown_dependencies':sorted(missing_edges,key=lambda r:(r['consumer'],r['missing_upstream'])),
            'applied_changes':False,'authority':'ADVISORY_ONLY',
            'coverage_limit':'Only the declared registry graph and event; source truth unverified'}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--registry',required=True)
    p.add_argument('--event',required=True)
    args=p.parse_args()
    registry=json.loads(Path(args.registry).read_text(encoding='utf-8'))
    event=json.loads(Path(args.event).read_text(encoding='utf-8'))
    result=map_impact(registry,event)
    print(json.dumps(result,ensure_ascii=False,indent=2))

if __name__=='__main__':main()
