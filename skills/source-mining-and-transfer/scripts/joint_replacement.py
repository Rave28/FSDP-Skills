#!/usr/bin/env python3
"""Check a declared simultaneous global proof-node substitution; not a theorem checker."""
import argparse
import hashlib
from collections import defaultdict
import json
from pathlib import Path
from proof_roles import analyze, ident
from merge_diagnostics import diagnose, evidence_dependencies, evidence_issues


def check(doc):
    if not isinstance(doc,dict) or set(doc)!={'nodes','target','admitted_assumptions','replacements'}:
        raise ValueError('Expected nodes, target, admitted_assumptions, replacements')
    if not isinstance(doc['nodes'],list) or not 1<=len(doc['nodes'])<=256:
        raise ValueError('Expected 1 to 256 declared nodes')
    if any(not isinstance(n,dict) or not isinstance(n.get('depends'),list) for n in doc['nodes']):
        raise ValueError('Invalid node or dependencies')
    if sum(len(n['depends']) for n in doc['nodes'])>4096:
        raise ValueError('Too many dependencies')
    target=ident(doc['target'])
    base=analyze(dict(doc,replace=target))
    ns={n['id']:n for n in doc['nodes']}
    repl=doc['replacements']
    if not isinstance(repl,dict) or not repl:
        raise ValueError('A nonempty replacement map is required')
    for old,new in repl.items():
        ident(old);ident(new)
        if old not in base['required_nodes'] or new not in ns or new in repl:
            raise ValueError('Replace an original required node with a non-replaced declared node; flatten chains first')
    used=set();visited=set();active=[];cycle=[];missing=[];redirected=[];effective_edges=[]
    def provider(old):
        if old in repl:
            used.add(old)
            return repl[old]
        return old
    def walk(i):
        if i in active:
            if not cycle: cycle.extend(active[active.index(i):]+[i])
            return
        if i in visited: return
        visited.add(i);active.append(i)
        for e in sorted(ns[i]['depends'],key=lambda e:(e['node'],e['property'])):
            old,p=e['node'],e['property']; new=provider(old)
            edge={'consumer':i,'old_provider':old,'provider':new,'property':p}
            effective_edges.append(edge)
            if new!=old:redirected.append(edge)
            if p not in ns[new]['provides']:missing.append(edge)
            walk(new)
        active.pop()
    root=provider(target)
    for p in sorted(set(ns[target]['provides'])-set(ns[root]['provides'])):
        missing.append({'consumer':'@target','old_provider':target,'provider':root,'property':p})
    walk(root)
    assumptions=sorted({a for i in visited for a in ns[i]['assumptions']}-set(doc['admitted_assumptions']))
    unresolved=sorted(i for i in visited if ns[i]['source']['access'] in ('unknown','hypothesis') or ns[i]['source']['evidence_unit'] is None)
    reported=sorted(i for i in visited if ns[i]['source']['access']=='reported')
    units=defaultdict(list)
    for i in sorted(visited):
        u=ns[i]['source']['evidence_unit']
        if u is not None:units[u].append(i)
    status=('JOINT_CYCLE' if cycle else 'PROPERTY_MISMATCH' if missing else 'MISSING_ASSUMPTIONS' if assumptions else 'SOURCE_UNRESOLVED' if unresolved else 'JOINT_BRIDGE_REVIEW_REQUIRED')
    diag={**diagnose(effective_edges),**evidence_dependencies(effective_edges,ns,visited)}
    issues=([status] if status!='JOINT_BRIDGE_REVIEW_REQUIRED' else [])
    if diag['coalesced_edges']:issues.append('COALESCED_EDGES_REVIEW')
    if diag['provider_merges']:issues.append('PROVIDER_MERGE_REVIEW')
    issues.extend(evidence_issues(diag))
    return {**diag,'issues':issues,'status':status,'scope':'DECLARED_GLOBAL_SUBSTITUTION_ONLY','rewrite_mode':'global','target':target,'evidence':'declared-route-structure','input_sha256':hashlib.sha256(json.dumps(doc,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode('utf-8')).hexdigest(),'authority':'NOT_GRANTED','effective_target':root,'required_nodes':sorted(visited),'cycle':cycle,'redirected_edges':redirected,'missing_properties':missing,'missing_assumptions':assumptions,'unresolved_sources':unresolved,'reported_sources':reported,'used_replacements':sorted(used),'unused_replacements':sorted(set(repl)-used),'shared_evidence_units':{u:ids for u,ids in sorted(units.items()) if len(ids)>1}}


def unique(pairs):
    result={}
    for k,v in pairs:
        if k in result: raise ValueError('Duplicate JSON key: '+k)
        result[k]=v
    return result


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('input',type=Path); args=p.parse_args()
    try:
        if args.input.stat().st_size>2_000_000: raise ValueError('Input too large')
        d=json.loads(args.input.read_text(encoding='utf-8'),object_pairs_hook=unique,parse_constant=lambda s: (_ for _ in ()).throw(ValueError('Nonfinite JSON')))
        print(json.dumps(check(d),indent=2,sort_keys=True,ensure_ascii=False));return 0
    except (ValueError,TypeError,KeyError,IndexError,AttributeError,RecursionError,OSError) as e:
        print(json.dumps({'status':'INVALID_INPUT','reason':str(e)}));return 2


if __name__=='__main__': raise SystemExit(main())
