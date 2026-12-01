"""Project declared source coverage; no retrieval, authentication, or authority.

Counts revision keys, not search hits or alleged experiments. Source observations
must come from actual, authorized inspection or be explicitly reported as such.
This program checks their internal associations, not the truth of those records.
"""
import argparse
import copy
import hashlib
import json
import re
from collections import defaultdict
from pathlib import Path

KINDS = {'INDEXED', 'SEARCH_HIT', 'OPENED_TEXT', 'OPENED_ORIGINAL_BYTES',
         'CHECKED_CONTENT', 'UNAVAILABLE', 'OPENED_TEXT_RANGE'}
REQUIREMENTS = {'DISCOVERED', 'OPENED_TEXT', 'OPENED_ORIGINAL_BYTES', 'CHECKED_CONTENT'}
STOP_REASONS = {'EXHAUSTED_QUERY', 'CAP', 'PAGINATION_PENDING', 'ACCESS_UNAVAILABLE',
                'TIME_BOUNDARY', 'FILTER_BOUNDARY', 'NOT_STARTED', 'UNKNOWN'}
DIGEST = re.compile(r'[0-9a-f]{64}\Z')


def need(ok, message):
    if not ok:
        raise ValueError(message)


def nonempty(value, label):
    need(isinstance(value, str) and bool(value.strip()), f'missing {label}')
    return value


def records(value, label):
    need(isinstance(value, list) and all(isinstance(x, dict) for x in value),
         f'{label} must be a list of records')
    return value


def sha(value, label):
    need(isinstance(value, str) and DIGEST.fullmatch(value) is not None,
         f'invalid {label}')
    return value


def key(record):
    return (nonempty(record.get('source_id'), 'source_id'),
            nonempty(record.get('revision'), 'revision'))


def canonical_digest(obj):
    return hashlib.sha256(json.dumps(obj, ensure_ascii=False, sort_keys=True,
                                     separators=(',', ':'), allow_nan=False).encode()).hexdigest()


def extent(record):
    value = record.get('text_extent')
    if value is None:
        return None
    need(isinstance(value, dict), 'text_extent must be an object')
    rep = nonempty(value.get('representation_id'), 'representation_id')
    unit = nonempty(value.get('unit'), 'unit')
    total = value.get('total_units')
    need(type(total) is int and total > 0, 'invalid text extent')
    return {'representation_id': rep, 'unit': unit, 'total_units': total}


def span_union(spans, total):
    """Canonical union and complement of bounded half-open integer intervals."""
    merged = []
    for a, b in sorted(spans):
        if merged and a <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], b)
        else:
            merged.append([a,b])
    gaps = []
    cursor = 0
    for a,b in merged:
        if a > cursor:
            gaps.append([cursor,a])
        cursor = b
    if cursor < total:
        gaps.append([cursor,total])
    return merged, gaps, sum(b-a for a,b in merged)


def project(document):
    """Return a deterministic projection of a declared snapshot and observations."""
    need(isinstance(document, dict) and type(document.get('schema')) is int
         and document['schema'] == 1, 'schema 1 required')
    scope = nonempty(document.get('scope_id'), 'scope_id')
    snapshot = nonempty(document.get('snapshot_id'), 'snapshot_id')
    mode = document.get('denominator')
    need(mode in ('ENUMERATED', 'UNKNOWN'), 'invalid denominator mode')
    manifest = document.get('manifest_ref')
    if mode == 'ENUMERATED' or manifest is not None:
        nonempty(manifest, 'manifest_ref')
    required = document.get('required')
    need(isinstance(required, list) and bool(required) and
         all(isinstance(x, str) and x in REQUIREMENTS for x in required) and
         len(set(required)) == len(required), 'invalid required stages')
    check_id = document.get('check_id')
    if 'CHECKED_CONTENT' in required or check_id is not None:
        nonempty(check_id, 'check_id')
    surfaces = {}
    for s in records(document.get('surfaces'), 'surfaces'):
        sid = nonempty(s.get('surface_id'), 'surface_id')
        need(sid not in surfaces, 'duplicate surface_id')
        need(s.get('stop_reason') in STOP_REASONS, 'invalid surface stop_reason')
        surfaces[sid] = copy.deepcopy(s)
    targets = {}
    for t in records(document.get('targets'), 'targets'):
        k = key(t)
        need(k not in targets, 'duplicate target revision key')
        if 'expected_sha256' in t:
            sha(t['expected_sha256'], 'expected_sha256')
        extent(t)
        targets[k] = t
    events = {}
    grouped = defaultdict(list)
    outside = []
    for e in records(document.get('observations'), 'observations'):
        oid = nonempty(e.get('observation_id'), 'observation_id')
        need(oid not in events, 'duplicate observation_id')
        k = key(e)
        sid = nonempty(e.get('surface_id'), 'surface_id')
        need(sid in surfaces, 'undeclared observation surface')
        nonempty(e.get('locator'), 'locator')
        kind = e.get('kind')
        need(kind in KINDS, 'invalid observation kind')
        if kind == 'OPENED_ORIGINAL_BYTES':
            sha(e.get('sha256'), 'observed sha256')
        if kind == 'OPENED_TEXT_RANGE':
            nonempty(e.get('representation_id'), 'representation_id')
            a, b = e.get('start'), e.get('end')
            need(type(a) is int and type(b) is int and 0 <= a < b, 'invalid text range')
        if kind == 'CHECKED_CONTENT':
            nonempty(e.get('basis_id'), 'basis_id')
            nonempty(e.get('check_id'), 'check_id')
        if kind == 'UNAVAILABLE':
            nonempty(e.get('reason'), 'unavailability reason')
        events[oid] = e
        if k in targets:
            grouped[k].append(e)
        else:
            outside.append(oid)
    rows = []
    byte_groups = defaultdict(list)
    unadmitted_checks = []
    unadmitted_ranges = []
    totals = dict(known_targets=len(targets), discovered=0, opened_text=0,
                  original_bytes=0, checked_content=0, meets_required=0, partial_text=0,
                  identity_conflicts=0, observations_in_scope=sum(map(len, grouped.values())))
    for k, t in sorted(targets.items()):
        ee = sorted(grouped[k], key=lambda e: e['observation_id'])
        original = [e for e in ee if e['kind'] == 'OPENED_ORIGINAL_BYTES']
        digests = sorted({e['sha256'] for e in original})
        expected = t.get('expected_sha256')
        conflict = len(digests) > 1 or (expected is not None and any(h != expected for h in digests))
        ex = extent(t)
        text_events = [e for e in ee if e['kind'] == 'OPENED_TEXT']
        range_events = [e for e in ee if e['kind'] == 'OPENED_TEXT_RANGE']
        admitted_text = []
        for e in text_events:
            if ex is None or e.get('representation_id') == ex['representation_id']:
                admitted_text.append(e)
            else:
                unadmitted_ranges.append(e['observation_id'])
        admitted_text_ids = {e['observation_id'] for e in admitted_text}
        spans = []
        for e in range_events:
            if (ex is not None and e['representation_id'] == ex['representation_id']
                    and e['end'] <= ex['total_units']):
                spans.append((e['start'],e['end']))
            else:
                unadmitted_ranges.append(e['observation_id'])
        text_coverage = None
        if ex is not None:
            total = ex['total_units']
            if conflict:
                spans = []
            elif admitted_text:
                spans = [(0,total)]
            merged, gaps, covered = span_union(spans,total)
            text_coverage = dict(ex, covered_units=covered, covered_ranges=merged, missing_ranges=gaps)
        text_complete = bool(admitted_text) or (text_coverage is not None and not text_coverage['missing_ranges'])
        partial_text = bool(range_events) and not text_complete and not conflict
        checks = []
        for e in ee:
            if e['kind'] != 'CHECKED_CONTENT':
                continue
            basis = events.get(e['basis_id'])
            if (not conflict and check_id is not None and e['check_id'] == check_id
                    and basis is not None and key(basis) == k
                    and (basis['kind'] == 'OPENED_ORIGINAL_BYTES' or
                         basis['observation_id'] in admitted_text_ids)):
                checks.append(e)
            else:
                unadmitted_checks.append(e['observation_id'])
        discovery = any(e['kind'] in ('INDEXED','SEARCH_HIT','OPENED_TEXT','OPENED_TEXT_RANGE','OPENED_ORIGINAL_BYTES') for e in ee)
        stages = {'DISCOVERED': discovery, 'OPENED_TEXT': text_complete and not conflict,
                  'OPENED_ORIGINAL_BYTES': bool(original) and not conflict, 'CHECKED_CONTENT': bool(checks)}
        missing = sorted(s for s in required if not stages[s])
        meets = not conflict and not missing
        unavailable = [e['observation_id'] for e in ee if e['kind']=='UNAVAILABLE']
        if conflict:
            action = 'RECONCILE_REVISION'
        elif meets:
            action = 'NONE'
        elif (ex is not None and spans and not stages['OPENED_TEXT']
              and 'OPENED_ORIGINAL_BYTES' not in missing
              and ('OPENED_TEXT' in missing or ('CHECKED_CONTENT' in missing and not original))):
            action = 'FILL_TEXT_GAPS'
        elif unavailable and not (stages['OPENED_TEXT'] or stages['OPENED_ORIGINAL_BYTES']):
            action = 'RESOLVE_ACCESS'
        elif not discovery:
            action = 'DISCOVER_TARGET'
        elif 'OPENED_ORIGINAL_BYTES' in missing:
            action = 'OPEN_ORIGINAL_BYTES'
        elif 'OPENED_TEXT' in missing:
            action = 'FILL_TEXT_GAPS' if ex is not None and spans else 'OPEN_TEXT'
        elif 'CHECKED_CONTENT' in missing:
            action = 'CHECK_CONTENT' if (stages['OPENED_TEXT'] or stages['OPENED_ORIGINAL_BYTES']) else 'OPEN_FOR_REVIEW'
        else:
            action = 'DISCOVER_TARGET'
        identity = ('CONFLICT' if conflict else 'MATCHED_EXPECTED_DIGEST' if original and expected
                    else 'OBSERVED_DIGEST_UNPINNED' if original else 'NO_ORIGINAL_DIGEST')
        row = dict(source_id=k[0], revision=k[1], identity_status=identity,
                   expected_sha256=expected, observed_sha256=digests, stages=stages,
                   meets_required=meets, missing_required=missing, next_action=action,
                   text_coverage=text_coverage,
                   observation_ids=[e['observation_id'] for e in ee],
                   checked_content_ids=[e['observation_id'] for e in checks],
                   unavailable_observations=unavailable)
        rows.append(row)
        if stages['OPENED_ORIGINAL_BYTES']:
            byte_groups[digests[0]].append({'source_id': k[0], 'revision': k[1]})
        for field, stage in [('discovered','DISCOVERED'),('opened_text','OPENED_TEXT'),
                             ('original_bytes','OPENED_ORIGINAL_BYTES'),('checked_content','CHECKED_CONTENT')]:
            totals[field] += int(stages[stage])
        totals['meets_required'] += int(meets)
        totals['identity_conflicts'] += int(conflict)
        totals['partial_text'] += int(partial_text)
    totals['distinct_byte_digests'] = len(byte_groups)
    den = len(targets) if mode == 'ENUMERATED' else None
    fraction = {'numerator': totals['meets_required'], 'denominator': den} if den else None
    verdict = ('UNKNOWN_DENOMINATOR' if den is None else 'EMPTY_DECLARED_SET' if den == 0
               else 'COMPLETE_FOR_DECLARED_REQUIREMENTS' if totals['meets_required'] == den else 'PARTIAL')
    # Bind the declared universe and the purpose, independently of row ordering.
    universe = {'scope_id': scope, 'snapshot_id': snapshot, 'denominator': mode,
                'manifest_ref': manifest, 'required': sorted(required), 'check_id': check_id,
                'targets': [dict(source_id=k[0], revision=k[1], expected_sha256=t.get('expected_sha256'), text_extent=extent(t))
                            for k,t in sorted(targets.items())], 'surface_ids': sorted(surfaces)}
    return dict(scope_id=scope, snapshot_id=snapshot, universe_sha256=canonical_digest(universe),
                denominator=den, required=sorted(required), check_id=check_id,
                observation_set_sha256=canonical_digest({'surfaces':[surfaces[s] for s in sorted(surfaces)],
                                                         'observations':[events[e] for e in sorted(events)]}),
                required_fraction=fraction, verdict=verdict, counts=totals, rows=rows,
                byte_groups=dict(sorted(byte_groups.items())),
                outside_candidate_set=sorted(outside), unadmitted_checks=sorted(unadmitted_checks),
                unadmitted_ranges=sorted(unadmitted_ranges),
                surfaces=[surfaces[sid] for sid in sorted(surfaces)],
                limitation='Declared observation consistency only; no authentication, live retrieval, claim verification, or experiment-independence proof.')


def unique_keys(pairs):
    result = {}
    for k, v in pairs:
        need(k not in result, 'duplicate JSON member: ' + k)
        result[k] = v
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', type=Path)
    args = parser.parse_args()
    try:
        d = json.loads(args.input.read_text(encoding='utf-8'), object_pairs_hook=unique_keys)
        print(json.dumps(project(d), ensure_ascii=False, indent=2, allow_nan=False))
    except (ValueError, TypeError, KeyError, OSError) as e:
        parser.exit(2, 'ERROR: ' + str(e) + '\n')


if __name__ == '__main__':
    main()
