#!/usr/bin/env python3
"""Choose a bounded compatible composition of caller-admitted operation offers.

No language parsing, native Skill dispatch, semantic proof, scheduling, permission
or automatic execution. Current task and admission are established independently.
"""
import argparse
import hashlib
import json
import re
from pathlib import Path

MAX_OFFERS = 12
MAX_NEEDS = 32
MAX_BYTES = 4_000_000


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':'),
        ensure_ascii=False, allow_nan=False).encode('utf8')).hexdigest()


def fields(obj, expected, label):
    require(isinstance(obj, dict) and set(obj) == set(expected.split()),
            f'{label}: missing or unexpected fields')


def label(value):
    require(isinstance(value, str) and 0 < len(value) <= 512 and bool(value.strip()),
            'Expected bounded nonblank string')
    return value


def sha(value):
    require(isinstance(value, str) and re.fullmatch('[0-9a-f]{64}', value) is not None,
            'Expected SHA-256')
    return value


def names(values, limit=128):
    require(isinstance(values, list) and len(values) <= limit, 'Expected bounded list')
    result = [label(v) for v in values]
    require(len(result) == len(set(result)), 'Duplicate list member')
    return set(result)


def capabilities(values):
    result = names(values)
    for value in result:
        require(re.fullmatch(r'[^@#\s]+@[^#\s]+#[0-9a-f]{64}', value) is not None,
                'Capability must identify exact name@revision#digest')
    return result


def keyed(rows, limit):
    require(isinstance(rows, list) and len(rows) <= limit, 'Expected bounded rows')
    out = {}
    for row in rows:
        require(isinstance(row, dict), 'Expected object row')
        k = label(row.get('id'))
        require(k not in out, 'Duplicate row ID')
        out[k] = row
    return out


def identities(obj):
    require(isinstance(obj, dict) and len(obj) <= 128, 'Expected bounded identity map')
    return {label(k): label(v) for k, v in obj.items()}


def basis(plan, offer):
    """Offer-specific binding; unrelated added targets need not invalidate it."""
    ns = {n['id']: n for n in plan['needs']}
    needed = set(offer['provides']) | set(offer['requires'])
    shared_keys = set(offer['shared']) | {k for n in needed for k in ns[n]['shared_keys']}
    return digest({'scope': plan['scope'], 'offer': offer,
                   'need_contracts': {k: ns[k] for k in sorted(needed)},
                   'pinned_shared': {k: v for k, v in plan['pinned_shared'].items()
                                     if k in shared_keys}})


def validate(plan, observations, pin):
    sha(pin)
    require(digest(plan) == pin, 'Independent current plan pin mismatch')
    fields(plan, 'schema_version scope needs targets pinned_shared offers', 'plan')
    require(type(plan['schema_version']) is int and plan['schema_version'] == 1,
            'Unsupported schema')
    fields(plan['scope'], 'project branch goal_revision input_sha256', 'scope')
    for k in ('project', 'branch', 'goal_revision'):
        label(plan['scope'][k])
    sha(plan['scope']['input_sha256'])
    ns = keyed(plan['needs'], MAX_NEEDS)
    offers = keyed(plan['offers'], MAX_OFFERS)
    targets = names(plan['targets'], MAX_NEEDS)
    require(bool(targets) and targets <= set(ns), 'Explicit valid targets required')
    identities(plan['pinned_shared'])
    for n in ns.values():
        fields(n, 'id contract_sha256 required_reads required_applications fresh_application shared_keys', 'need')
        sha(n['contract_sha256'])
        capabilities(n['required_reads']); capabilities(n['required_applications'])
        require(type(n['fresh_application']) is bool, 'Fresh application must be boolean')
        require(not n['fresh_application'] or bool(n['required_applications']), 'Fresh use needs an explicit application requirement')
        names(n['shared_keys'])
    for o in offers.values():
        fields(o, 'id mode operation_key provides requires shared reads applications resources payload_sha256 fresh_for_scope', 'offer')
        require(o['mode'] in ('REUSE', 'DIRECT', 'SKILL'), 'Unknown mode')
        label(o['operation_key'])
        require(isinstance(o['provides'], dict) and bool(o['provides']) and set(o['provides']) <= set(ns),
                'Offers must provide declared slots')
        for h in o['provides'].values(): sha(h)
        deps = names(o['requires'], MAX_NEEDS)
        require(deps <= set(ns) and not deps & set(o['provides']), 'Invalid self or unknown dependency')
        identities(o['shared'])
        reads = capabilities(o['reads']); resources = capabilities(o['resources'])
        require(not reads & resources, 'A capability cannot be both instruction and resource')
        require(isinstance(o['applications'], dict) and set(o['applications']) == set(o['provides']),
                'Declare application per provided slot')
        applied = set().union(*(capabilities(v) for v in o['applications'].values()))
        if o['mode'] == 'REUSE':
            sha(o['payload_sha256'])
            if o['fresh_for_scope'] is not None: sha(o['fresh_for_scope'])
            require(not deps, 'Reuse must already have its dependency closure checked by consumer owner')
        else:
            require(o['payload_sha256'] is None and o['fresh_for_scope'] is None, 'A proposed operation has no result or fresh application receipt yet')
            require(applied <= reads, 'Planned application requires corresponding Skill read')
            require(bool(applied) == (o['mode'] == 'SKILL'), 'DIRECT/SKILL mode must match application')
    fields(observations, 'capabilities offers', 'observations')
    caps = observations['capabilities']; seen = observations['offers']
    require(isinstance(caps, dict) and len(caps) <= 512, 'Bounded capability observations required')
    capabilities(list(caps))
    for v in caps.values():
        fields(v, 'status ref', 'capability observation')
        require(v['status'] in ('READ','AVAILABLE','READY','UNKNOWN','UNAVAILABLE'), 'Invalid capability state')
        label(v['ref'])
    require(isinstance(seen, dict) and len(seen) <= 128, 'Bounded offer observations required')
    for k,v in seen.items():
        label(k); fields(v, 'basis_sha256 status ref', 'offer observation'); sha(v['basis_sha256'])
        require(v['status'] in ('REUSE_CHECKED','LOCAL_CANDIDATE','BLOCKED','REVIEW','DENIED','UNKNOWN'), 'Invalid offer state')
        label(v['ref'])
    return ns, offers, targets, caps, seen


def review(plan, ns, o, caps, observation):
    required_reads = set(o['reads']) | {s for k in o['provides'] for s in ns[k]['required_reads']}
    missing_reads = sorted(s for s in required_reads if caps.get(s,{}).get('status') not in ('AVAILABLE','READ'))
    pending_reads = sorted(s for s in required_reads if caps.get(s,{}).get('status') != 'READ')
    missing_resources = sorted(s for s in o['resources'] if caps.get(s,{}).get('status') != 'READY')
    why = set()
    b = basis(plan,o)
    if observation is None:
        why.add('NO_OFFER_OBSERVATION')
    elif observation['basis_sha256'] != b:
        why.add('STALE_OFFER_OBSERVATION')
    elif observation['status'] != ('REUSE_CHECKED' if o['mode']=='REUSE' else 'LOCAL_CANDIDATE'):
        why.add('OFFER_NOT_ADMITTED')
    if any(ns[k]['contract_sha256']!=v for k,v in o['provides'].items()):
        why.add('OUTPUT_CONTRACT_MISMATCH')
    if any(not set(ns[k]['required_applications']) <= set(o['applications'][k]) for k in o['provides']):
        why.add('REQUIRED_APPLICATION_MISSING')
    if o['mode']=='REUSE' and any(ns[k]['fresh_application'] for k in o['provides']) and o['fresh_for_scope']!=digest(plan['scope']):
        why.add('FRESH_APPLICATION_REQUIRED')
    required_keys={key for k in set(o['provides'])|set(o['requires']) for key in ns[k]['shared_keys']}
    if not required_keys<=set(o['shared']):
        why.add('MISSING_SHARED_BINDING')
    if any(k in plan['pinned_shared'] and plan['pinned_shared'][k]!=v for k,v in o['shared'].items()):
        why.add('PINNED_SHARED_CONFLICT')
    if required_reads & set(o['resources']):
        why.add('CAPABILITY_ROLE_CONFLICT')
    if missing_reads: why.add('SKILL_ACCESS_UNRESOLVED')
    if missing_resources: why.add('RESOURCE_NOT_READY')
    return {'eligible':not why,'basis_sha256':b,'reasons':sorted(why),
            'pending_reads':pending_reads,'missing_reads':missing_reads,
            'missing_resources':missing_resources}


def compatible(ops, plan, targets, reviews):
    shared=dict(plan['pinned_shared']); provider={}; opkeys=set()
    for o in ops:
        if o['operation_key'] in opkeys or set(o['provides']) & set(provider):
            return None
        opkeys.add(o['operation_key'])
        if any(k in shared and shared[k]!=v for k,v in o['shared'].items()):
            return None
        shared.update(o['shared'])
        provider.update({k:o['id'] for k in o['provides']})
    # Acyclic AND dependency closure. Planned output is not observed completion.
    remaining=list(ops); reachable=set()
    while remaining:
        ready=[o for o in remaining if set(o['requires'])<=reachable]
        if not ready: return None
        for o in ready:
            reachable.update(o['provides']); remaining.remove(o)
    # Current first step: only checked reuse with already-read current requirements
    # can satisfy inputs. A future output is not present now.
    reused=[o for o in ops if o['mode']=='REUSE' and not reviews[o['id']]['pending_reads']]
    available={k for o in reused for k in o['provides']}
    first=[o for o in ops if set(o['requires'])<=available]
    reads=sorted({s for o in first for s in reviews[o['id']]['pending_reads']})
    run=sorted(o['id'] for o in first if o['mode']!='REUSE' and not reviews[o['id']]['pending_reads'])
    return {'offers':sorted(o['id'] for o in ops),'covered_targets':sorted(targets & reachable),
            'uncovered_targets':sorted(targets-reachable),'provider_by_need':dict(sorted(provider.items())),
            'shared':dict(sorted(shared.items())),
            'planned_operations':sorted(o['id'] for o in ops if o['mode']!='REUSE'),
            'pending_reads':sorted({s for o in ops for s in reviews[o['id']]['pending_reads']}),
            'ready_reuse':sorted(o['id'] for o in reused),'reads_next':reads,'run_candidates':run}


def dominates(a,b):
    # Do not rank a different binding, or a genuinely different planned method,
    # by counts or arbitrary weights. Only remove redundant prospective work.
    if a['covered_targets']!=b['covered_targets'] or a['shared']!=b['shared']:
        return False
    ar,br=set(a['planned_operations']),set(b['planned_operations'])
    aq,bq=set(a['pending_reads']),set(b['pending_reads'])
    return ar<=br and aq<=bq and (ar<br or aq<bq)


def bind_common_run_inputs(frontier, offers, common_ids):
    """Compare checked immediate inputs on the retained routes of this plan."""
    result = {}
    for run_id in common_ids:
        required = sorted(offers[run_id]['requires'])
        variants = {}
        for route in frontier:
            providers = route['provider_by_need']
            binding = tuple((slot, providers[slot], offers[providers[slot]]['payload_sha256'])
                            for slot in required)
            variants[binding] = variants.get(binding, 0) + 1
        payload_vectors = {tuple((slot, sha) for slot, _, sha in binding)
                           for binding in variants}
        result[run_id] = {
            'same_slot_payloads': len(payload_vectors) == 1,
            'same_slot_providers_and_payloads': len(variants) == 1,
            'bindings': [
                {'inputs': {slot: {'offer_id': provider, 'payload_sha256': sha}
                            for slot, provider, sha in binding}, 'routes': count}
                for binding, count in sorted(variants.items())
            ],
        }
    return result


def evaluate(plan,observations,expected_plan_sha256, *, bind_run_inputs=False):
    ns,offers,targets,caps,seen=validate(plan,observations,expected_plan_sha256)
    reviews={k:review(plan,ns,offers[k],caps,seen.get(k)) for k in sorted(offers)}
    eligible=[offers[k] for k in sorted(offers) if reviews[k]['eligible']]
    # Bound the complete enumerated menu, including partial alternatives.
    viable={}
    for mask in range(1<<len(eligible)):
        row=compatible([o for i,o in enumerate(eligible) if mask & (1<<i)],plan,targets,reviews)
        if row is not None: viable[mask]=row
    coverage={m:frozenset(row['covered_targets']) for m,row in viable.items()}
    distinct=set(coverage.values())
    maximal={c for c in distinct if not any(c<d for d in distinct)}
    minimal=[]
    for m,row in viable.items():
        if coverage[m] not in maximal: continue
        # Inclusion-minimal selection for its covered target set. Removes unused
        # operations/dependencies without imposing a global minimum call count.
        sub=(m-1)&m if m else 0
        redundant=False
        while m:
            if coverage.get(sub)==coverage[m]:
                redundant=True;break
            if sub==0:break
            sub=(sub-1)&m
        if not redundant: minimal.append(row)
    frontier=[r for r in minimal if not any(dominates(a,r) for a in minimal)]
    frontier.sort(key=lambda x:tuple(x['offers']))
    full=any(c==targets for c in maximal)
    individually=set().union(*distinct)
    common={k:sorted(set.intersection(*(set(x[k]) for x in frontier)))
            for k in ('reads_next','run_candidates','ready_reuse')}
    result = {'schema_version':1,'scope':plan['scope'],'plan_sha256':expected_plan_sha256,
            'status':'FULL_MENU' if full else 'PARTIAL_MENU',
            'individually_coverable_but_not_joint':individually==targets and not full,
            'individually_coverable_targets':sorted(individually),
            'offer_reviews':reviews,'unused_observations':sorted(set(seen)-set(offers)),
            'subsets_examined':1<<len(eligible),'compatible_subsets':len(viable),
            'frontier':frontier,'common_next':common,
            'authority':'NOT_GRANTED','execution':'NOT_RUN',
            'scope_limit':'Finite reviewed offers and supplied admission/availability only. Coverage is planned, not fulfilled. No native routing, semantic equivalence, complete menu, permission, joint scheduling or actual effect established.'}
    if bind_run_inputs:
        result['common_run_inputs'] = bind_common_run_inputs(frontier, offers, common['run_candidates'])
    return result


def pairs(rows):
    out={}
    for k,v in rows:
        require(k not in out,'Duplicate JSON key');out[k]=v
    return out


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('plan',type=Path);parser.add_argument('observations',type=Path)
    parser.add_argument('--plan-sha256',required=True);parser.add_argument('--bind-run-inputs', action='store_true',
            help='Compare the checked immediate input bindings of common run IDs')
    a=parser.parse_args()
    try:
        require(all(p.stat().st_size<=MAX_BYTES for p in (a.plan,a.observations)),'Input too large')
        data=[json.loads(p.read_text(encoding='utf8'),object_pairs_hook=pairs) for p in (a.plan,a.observations)]
        print(json.dumps(evaluate(*data,a.plan_sha256,bind_run_inputs=a.bind_run_inputs),indent=2,ensure_ascii=False,sort_keys=True));return 0
    except (ValueError,TypeError,KeyError,AttributeError,IndexError,OSError,RecursionError) as e:
        print(json.dumps({'status':'INVALID_INPUT','reason':str(e)},sort_keys=True));return 2

if __name__=='__main__':raise SystemExit(main())
