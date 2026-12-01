#!/usr/bin/env python3
"""Project a finite, already-admitted authorization history, never grant access.

Strict JSON, explicit action atoms, one named parent per delegated grant, and
current per-action review. No authentication, connector calls or side effects.
"""
import argparse
import hashlib
import json
import re
from pathlib import Path


BOUNDARY = ('Conditional projection of supplied reconciled records only; '
            'no source authentication, actual permission, or execution claim.')


def need(ok, message):
    if not ok:
        raise ValueError(message)


def fields(obj, expected, label):
    need(type(obj) is dict and set(obj) == set(expected), f'{label}: unexpected or missing fields')


def string(value, label):
    need(type(value) is str and bool(value) and value == value.strip(), f'{label}: nonblank exact string required')
    return value


def integer(value, label):
    need(type(value) is int and value >= 0, f'{label}: nonnegative integer required')
    return value


def string_set(value, label, nonempty=False):
    need(type(value) is list and (not nonempty or bool(value)), f'{label}: list required')
    vals = [string(v, label) for v in value]
    need(len(vals) == len(set(vals)), f'{label}: duplicate member')
    return set(vals)


def strict_loads(text):
    def pairs(items):
        result = {}
        for key, value in items:
            need(key not in result, f'duplicate JSON key: {key}')
            result[key] = value
        return result

    def reject_constant(value):
        raise ValueError('nonfinite JSON constant: ' + value)

    return json.loads(text, object_pairs_hook=pairs, parse_constant=reject_constant)


def context_sha256(packet, atom):
    """Digest exact normalized, relevant admitted records through the cutoff.

    This associates a review with its input, not with authentic human consent.
    Full matching event records are retained conservatively, including sources.
    """
    context = dict(schema=packet['schema'], subject=packet['subject'],
                   as_of=packet['as_of'], action_id=atom, action=packet['actions'][atom],
                   events=[e for e in packet['events']
                           if e['seq'] <= packet['as_of'] and atom in e['actions']])
    encoded = json.dumps(context, sort_keys=True, separators=(',', ':'), ensure_ascii=False).encode('utf-8')
    return hashlib.sha256(encoded).hexdigest()


def digest(value, label):
    need(type(value) is str and re.fullmatch(r'[0-9a-f]{64}', value) is not None,
         f'{label}: lowercase SHA-256 required')
    return value


def chain_for(gid, grants):
    """Parents were required to exist earlier in the ordered record."""
    result = []
    while gid is not None:
        result.append(gid)
        gid = grants[gid]['parent']
    return result


def permanent_limits(chain, atom, cutoff, grants, revokes):
    expired = [gid for gid in chain if grants[gid]['expires_at'] is not None
               and grants[gid]['expires_at'] <= cutoff]
    revoked = [rid for gid in chain for seq, rid in revokes.get((gid, atom), [])
               if seq <= cutoff]
    return expired, revoked


def project(packet):
    fields(packet, ('schema','actions','events','subject','as_of','requested','conditions','reviews'), 'packet')
    need(type(packet['schema']) is int and packet['schema'] == 1, 'unsupported schema')
    subject = string(packet['subject'], 'subject')
    cutoff = integer(packet['as_of'], 'as_of')
    actions = packet['actions']
    need(type(actions) is dict and bool(actions), 'actions: nonempty object required')
    identity_fields = ('account','workspace','resource','revision','operation')
    identities = set()
    for atom, descriptor in actions.items():
        string(atom, 'action id')
        fields(descriptor, identity_fields, f'action {atom}')
        identity = tuple(string(descriptor[k], f'{atom}.{k}') for k in identity_fields)
        need(identity not in identities, 'duplicate exact action identity; normalize aliases first')
        identities.add(identity)
    requested = string_set(packet['requested'], 'requested', nonempty=True)
    need(requested <= actions.keys(), 'requested: unknown action')
    need(type(packet['events']) is list, 'events: list required')
    grants, revokes, sources = {}, {}, {}
    last = -1
    for event in packet['events']:
        need(type(event) is dict, 'event: object required')
        kind = event.get('kind')
        common = ('kind','id','seq','issuer','actions','source')
        if kind == 'grant':
            fields(event, common + ('recipient','parent','delegable','expires_at','requires'), 'grant')
        elif kind == 'revoke':
            fields(event, common + ('target',), 'revocation')
        else:
            raise ValueError('unknown event kind; reconcile unsupported semantics outside helper')
        gid = string(event['id'], 'event id')
        seq = integer(event['seq'], 'event seq')
        need(seq > last and gid not in sources, 'events: unique IDs and strictly increasing seq required')
        last = seq
        issuer = string(event['issuer'], 'issuer')
        sources[gid] = string(event['source'], 'source locator')
        atoms = string_set(event['actions'], 'event actions', nonempty=True)
        need(atoms <= actions.keys(), 'event references unknown action')
        if kind == 'grant':
            string(event['recipient'], 'recipient')
            delegable = string_set(event['delegable'], 'delegable')
            need(delegable <= atoms, 'delegable scope exceeds grant')
            string_set(event['requires'], 'requires')
            if event['expires_at'] is not None:
                need(integer(event['expires_at'], 'expires_at') > seq, 'grant already expired at issuance')
            parent = event['parent']
            if parent is not None:
                string(parent, 'parent')
                need(parent in grants, 'named earlier parent grant required')
                pg = grants[parent]
                need(pg['recipient'] == issuer, 'issuer does not hold named parent grant')
                need(atoms <= set(pg['delegable']), 'delegated scope exceeds parent delegation')
                chain = chain_for(parent, grants)
                for atom in atoms:
                    expired, revoked = permanent_limits(chain, atom, seq, grants, revokes)
                    need(not expired and not revoked, 'delegation issued after parent support ended')
            grants[gid] = event
        else:
            target = string(event['target'], 'revocation target')
            need(target in grants, 'revocation requires named earlier grant')
            need(grants[target]['issuer'] == issuer, 'revoker differs from issuer; reconcile authority outside helper')
            need(atoms <= set(grants[target]['actions']), 'revocation exceeds target scope')
            for atom in atoms:
                revokes.setdefault((target, atom), []).append((seq, gid))

    # Explicit externally reconciled applicability review, not a proof of completeness.
    reviews = packet['reviews']
    need(type(reviews) is dict and set(reviews) <= requested, 'reviews: only requested actions')
    for atom, review in reviews.items():
        fields(review, ('subject','as_of','state','source','context_sha256'), f'review {atom}')
        digest(review['context_sha256'], 'review context_sha256')
        string(review['subject'], 'review subject'); integer(review['as_of'], 'review as_of')
        string(review['source'], 'review source')
        need(review['state'] in ('CLEAR','UNRESOLVED','EXCLUDED'), 'invalid review state')

    # Conditions belong to an exact grant, atom, consumer and cutoff. No reuse by label.
    conditions = packet['conditions']
    need(type(conditions) is list, 'conditions: list required')
    observed = {}
    for obs in conditions:
        fields(obs, ('grant','action','condition','subject','as_of','state','source','context_sha256'), 'condition observation')
        binding = digest(obs['context_sha256'], 'condition context_sha256')
        gid = string(obs['grant'], 'condition grant')
        atom = string(obs['action'], 'condition action')
        name = string(obs['condition'], 'condition name')
        consumer = string(obs['subject'], 'condition subject')
        at = integer(obs['as_of'], 'condition as_of')
        string(obs['source'], 'condition source')
        need(gid in grants and atom in grants[gid]['actions'] and name in grants[gid]['requires'], 'condition has no named grant/action/requirement')
        need(at >= grants[gid]['seq'], 'condition observation predates grant')
        need(obs['state'] in ('SATISFIED','UNSATISFIED','UNKNOWN'), 'invalid condition state')
        key = (gid, atom, name, consumer, at, binding)
        need(key not in observed, 'duplicate condition observation; reconcile conflict first')
        observed[key] = obs

    results = {}
    for atom in packet['requested']:
        binding = context_sha256(packet, atom)
        active, inactive, conditional, evidence, used_conditions = [], [], [], {}, []
        for gid, grant in grants.items():
            if grant['seq'] > cutoff or grant['recipient'] != subject or atom not in grant['actions']:
                continue
            chain = chain_for(gid, grants)
            expired, revoked = permanent_limits(chain, atom, cutoff, grants, revokes)
            evidence.update({ref: sources[ref] for ref in chain + revoked})
            if expired or revoked:
                inactive.append(dict(chain=chain, expired_grants=expired, revocations=revoked))
                continue
            gaps = []
            for ref in chain:
                for name in grants[ref]['requires']:
                    obs = observed.get((ref, atom, name, subject, cutoff, binding))
                    if obs is not None and obs not in used_conditions:
                        used_conditions.append(dict(obs))
                    if obs is None or obs['state'] != 'SATISFIED':
                        gaps.append(dict(grant=ref, condition=name,
                                         state='NOT_OBSERVED' if obs is None else obs['state'],
                                         source=None if obs is None else obs['source']))
            if gaps:
                conditional.append(dict(chain=chain, condition_gaps=gaps))
            else:
                active.append(chain)

        review = reviews.get(atom)
        review_bound = bool(review and review['subject'] == subject and review['as_of'] == cutoff and review['context_sha256'] == binding)
        if not review_bound or review['state'] == 'UNRESOLVED':
            status = 'UNRESOLVED'
        elif review['state'] == 'EXCLUDED':
            status = 'EXPLICITLY_EXCLUDED'
        elif active:
            status = 'RECORDED_IN_SCOPE'
        elif conditional:
            status = 'UNRESOLVED'
        elif inactive:
            status = 'REVOKED_OR_EXPIRED'
        else:
            status = 'NO_MATCHING_RECORD'
        results[atom] = dict(action=dict(actions[atom]), status=status, context_sha256=binding,
                             review=None if review is None else dict(review), review_bound=review_bound,
                             active_supports=active, inactive_supports=inactive,
                             conditional_supports=conditional, condition_observations=used_conditions,
                             evidence_sources=evidence)
    return dict(schema=1, subject=subject, as_of=cutoff, results=results,
                host_permission_state='NOT_CHECKED', execution_state='NOT_EXECUTED', boundary=BOUNDARY)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('packet', type=Path)
    args = parser.parse_args()
    try:
        result = project(strict_loads(args.packet.read_text(encoding='utf-8')))
    except (ValueError, OSError, RecursionError) as exc:
        parser.exit(2, f'ERROR: {exc}\n')
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == '__main__':
    main()
