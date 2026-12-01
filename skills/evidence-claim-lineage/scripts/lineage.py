"""Advisory projection of an analyst-declared evidence DAG. No retrieval or authentication."""
import argparse
import copy
import hashlib
import itertools
import json
import re
from pathlib import Path


def require(condition, message):
    if not condition:
        raise ValueError(message)


def nonblank(value):
    return isinstance(value, str) and bool(value.strip())


def text_set(values):
    require(isinstance(values, list) and all(nonblank(x) for x in values), 'expected list of nonempty IDs')
    require(len(set(values)) == len(values), 'duplicate dependency ID')
    return sorted(values)


def binding(value):
    require(isinstance(value, dict) and set(value) == {'claim_id', 'scope'} and all(nonblank(x) for x in value.values()), 'invalid target binding')
    return dict(value)


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=False, allow_nan=False).encode('utf-8')).hexdigest()


def normalize_node(n):
    keys = {'id', 'kind', 'source', 'inspection', 'parents', 'assumptions', 'dependencies_complete'}
    require(isinstance(n, dict) and keys <= n.keys() and not n.keys() - keys - {'origin_id'}, 'invalid node fields')
    require(nonblank(n['id']) and n['kind'] in ('original', 'derived'), 'invalid node identity')
    require(n['inspection'] in ('OPENED_ORIGINAL', 'OPENED_TEXT', 'REPORTED_ONLY', 'UNINSPECTED'), 'invalid inspection')
    require(type(n['dependencies_complete']) is bool, 'invalid completeness declaration')
    s = n['source']
    require(isinstance(s, dict) and set(s) == {'locator', 'revision', 'sha256'} and nonblank(s['locator']) and nonblank(s['revision']), 'invalid source binding')
    require(s['sha256'] is None or isinstance(s['sha256'], str) and re.fullmatch('[0-9a-f]{64}', s['sha256']), 'invalid source digest')
    require(n['inspection'] != 'OPENED_ORIGINAL' or s['sha256'] is not None, 'opened original needs digest')
    parents, assumptions = text_set(n['parents']), text_set(n['assumptions'])
    origin = n.get('origin_id')
    if n['kind'] == 'original':
        require(not parents and (origin is None or nonblank(origin)), 'original cannot have parents or invalid origin')
    else:
        require(origin is None, 'derived record cannot self-declare a new origin')
    return {**n, 'source': dict(s), 'parents': parents, 'assumptions': assumptions, 'origin_id': origin}


def project(record):
    """Compare exact target bindings; report known dependency overlap and unresolved ancestry.

    All identities, dependencies, completeness, applicability and inspection are supplied
    declarations. Disjoint means disjoint in this finite representation, not statistically
    independent or independently authenticated. No truth verdict is produced.
    """
    require(isinstance(record, dict) and set(record) == {'target', 'nodes', 'candidates'}, 'invalid record')
    target = binding(record['target'])
    require(isinstance(record['nodes'], list) and len(record['nodes']) <= 512, 'node limit 512')
    require(isinstance(record['candidates'], list) and len(record['candidates']) <= 128, 'candidate limit 128')
    nodes = {}
    for raw in record['nodes']:
        n = normalize_node(raw)
        require(n['id'] not in nodes, 'duplicate node ID')
        nodes[n['id']] = n
    candidates, excluded, eligible = {}, [], {}
    for c in record['candidates']:
        require(isinstance(c, dict) and set(c) == {'node_id', 'target', 'relation'} and nonblank(c['node_id']) and c['relation'] in ('SUPPORTS', 'CONTRADICTS', 'CONTEXT_ONLY'), 'invalid candidate')
        i = c['node_id']; require(i not in candidates, 'duplicate candidate ID')
        c = {'node_id': i, 'target': binding(c['target']), 'relation': c['relation']}; candidates[i] = c
        reason = 'TARGET_MISMATCH' if c['target'] != target else 'NODE_UNAVAILABLE' if i not in nodes else 'CONTEXT_ONLY' if c['relation'] == 'CONTEXT_ONLY' else None
        if reason:
            excluded.append({'node_id': i, 'reason': reason})
        else:
            eligible[i] = c
    cache, visiting = {}, set()

    def ancestry(i):
        if i in cache:
            return cache[i]
        require(i not in visiting, 'cycle in selected ancestry: '+i)
        if i not in nodes:
            return dict(origins=set(), assumptions=set(), root_digests=set(), missing_nodes={i}, incomplete_nodes=set(), ancestors=set(), complete=False)
        n = nodes[i]; visiting.add(i)
        data = dict(origins=set(), assumptions=set(n['assumptions']), root_digests=set(), missing_nodes=set(), incomplete_nodes=set(), ancestors={i})
        if not n['dependencies_complete'] or n['inspection'] != 'OPENED_ORIGINAL':
            data['incomplete_nodes'].add(i)
        if n['kind'] == 'original':
            if n['origin_id'] is None:
                data['incomplete_nodes'].add(i)
            else:
                data['origins'].add(n['origin_id'])
            if n['source']['sha256']:
                data['root_digests'].add(n['source']['sha256'])
        else:
            if not n['parents']:
                data['incomplete_nodes'].add(i)
            for p in n['parents']:
                sub = ancestry(p)
                for k in data:
                    data[k].update(sub[k])
        data['complete'] = bool(data['origins']) and not data['missing_nodes'] and not data['incomplete_nodes']
        visiting.remove(i); cache[i] = data
        return data

    summaries = {i: ancestry(i) for i in sorted(eligible)}
    pairs = []
    for a, b in itertools.combinations(summaries, 2):
        x,y = summaries[a],summaries[b]
        roots = sorted(x['origins'] & y['origins'])
        assumptions = sorted(x['assumptions'] & y['assumptions'])
        same_bytes = sorted(x['root_digests'] & y['root_digests'])
        shared_nodes = sorted(x['ancestors'] & y['ancestors'])
        complete = x['complete'] and y['complete']
        status = ('SHARED_ORIGIN' if roots else 'SHARED_ASSUMPTION' if assumptions else
                  'IDENTICAL_BYTES_ORIGIN_UNRESOLVED' if same_bytes else 'SHARED_ANCESTRY_UNRESOLVED' if shared_nodes else
                  'DECLARED_DISJOINT' if complete else 'UNRESOLVED')
        pairs.append({'nodes':[a,b], 'relation_pair':[eligible[a]['relation'], eligible[b]['relation']], 'status':status, 'complete':complete,
                      'shared_origins':roots,'shared_assumptions':assumptions,'identical_root_digests':same_bytes,'shared_nodes':shared_nodes})
    serial = {i:{k:sorted(v) if isinstance(v,set) else v for k,v in x.items()} for i,x in summaries.items()}
    scope_records = sorted(set().union(*(x['ancestors'] for x in summaries.values())))
    identity = {'target':target,'candidates':[candidates[i] for i in sorted(candidates)],'selected_records':[nodes[i] for i in scope_records]}
    lineage_sha256 = {i:digest({'candidate':eligible[i], 'selected_records':[nodes[k] for k in sorted(v['ancestors'])]}) for i,v in summaries.items()}
    def consumers(field):
        keys = sorted(set().union(*(v[field] for v in summaries.values())))
        return {k:[i for i,v in summaries.items() if k in v[field]] for k in keys}
    return {'target':target,'lineages':serial,'pairs':pairs,'excluded':sorted(excluded,key=lambda x:x['node_id']),
            'lineage_sha256':lineage_sha256,'assumption_consumers':consumers('assumptions'),'origin_consumers':consumers('origins'),
            'support_only_disjoint_pairs':[p['nodes'][:] for p in pairs if p['status']=='DECLARED_DISJOINT' and p['relation_pair']==['SUPPORTS','SUPPORTS']],
            'projection_sha256':digest(identity),'authenticates_evidence':False,
            'boundary':'Declared ancestry and assumptions only; disjointness is not statistical independence or proof of claim truth.'}


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('record',type=Path);args=p.parse_args()
    print(json.dumps(project(json.loads(args.record.read_text(encoding='utf-8'))),indent=2,sort_keys=True,ensure_ascii=False))


if __name__ == '__main__':
    main()
