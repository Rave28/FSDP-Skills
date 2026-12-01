#!/usr/bin/env python3
"""Normalize a bounded declared proof trace without proving or extracting it."""
import argparse
import hashlib
import json
import re
from pathlib import Path


def require(condition, message):
    if not condition:
        raise ValueError(message)


def text(value):
    return isinstance(value,str) and bool(value.strip()) and len(value)<=4096


def sha(value):
    return isinstance(value,str) and re.fullmatch(r'[0-9a-f]{64}',value) is not None


def digest(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':'),
                                    ensure_ascii=False,allow_nan=False).encode()).hexdigest()


def fields(value,keys,label):
    require(isinstance(value,dict) and set(value)==set(keys),'invalid '+label)


def names(value,label):
    require(isinstance(value,list) and len(value)<=4096 and all(text(x) for x in value)
            and len(set(value))==len(value),'invalid '+label)
    return set(value)


def normalize(doc,expected_source_sha256,expected_trace_sha256):
    fields(doc,('source','roots','declarations','axiom_report'),'trace bundle')
    source=doc['source']
    fields(source,('repository','revision','source_sha256','toolchain','environment_sha256',
                   'library_revision','exporter_revision','evidence_class'),'source')
    require(all(text(source[k]) for k in ('repository','revision','toolchain','library_revision','exporter_revision')),
            'invalid source identity')
    require(sha(source['source_sha256']) and (source['environment_sha256'] is None or
            sha(source['environment_sha256'])),'invalid source hashes')
    cls=source['evidence_class']; require(cls in ('declared_fixture','textual_candidates','exported_trace'),'invalid evidence class')
    require(cls!='exported_trace' or (sha(source['environment_sha256']) and source['toolchain']!='none' and source['library_revision'] not in ('unknown','not_applicable')),
            'exported trace requires declared toolchain/environment identity')
    require(sha(expected_source_sha256) and digest(source)==expected_source_sha256,'source binding mismatch')
    require(sha(expected_trace_sha256) and digest(doc)==expected_trace_sha256,'trace binding mismatch')
    roots=names(doc['roots'],'roots'); require(roots,'at least one root required')
    declarations=doc['declarations']; require(isinstance(declarations,list) and 0<len(declarations)<=256,'bounded declaration list required')
    nodes={}; edges=[]
    for n in declarations:
        fields(n,('declaration_id','kind','origin','direct_type_refs','direct_body_refs','body_availability','statement_sha256'),'declaration')
        name=n['declaration_id'];require(text(name) and name not in nodes and text(n['origin']),'duplicate or invalid declaration identity')
        require(n['statement_sha256'] is None or sha(n['statement_sha256']),'invalid statement identity')
        kind=n['kind']; require(kind in ('axiom','definition','theorem','opaque','inductive','constructor','recursor','quotient','other'),'invalid declaration kind')
        avail=n['body_availability'];require(avail in ('available','hidden','unavailable','not_applicable'),'invalid body availability')
        require((avail=='available')==(n['direct_body_refs'] is not None),'body availability/references mismatch')
        require(kind!='axiom' or avail=='not_applicable','axiom cannot have a body')
        require(kind not in ('theorem','definition','opaque') or avail!='not_applicable','value-bearing kind requires available or unknown body')
        nodes[name]=n
        for field,edge_kind in [('direct_type_refs','type'),('direct_body_refs','body')]:
            refs=n[field]
            if refs is not None:
                for r in sorted(names(refs,field)):
                    edges.append({'from':name,'to':r,'kind':edge_kind})
    require(roots<=nodes.keys(),'root not declared')
    require(len(edges)<=32768,'too many edges')
    report=doc['axiom_report']
    if report is not None:
        require(isinstance(report,dict) and report.keys()<=roots,'invalid axiom report roots')
        for rs in report.values():names(rs,'reported axioms')
    adj={k:set() for k in nodes}
    for e in edges:adj[e['from']].add(e['to'])
    # Reachability includes unresolved reference identities. With at most 256 declarations,
    # the mutual-reachability partition is sufficient; cycles need not be DAG-normalized.
    def reach(r):
        seen=set(); todo=[r]
        while todo:
            k=todo.pop()
            if k in seen:continue
            seen.add(k);todo.extend(adj.get(k,())-seen if k in adj else ())
        return seen
    closure={k:reach(k) for k in nodes}
    remaining=set(nodes); cyclic=[]
    while remaining:
        a=min(remaining); comp={b for b in closure[a]&nodes.keys() if a in closure[b]}
        remaining-=comp
        if len(comp)>1 or a in adj[a]:cyclic.append(sorted(comp))
    results={}
    for root in sorted(roots):
        rs=closure[root]; known=rs&nodes.keys(); missing=sorted(rs-nodes.keys())
        unknown_types=sorted(k for k in known if nodes[k]['direct_type_refs'] is None)
        unknown_bodies=sorted(k for k in known if nodes[k]['body_availability'] in ('hidden','unavailable'))
        axioms=sorted(k for k in known if nodes[k]['kind']=='axiom')
        unresolved=bool(missing or unknown_types or unknown_bodies)
        supplied=None if report is None or root not in report else sorted(report[root])
        if supplied is None:comparison='NOT_SUPPLIED'
        elif not set(axioms)<=set(supplied):comparison='CONFLICT'
        elif unresolved:comparison='PARTIAL_COMPATIBLE'
        else:comparison='MATCH_DECLARED' if supplied==axioms else 'CONFLICT'
        coverage=('TEXTUAL_ONLY' if cls=='textual_candidates' else 'DECLARED_PARTIAL' if unresolved else 'DECLARED_CLOSED')
        if comparison=='CONFLICT' and cls!='textual_candidates':coverage='DECLARED_CONFLICT'
        results[root]={'target_statement_id':{'declaration_id':root,'source_sha256':source['source_sha256'],'environment_sha256':source['environment_sha256'],'statement_sha256':nodes[root]['statement_sha256']},
                       'statement_meaning':'NOT_ESTABLISHED','reachable_declarations':sorted(known),'missing_declarations':missing,
                       'unknown_types':unknown_types,'unknown_bodies':unknown_bodies,
                       'unknown_frontier':{'missing_declarations':missing,'type_refs_unknown':unknown_types,'body_refs_unknown':unknown_bodies},
                       'reachable_axioms':axioms,
                       'reported_axioms':supplied,'axiom_comparison':comparison,'coverage':coverage}
    return {'source':source,'source_sha256':expected_source_sha256,'trace_sha256':expected_trace_sha256,
            'evidence_class':cls,'declarations':sorted(declarations,key=lambda n:n['declaration_id']),
            'edges':sorted(edges,key=lambda e:(e['from'],e['kind'],e['to'])),'cyclic_components':sorted(cyclic),
            'roots':results,'kernel_validation':'NOT_ESTABLISHED',
            'limits':'Declared trace normalization, not native extraction, authentication, proof checking, necessity, discovery history, or semantic substitution. Unknowns are preserved. Pins are independent caller inputs, not attestation.'}


def pairs(items):
    out={}
    for k,v in items:
        require(k not in out,'duplicate JSON key');out[k]=v
    return out


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('bundle',type=Path);parser.add_argument('--source-sha256',required=True);parser.add_argument('--trace-sha256',required=True)
    args=parser.parse_args();require(args.bundle.stat().st_size<=4_000_000,'input too large')
    doc=json.loads(args.bundle.read_text(),object_pairs_hook=pairs,
                   parse_constant=lambda x:(_ for _ in ()).throw(ValueError('nonfinite constant')))
    print(json.dumps(normalize(doc,args.source_sha256,args.trace_sha256),indent=2,sort_keys=True))
