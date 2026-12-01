#!/usr/bin/env python3
"""Project explicit edge replacements in a declared finite proof/dependency graph.
Structural planning only; never proves premises, substitutions or authority.
"""
import argparse
import hashlib
import json
from collections import defaultdict
from pathlib import Path
from proof_roles import analyze, ident
from merge_diagnostics import diagnose, evidence_dependencies, evidence_issues


def digest(x):
    return hashlib.sha256(json.dumps(x, sort_keys=True, separators=(',', ':'),
                                     ensure_ascii=False, allow_nan=False).encode('utf-8')).hexdigest()


def project(doc):
    if not isinstance(doc, dict) or set(doc) != {'nodes', 'target', 'admitted_assumptions', 'edits'}:
        raise ValueError('Expected exact scoped-edge rewrite fields; no global map')
    nodes = doc['nodes']
    edits = doc['edits']
    if not isinstance(nodes, list) or not 1 <= len(nodes) <= 256:
        raise ValueError('Expected 1..256 declared nodes')
    if not isinstance(edits, list) or len(edits) > 128:
        raise ValueError('Expected at most 128 edits')
    if sum(len(n['depends']) for n in nodes) > 4096:
        raise ValueError('Too many declared dependency edges')
    target = ident(doc['target'])
    # Reuse the existing annotation and original DAG validation. Do not change it.
    original = analyze({**doc, 'replace': target})
    old = set(original['required_nodes'])
    ns = {n['id']: n for n in nodes}
    deps = {i: [(e['node'], e['property']) for e in n['depends']] for i, n in ns.items()}
    patch = {}
    for e in edits:
        if not isinstance(e, dict) or set(e) != {'consumer', 'old', 'property', 'new'}:
            raise ValueError('Expected exact edge-edit fields')
        c, o, p, n = (ident(e[k]) for k in ('consumer', 'old', 'property', 'new'))
        k = (c, o, p)
        if c not in ns or (o, p) not in deps[c]:
            raise ValueError('Edit does not name an original dependency edge')
        if n not in ns or p not in ns[n]['provides']:
            raise ValueError('New provider lacks declared property')
        if n == o or k in patch:
            raise ValueError('No-op or duplicate edge edit')
        patch[k] = n
    projected = {i: [(patch.get((i, j, p), j), p) for j, p in rows]
                 for i, rows in deps.items()}
    reach = set(); pending = [target]
    while pending:
        i = pending.pop()
        if i not in reach:
            reach.add(i)
            pending.extend(j for j, _ in projected[i])
    used = [dict(consumer=c, old=o, property=p, new=n) for (c,o,p),n in sorted(patch.items()) if c in reach]
    unused = [dict(consumer=c, old=o, property=p, new=n) for (c,o,p),n in sorted(patch.items()) if c not in reach]
    effective_edges=[dict(consumer=i,old_provider=j,provider=patch.get((i,j,p),j),property=p) for i in sorted(reach) for j,p in deps[i]]
    diag={**diagnose(effective_edges),**evidence_dependencies(effective_edges,ns,reach)}
    result = {**diag,'scope': 'DECLARED_TARGET_ROUTE_PROJECTION_ONLY',
              'target': target, 'evidence': 'declared-route-structure', 'rewrite_mode': 'scoped-edge',
              'authority': 'NOT_GRANTED', 'input_sha256': digest(doc),
              'used_edits': used, 'unused_edits': unused,
              'original_required_nodes': sorted(old), 'reachable_nodes': sorted(reach)}
    # Detect a cycle in the *jointly edited* target route, including newly reached nodes.
    active = []; done = set()
    def visit(i):
        if i in active:
            return active[active.index(i):] + [i]
        if i in done:
            return None
        active.append(i)
        for j, _ in sorted(projected[i]):
            cycle = visit(j)
            if cycle:
                return cycle
        active.pop(); done.add(i)
        return None
    cycle = visit(target)
    if cycle:
        return {**result, 'status': 'CIRCULAR_ROUTE', 'cycle': cycle,
                'issues': ['CIRCULAR_ROUTE'] + (['UNUSED_EDITS'] if unused else []) + (['COALESCED_EDGES_REVIEW'] if diag['coalesced_edges'] else []) + (['PROVIDER_MERGE_REVIEW'] if diag['provider_merges'] else []) + evidence_issues(diag)}
    # Preserve exact shared assumptions: only retire those absent from ALL new nodes.
    def assumptions(sub):
        return {a for i in sub for a in ns[i]['assumptions']}
    before, after = assumptions(old), assumptions(reach)
    missing = sorted(after - set(doc['admitted_assumptions']))
    unresolved = sorted(i for i in reach if ns[i]['source']['access'] in ('unknown','hypothesis')
                        or ns[i]['source']['evidence_unit'] is None)
    reported = sorted(i for i in reach if ns[i]['source']['access'] == 'reported')
    groups = defaultdict(list)
    for i in sorted(reach):
        u = ns[i]['source']['evidence_unit']
        if u is not None:
            groups[u].append(i)
    affected = {e['consumer'] for e in used}
    while True:
        more = {i for i in reach if any(j in affected for j,_ in projected[i])}
        if more <= affected:
            break
        affected |= more
    coalesced = diag['coalesced_edges']
    issues = []
    if missing: issues.append('MISSING_ASSUMPTIONS')
    if unresolved: issues.append('SOURCE_UNRESOLVED')
    if unused: issues.append('UNUSED_EDITS')
    if coalesced: issues.append('COALESCED_EDGES_REVIEW')
    status = issues[0] if issues else ('BRIDGE_REVIEW_REQUIRED' if used else 'UNCHANGED_ROUTE')
    if diag['provider_merges']: issues.append('PROVIDER_MERGE_REVIEW')
    issues.extend(evidence_issues(diag))
    return {**result, 'status': status, 'issues': issues,
            'projected_required_nodes': sorted(reach),
            'projected_edges': [{'consumer':i,'provider':j,'property':p}
                                for i in sorted(reach) for j,p in sorted(projected[i])],
            'removed_nodes': sorted(old-reach), 'introduced_nodes': sorted(reach-old),
            'retained_nodes': sorted(reach&old),
            'required_assumptions': sorted(after), 'removed_assumptions': sorted(before-after),
            'introduced_assumptions': sorted(after-before), 'missing_assumptions':missing,
            'unresolved_sources':unresolved, 'reported_sources':reported,
            'recheck_consumers':sorted(affected),
            'unaffected_retained_nodes':sorted((reach&old)-affected),
            'coalesced_edges':coalesced,
            'shared_evidence_units':{u:ids for u,ids in sorted(groups.items()) if len(ids)>1}}


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('input',type=Path);a=p.parse_args()
    def pairs(items):
        out={}
        for k,v in items:
            if k in out:raise ValueError('Duplicate JSON key')
            out[k]=v
        return out
    try:
        if a.input.stat().st_size>2_000_000:raise ValueError('Input too large')
        d=json.loads(a.input.read_text(encoding='utf-8'),object_pairs_hook=pairs)
        print(json.dumps(project(d),indent=2,sort_keys=True,ensure_ascii=False))
        return 0
    except (ValueError,TypeError,KeyError,IndexError,OSError,RecursionError) as e:
        print(json.dumps({'status':'INVALID_INPUT','reason':str(e)}));return 2

if __name__=='__main__':raise SystemExit(main())
