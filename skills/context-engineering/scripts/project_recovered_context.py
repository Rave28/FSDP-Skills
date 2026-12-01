#!/usr/bin/env python3
"""Select a consumer-bound closure from an independently pinned recovery report.

This read-only adapter works on declared v1 recovery records. It preserves source
and event identity, not authenticated authority, semantic sufficiency or native
context delivery. No retrieval, dispatch, installation or publication.
"""
import argparse
import hashlib
import json
import re
from pathlib import Path

MAX_BYTES = 32 * 1024 * 1024
MAX_SLOTS = 256
MAX_RECORDS = 2048
EVIDENCE = {'OWNER_DIRECTION_COPY', 'SOURCE_REPORTED', 'ASSISTANT_REPORTED',
            'LOCAL_CHECKED', 'MANUALLY_PROJECTED', 'SYNTHETIC'}
SCOPE = {'project_id', 'branch_id', 'target_segment', 'target_through', 'goal_revision'}


class Invalid(ValueError):
    pass


def need(ok, message):
    if not ok:
        raise Invalid(message)


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':'),
                                     ensure_ascii=False, allow_nan=False).encode('utf-8')).hexdigest()


def is_hash(value):
    return isinstance(value, str) and re.fullmatch('[0-9a-f]{64}', value) is not None


def text(value):
    return isinstance(value, str) and 0 < len(value) <= 4096 and bool(value.strip())


def fields(value, expected):
    return isinstance(value, dict) and set(value) == set(expected)


def valid_scope(value):
    return (fields(value, SCOPE) and type(value['target_through']) is int
            and value['target_through'] > 0
            and all(text(value[k]) for k in SCOPE - {'target_through'}))


def version(value):
    return isinstance(value, dict) and type(value.get('schema_version')) is int and value['schema_version'] == 1


def names(value, limit):
    return (isinstance(value, list) and 0 < len(value) <= limit
            and all(text(v) for v in value) and len(set(value)) == len(value))


def load(path):
    with Path(path).open('rb') as handle:
        raw = handle.read(MAX_BYTES + 1)
    need(len(raw) <= MAX_BYTES, 'input too large')
    def unique(pairs):
        out = {}
        for key, value in pairs:
            need(key not in out, 'duplicate JSON key')
            out[key] = value
        return out
    def bad(_):
        raise Invalid('nonfinite JSON')
    return json.loads(raw.decode('utf-8'), object_pairs_hook=unique, parse_constant=bad)


def project(contract, report, contract_pin, report_pin):
    """Compare independent typed-JSON pins, then traverse only declared roots.

    The caller establishes the report's current applicability and the semantic
    receiving requirements before invoking this function. Null event pin means
    a current declared record may be selected, not that any record is sufficient.
    """
    need(is_hash(contract_pin) and digest(contract) == contract_pin, 'consumer contract pin mismatch')
    need(is_hash(report_pin) and digest(report) == report_pin, 'recovery report pin mismatch')
    need(version(contract) and fields(contract, {'schema_version', 'scope', 'consumer',
                                                  'required_slots', 'admitted_slots'}), 'invalid consumer contract')
    need(valid_scope(contract['scope']) and text(contract['consumer']), 'invalid receiving scope or consumer')
    roots, policies = contract['required_slots'], contract['admitted_slots']
    need(names(roots, MAX_SLOTS) and isinstance(policies, dict) and len(policies) <= MAX_SLOTS
         and set(roots) <= set(policies), 'required slots must be separately admitted')
    for name, policy in policies.items():
        need(text(name) and fields(policy, {'event_sha256', 'allowed_evidence'}), 'invalid slot policy')
        need(policy['event_sha256'] is None or is_hash(policy['event_sha256']), 'invalid expected event pin')
        allowed = policy['allowed_evidence']
        need(names(allowed, len(EVIDENCE)) and set(allowed) <= EVIDENCE, 'invalid allowed evidence')
    need(version(report) and report.get('status') == 'DECLARED_PROJECTION_RECOVERED_OR_SCOPED_GAPS'
         and valid_scope(report.get('scope')), 'unsupported recovery report')
    slots, records = report.get('slots'), report.get('records')
    need(isinstance(slots, dict) and len(slots) <= MAX_SLOTS and isinstance(records, dict)
         and len(records) <= MAX_RECORDS, 'unsupported report bounds')
    base = {'schema_version': 1, 'contract_sha256': contract_pin, 'report_sha256': report_pin,
            'semantic_sufficiency_verified': False, 'authority_verified': False,
            'action_authorized': False, 'native_delivery_verified': False}
    def hold(reason, slot=None):
        return dict(base, status='REVIEW_REQUIRED', reason=reason, affected_slot=slot,
                    packet=None, payload_sha256=None)
    if digest(contract['scope']) != digest(report['scope']):
        return hold('SCOPE_CHANGED')
    selected, visiting = {}, set()

    class Unresolved(Exception):
        def __init__(self, reason, slot):
            self.reason, self.slot = reason, slot

    def visit(name, expected_record=None):
        def check(ok, reason):
            if not ok:
                raise Unresolved(reason, name)
        check(name in policies, 'DEPENDENCY_NOT_DECLARED')
        check(name not in visiting, 'DEPENDENCY_CYCLE')
        slot = slots.get(name)
        check(isinstance(slot, dict) and slot.get('status') == 'RECOVERED', 'SLOT_NOT_RECOVERED')
        rid = slot.get('record_id')
        check(text(rid) and (expected_record is None or rid == expected_record), 'DEPENDENCY_RECORD_CHANGED')
        if name in selected:
            return
        row = records.get(rid)
        check(isinstance(row, dict) and row.get('slot') == name and row.get('admission') == 'EXACT_SOURCE_SPAN'
              and row.get('mode') == 'SET', 'RECORD_NOT_EXACT_CURRENT_SET')
        for key in ('event_sha256', 'source_sha256', 'declared_evidence', 'value'):
            check(key in row and key in slot and digest(row[key]) == digest(slot[key]), 'SLOT_RECORD_MISMATCH')
        check(is_hash(row['event_sha256']) and is_hash(row['source_sha256'])
              and is_hash(row.get('excerpt_sha256')) and text(row.get('source_ref')), 'SOURCE_BINDING_MISSING')
        span = row.get('span')
        check(isinstance(span, list) and len(span) == 2 and all(type(n) is int for n in span)
              and 0 < span[0] <= span[1], 'SOURCE_SPAN_MISSING')
        policy = policies[name]
        check(policy['event_sha256'] is None or row['event_sha256'] == policy['event_sha256'], 'EVENT_PIN_MISMATCH')
        check(row['declared_evidence'] in policy['allowed_evidence'], 'EVIDENCE_KIND_NOT_ADMITTED')
        deps = row.get('requires')
        check(isinstance(deps, dict) and len(deps) <= MAX_SLOTS
              and all(text(k) and text(v) for k, v in deps.items()), 'INVALID_DEPENDENCY_MAP')
        visiting.add(name)
        for dep, required_id in sorted(deps.items()):
            visit(dep, required_id)
        visiting.remove(name)
        # A minimal, typed packet: no original excerpts or unrelated history.
        selected[name] = dict(record_id=rid, **{key: row[key] for key in (
            'value', 'event_sha256', 'source_sha256', 'source_ref', 'span',
            'excerpt_sha256', 'declared_evidence', 'requires')})

    try:
        for name in sorted(roots):
            visit(name)
    except Unresolved as err:
        return hold(err.reason, err.slot)
    packet = {'schema_version': 1, 'consumer': contract['consumer'], 'scope': contract['scope'],
              'contract_sha256': contract_pin, 'required_slots': sorted(roots),
              'slots': {name: selected[name] for name in sorted(selected)}}
    return dict(base, status='DECLARED_PROJECTION_READY', reason=None, affected_slot=None,
                packet=packet, payload_sha256=digest(packet))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('contract', type=Path)
    parser.add_argument('report', type=Path)
    parser.add_argument('--contract-sha256', required=True)
    parser.add_argument('--report-sha256', required=True)
    args = parser.parse_args()
    try:
        out = project(load(args.contract), load(args.report), args.contract_sha256, args.report_sha256)
        print(json.dumps(out, ensure_ascii=False, sort_keys=True, indent=2))
        return 0 if out['status'] == 'DECLARED_PROJECTION_READY' else 1
    except (ValueError, TypeError, KeyError, OSError, RecursionError, OverflowError) as exc:
        print(json.dumps({'status': 'INVALID_INPUT', 'reason': str(exc)}))
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
