#!/usr/bin/env python3
"""Least convex module and typed interface in a reviewed finite dependency DAG.
Structural proposal only; no automatic proof extraction, code rewrite or authority.
"""
import argparse
from collections import defaultdict, deque
import hashlib
import json
from pathlib import Path
from proof_roles import ident, ids
from merge_diagnostics import evidence_dependencies


def require(ok, message):
    if not ok:
        raise ValueError(message)


def fields(x, names):
    require(isinstance(x, dict) and set(x) == set(names.split()), 'unexpected or missing fields')


def walk(graph, starts):
    """Multi-source reachability, with a predecessor for a path witness."""
    parent = {x: None for x in sorted(starts)}
    todo = deque(parent)
    while todo:
        u = todo.popleft()
        for v in sorted(graph[u]):
            if v not in parent:
                parent[v] = u
                todo.append(v)
    return parent


def path(parent, x):
    out = [x]
    while parent[out[-1]] is not None:
        out.append(parent[out[-1]])
    return out


def extract(doc):
    fields(doc, 'schema_version scope nodes seeds barriers target_ports admitted_assumptions')
    require(type(doc['schema_version']) is int and doc['schema_version']==1, 'schema version')
    fields(doc['scope'], 'project branch question')
    for value in doc['scope'].values(): ident(value)
    require(isinstance(doc['nodes'], list) and 1 <= len(doc['nodes']) <= 256, 'bounded nonempty nodes')
    ns = {}
    for n in doc['nodes']:
        fields(n, 'id role provides assumptions depends source')
        i = ident(n['id']); ident(n['role'])
        require(i not in ns and bool(ids(n['provides'])), 'duplicate node or empty properties')
        ids(n['assumptions']); require(isinstance(n['depends'], list), 'invalid dependencies')
        s = n['source']; fields(s, 'id revision locator evidence_unit access')
        for k in ('id', 'revision', 'locator'): ident(s[k])
        if s['evidence_unit'] is not None: ident(s['evidence_unit'])
        require(s['access'] in ('inspected','derived','reported','hypothesis','unknown'), 'invalid access')
        ns[i] = n
    require(sum(len(n['depends']) for n in ns.values()) <= 4096, 'edge bound')
    edges = set(); f = {i:set() for i in ns}; rev = {i:set() for i in ns}
    for i,n in ns.items():
        for e in n['depends']:
            fields(e,'node property'); j,p=ident(e['node']),ident(e['property'])
            require(j in ns and p in ns[j]['provides'] and (i,j,p) not in edges, 'invalid or duplicate property edge')
            edges.add((i,j,p)); f[i].add(j); rev[j].add(i)
    # Topological check of the whole reviewed graph, not just the chosen roots.
    remaining = {i:len(f[i]) for i in ns}; todo = deque(i for i in ns if remaining[i]==0); count=0
    while todo:
        i=todo.popleft(); count+=1
        for j in rev[i]:
            remaining[j]-=1
            if remaining[j]==0:todo.append(j)
    require(count==len(ns), 'declared graph must be acyclic')
    seeds,barriers,admitted=ids(doc['seeds']),ids(doc['barriers']),ids(doc['admitted_assumptions'])
    require(bool(seeds) and (seeds|barriers)<=set(ns), 'invalid seed or barrier')
    require(isinstance(doc['target_ports'],list) and 1<=len(doc['target_ports'])<=4096,'nonempty bounded target ports')
    targets=set()
    for t in doc['target_ports']:
        fields(t,'node property'); i,p=ident(t['node']),ident(t['property'])
        require(i in ns and p in ns[i]['provides'] and (i,p) not in targets,'invalid or duplicate target port')
        targets.add((i,p))
    require(seeds<=set(walk(f,{i for i,p in targets})), 'seed outside requested target closure')
    # With edges consumer -> provider, a convex region contains every node
    # on every directed path between its members. Intersection of the two
    # reachability sets is the least such region containing the seeds.
    forward=walk(f,seeds); backward=walk(rev,seeds); region=set(forward)&set(backward)
    connectors={x:list(reversed(path(forward,x)))+path(backward,x)[1:] for x in sorted(region-seeds)}
    outside_inputs=defaultdict(set); outside_outputs=defaultdict(set)
    for c,j,p in edges:
        if c in region and j not in region:outside_inputs[j,p].add(c)
        if c not in region and j in region:outside_outputs[j,p].add(c)
    # Keep every declared outside consumer, even one not requested now.
    for i,p in targets:
        if i in region: outside_outputs[i,p]  # keep requested port with no outside edge
    inputs=[dict(node=i,property=p,consumers=sorted(v)) for (i,p),v in sorted(outside_inputs.items())]
    outputs=[dict(node=i,property=p,consumers=sorted(v),requested_target=(i,p) in targets) for (i,p),v in sorted(outside_outputs.items())]
    units=defaultdict(list)
    for i in sorted(region):
        u=ns[i]['source']['evidence_unit']
        if u is not None:units[u].append(i)
    # The region's required support includes its external prerequisite closure;
    # a structural interface cannot waive unknown/missing support upstream.
    support=set(walk(f,region))
    missing=sorted({a for i in support for a in ns[i]['assumptions']}-admitted)
    unknown=sorted(i for i in support if ns[i]['source']['access'] in ('unknown','hypothesis') or ns[i]['source']['evidence_unit'] is None)
    affected=set(walk(rev,region)); blocked=sorted(region&barriers)
    status='BARRIER_BLOCKED' if blocked else 'SUPPORT_REVIEW_REQUIRED' if missing or unknown else 'BRIDGE_REVIEW_REQUIRED'
    raw=json.dumps(doc,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode('utf-8')
    return dict(schema_version=1,scope=doc['scope'],input_sha256=hashlib.sha256(raw).hexdigest(),status=status,
                module_nodes=sorted(region),required_connectors=connectors,blocked_connectors=blocked,
                inputs=inputs,outputs=outputs,
                affected_targets=[dict(node=i,property=p) for i,p in sorted(targets) if i in affected],
                support_nodes=sorted(support),missing_assumptions=missing,unresolved_sources=unknown,
                reported_sources=sorted(i for i in support if ns[i]['source']['access']=='reported'),
                source_anchors={i:ns[i]['source'] for i in sorted(support)},
                support_evidence_dependencies=evidence_dependencies(
                    [dict(consumer=c,provider=j,property=p,old_provider=j)
                     for c,j,p in sorted(edges) if c in support],ns,support),
                shared_evidence_units={u:v for u,v in sorted(units.items()) if len(v)>1},
                scope_limit='REVIEWED_DECLARED_DAG_ONLY',authority='NOT_GRANTED',semantic_bridge='NOT_VERIFIED')


def unique(pairs):
    out={}
    for k,v in pairs:
        require(k not in out,'duplicate JSON key');out[k]=v
    return out


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('input',type=Path);a=p.parse_args()
    try:
        require(a.input.stat().st_size<=2_000_000,'input too large')
        doc=json.loads(a.input.read_text(encoding='utf-8'),object_pairs_hook=unique)
        print(json.dumps(extract(doc),indent=2,sort_keys=True,ensure_ascii=False));return 0
    except (ValueError,TypeError,KeyError,IndexError,OSError,RecursionError) as e:
        print(json.dumps({'status':'INVALID_INPUT','reason':str(e)}));return 2


if __name__=='__main__':raise SystemExit(main())
