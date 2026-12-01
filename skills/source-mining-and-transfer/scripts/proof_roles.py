#!/usr/bin/env python3
"""Index a human/model-annotated finite proof graph; never infer theorem validity."""
import argparse
import json
from collections import defaultdict
from pathlib import Path


def ident(x):
    if not isinstance(x,str) or not x.strip():
        raise ValueError('Expected nonempty string identifier')
    return x


def ids(x):
    if not isinstance(x,list):
        raise ValueError('Expected list of identifiers')
    a=[ident(v) for v in x]
    if len(set(a))!=len(a):
        raise ValueError('Duplicate identifier')
    return set(a)


def analyze(doc):
    ns={}
    if not isinstance(doc['nodes'],list) or not doc['nodes']:
        raise ValueError('Expected nonempty nodes')
    for n in doc['nodes']:
        i=ident(n['id'])
        if i in ns: raise ValueError('Duplicate node: '+i)
        ident(n['role'])
        if not ids(n['provides']): raise ValueError('Empty provides: '+i)
        ids(n['assumptions'])
        s=n['source']
        for key in ('id','revision','locator'):
            if key not in s: raise ValueError('Missing source '+key)
            ident(s[key])
        if s['access'] not in ('inspected','derived','reported','hypothesis','unknown'):
            raise ValueError('Unknown access class')
        if s['evidence_unit'] is not None: ident(s['evidence_unit'])
        if not isinstance(n['depends'],list): raise ValueError('Invalid depends')
        ns[i]=n
    deps={}
    for i,n in ns.items():
        dd=[]
        for edge in n['depends']:
            j=ident(edge['node']); p=ident(edge['property'])
            if j not in ns or p not in ns[j]['provides']:
                raise ValueError('Unbound declared dependency: '+i+' -> '+j+' / '+p)
            if (j,p) in dd: raise ValueError('Duplicate dependency')
            dd.append((j,p))
        deps[i]=dd
    memo={};active=set()
    def closure(i):
        if i in active: raise ValueError('Cyclic declared graph')
        if i not in memo:
            active.add(i); r={i}
            for j,_ in deps[i]:r |= closure(j)
            active.remove(i); memo[i]=r
        return memo[i]
    for i in ns: closure(i)
    target=ident(doc['target']); replace=ident(doc['replace'])
    if target not in ns or replace not in closure(target):
        raise ValueError('Replacement must be in declared target closure')
    admitted=ids(doc['admitted_assumptions']); required=closure(target)
    needed=({p for i in required for j,p in deps[i] if j==replace}
            if target!=replace else set(ns[target]['provides']))
    def assumps(sub):return {a for i in sub for a in ns[i]['assumptions']}
    def units(sub):return {ns[i]['source']['evidence_unit'] for i in sub if ns[i]['source']['evidence_unit'] is not None}
    def unresolved(sub):return sorted(i for i in sub if ns[i]['source']['access'] in ('unknown','hypothesis') or ns[i]['source']['evidence_unit'] is None)
    shared=defaultdict(list)
    for i in sorted(required):
        u=ns[i]['source']['evidence_unit']
        if u is not None:shared[u].append(i)
    # A common declared role is useful for retrieval, never enough for substitution.
    alternatives=[]
    for i,n in sorted(ns.items()):
        if i==replace:continue
        missing=sorted(assumps(closure(i))-admitted)
        absent=sorted(needed-set(n['provides']))
        unknown=unresolved(closure(i))
        if replace in closure(i):status='CIRCULAR_REPLACEMENT'
        elif absent:status='PROPERTY_MISMATCH'
        elif missing:status='MISSING_ASSUMPTIONS'
        elif unknown:status='SOURCE_UNRESOLVED'
        else:status='BRIDGE_REVIEW_REQUIRED'
        alternatives.append({'id':i,'role':n['role'],'status':status,'missing_properties':absent,'missing_assumptions':missing,'unresolved_sources':unknown,'required_nodes':sorted(closure(i)), 'overlap_with_target_units':sorted(units(closure(i))&units(required))})
    return {'scope':'DECLARED_GRAPH_ONLY','target':target,'replace':replace,'required_nodes':sorted(required),'needed_properties':sorted(needed),'missing_target_assumptions':sorted(assumps(required)-admitted),'unresolved_target_sources':unresolved(required),'shared_evidence_units':{u:a for u,a in sorted(shared.items()) if len(a)>1},'alternatives':alternatives}


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('input',type=Path);args=p.parse_args()
    print(json.dumps(analyze(json.loads(args.input.read_text(encoding='utf-8'))),indent=2,ensure_ascii=False,sort_keys=True))
