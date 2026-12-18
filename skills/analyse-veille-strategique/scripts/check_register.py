#!/usr/bin/env python3
"""Offline structural and optional V1.1 declared-record checker.
No external access, source authentication or factual verification.
"""
import argparse
import json
import re
from datetime import date
from pathlib import Path
from check_intelligence import check_extension, empty_report

ACCESS = {'inspected', 'metadata_only', 'unavailable', 'synthetic'}
CLAIM = {'observed', 'reported', 'inferred', 'hypothetical', 'contradicted', 'unknown'}
EVIDENCE = {'unknown', 'weak', 'moderate', 'strong'}
ACTIONS = {'verify', 'monitor', 'prototype', 'pilot', 'commit', 'defer', 'stop'}
AUTH = {'proposed', 'authorized', 'not_required', 'blocked'}
STATUS = {'proposed', 'authorized', 'executed', 'verified', 'blocked'}


def _check_base(doc):
    errors, warnings = [], []

    def nonempty(row, field, tag):
        val = row.get(field)
        if not isinstance(val, str) or not val.strip():
            errors.append(f'{tag}: missing/non-text {field}')
            return False
        return True

    def enum(row, field, allowed, tag):
        val = row.get(field)
        if not isinstance(val, str) or val not in allowed:
            errors.append(f'{tag}: invalid {field}')

    def rows(key):
        val = doc.get(key)
        if not isinstance(val, list):
            errors.append(f'{key}: expected array')
            return {}
        index = {}
        for i, row in enumerate(val):
            tag = f'{key}[{i}]'
            if not isinstance(row, dict):
                errors.append(f'{tag}: expected object')
                continue
            if not nonempty(row, 'id', tag):
                continue
            ident = row['id']
            if ident in index:
                errors.append(f'{tag}: duplicate id {ident}')
                continue
            index[ident] = row
        return index

    def refs(row, field, index, tag):
        raw = row.get(field)
        if not isinstance(raw, list) or not all(isinstance(v, str) and v.strip() for v in raw):
            errors.append(f'{tag}: {field} must be an array of nonempty IDs')
            return []
        if len(set(raw)) != len(raw):
            errors.append(f'{tag}: duplicate {field} references')
        for ref in raw:
            if ref not in index:
                errors.append(f'{tag}: unknown {field} id {ref}')
        return [index[ref] for ref in raw if ref in index]

    def read_date(row, field, tag):
        if field not in row:
            errors.append(f'{tag}: missing {field} (use null if unknown)')
            return None
        val = row[field]
        if val is None:
            return None
        if isinstance(val, str) and re.fullmatch(r'\d{4}-\d{2}-\d{2}', val):
            try:
                return date.fromisoformat(val)
            except ValueError:
                pass
        errors.append(f'{tag}: invalid {field}, expected YYYY-MM-DD or null')
        return None

    if not isinstance(doc, dict):
        return {'errors': ['root: expected object'], 'warnings': [], 'counts': {}}
    sources, signals, decisions = (rows(k) for k in ('sources', 'signals', 'decisions'))
    for ident, row in sources.items():
        tag = f'source {ident}'
        for field in ('title', 'locator', 'origin'):
            nonempty(row, field, tag)
        enum(row, 'access', ACCESS, tag)
        pub = read_date(row, 'published', tag)
        ret = read_date(row, 'retrieved', tag)
        if pub and ret and pub > ret:
            errors.append(f'{tag}: published after retrieval; review dates')
        if row.get('access') == 'inspected' and ret is None:
            warnings.append(f'{tag}: inspected source without retrieval date')
    for ident, row in signals.items():
        tag = f'signal {ident}'
        for field in ('axis', 'claim', 'rationale', 'limits'):
            nonempty(row, field, tag)
        enum(row, 'status', CLAIM, tag)
        enum(row, 'evidence', EVIDENCE, tag)
        linked = refs(row, 'sources', sources, tag)
        inspected = [s for s in linked if s.get('access') == 'inspected']
        if row.get('status') == 'observed' and not inspected:
            errors.append(f'{tag}: observed claim has no inspected source')
        if row.get('evidence') == 'strong' and not inspected:
            errors.append(f'{tag}: strong evidence requires an inspected source')
        if row.get('status') in ('observed', 'reported') and not linked:
            errors.append(f'{tag}: observed/reported claim requires a source link')
        origins = {s.get('origin') for s in linked if isinstance(s.get('origin'), str)}
        if len(linked) > 1 and len(origins) < len(linked):
            warnings.append(f'{tag}: shared source origin; do not count as independent support')
        scores = [row.get(k) for k in ('impact', 'urgency', 'priority')]
        if any(k not in row for k in ('impact', 'urgency', 'priority')):
            errors.append(f'{tag}: missing score fields; use null for unscored')
        if scores == [None, None, None]:
            continue
        i, u, p = scores
        if not (type(i) is int and 1 <= i <= 5 and type(u) is int and 1 <= u <= 5 and type(p) is int):
            errors.append(f'{tag}: invalid scores; use integers 1..5 and their product, or all null')
        elif p != i*u:
            errors.append(f'{tag}: priority {p} != {i}*{u}')
    for ident, row in decisions.items():
        tag = f'decision {ident}'
        for field in ('owner', 'review', 'criterion', 'rationale'):
            nonempty(row, field, tag)
        enum(row, 'action', ACTIONS, tag)
        enum(row, 'authorization', AUTH, tag)
        enum(row, 'status', STATUS, tag)
        linked = refs(row, 'signals', signals, tag)
        if not linked:
            errors.append(f'{tag}: no valid signal links')
        if row.get('action') == 'commit':
            weak = any(s.get('evidence') in ('unknown', 'weak') or s.get('status') in ('hypothetical', 'contradicted', 'unknown') for s in linked)
            if weak:
                override = row.get('override_reason')
                if not isinstance(override, str) or not override.strip():
                    errors.append(f'{tag}: commitment based on weak/unresolved signal; verify or document override')
                else:
                    warnings.append(f'{tag}: override recorded; not evidence or authorization')
        status, auth = row.get('status'), row.get('authorization')
        if status == 'authorized' and auth != 'authorized':
            errors.append(f'{tag}: authorized status conflicts with authorization')
        if status in ('executed', 'verified'):
            if auth not in ('authorized', 'not_required'):
                errors.append(f'{tag}: execution lacks appropriate authorization status')
            if row.get('action') == 'commit' and auth != 'authorized':
                errors.append(f'{tag}: executed commitment requires explicit authorization status')
            nonempty(row, 'execution_evidence', tag)
        if status == 'verified':
            nonempty(row, 'verification_evidence', tag)
    return {'errors': errors, 'warnings': warnings,
            'counts': {'sources': len(sources), 'signals': len(signals), 'decisions': len(decisions)}}


def check(doc):
    """Preserve the V1.0 checks; add an explicit, optional V1.1 report."""
    result = _check_base(doc)
    if result['errors']:
        result['advanced'] = empty_report('BLOCKED_BASE_ERRORS')
        return result
    errors, warnings, advanced = check_extension(doc)
    result['errors'].extend(errors)
    result['warnings'].extend(warnings)
    result['advanced'] = advanced
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('register', type=Path)
    args = parser.parse_args()
    try:
        data = json.loads(args.register.read_text(encoding='utf-8-sig'))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        print(json.dumps({'errors': [str(exc)], 'warnings': []}, ensure_ascii=False))
        return 2
    result = check(data)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 1 if result['errors'] else 0


if __name__ == '__main__':
    raise SystemExit(main())
