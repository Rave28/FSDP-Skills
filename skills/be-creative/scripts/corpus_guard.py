#!/usr/bin/env python3
"""Offline JSONL schema/lineage guard. No semantic or provenance attestation."""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import re
import sys
import unicodedata

FIELDS = {'id', 'text', 'family_id', 'root_seed_ids', 'parent_ids',
          'generation_round', 'split', 'source_kind', 'label_status', 'label',
          'evidence_refs', 'generator'}
SPLITS = {'unassigned', 'train', 'dev', 'test'}


def exact_key(text):
    # Preserve case/symbols: A and a can have different mathematical meanings.
    return ' '.join(unicodedata.normalize('NFC', text).split())


def tokens(text):
    return set(re.findall(r'\w+', unicodedata.normalize('NFC', text).casefold()))


def _object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f'duplicate JSON key: {key}')
        result[key] = value
    return result


def _constant(value):
    raise ValueError(f'non-finite JSON value: {value}')


def load_rows(path):
    return parse_rows(Path(path).read_bytes())


def parse_rows(raw):
    rows = []
    for i, line in enumerate(raw.decode('utf-8').splitlines(), 1):
        if not line.strip():
            raise ValueError(f'blank JSONL line: {i}')
        try:
            rows.append(json.loads(line, object_pairs_hook=_object,
                                   parse_constant=_constant))
        except ValueError as exc:
            raise ValueError(f'line {i}: {exc}') from exc
    if not rows:
        raise ValueError('empty corpus')
    return rows


def _string(value):
    return isinstance(value, str) and bool(value.strip())


def _strings(value, nonempty=False):
    return (isinstance(value, list) and (bool(value) or not nonempty)
            and all(_string(v) for v in value) and len(set(value)) == len(value))


def groups(rows):
    """Connected components under declared family OR shared root ancestry."""
    parent = list(range(len(rows)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    seen = {}
    for i, row in enumerate(rows):
        keys = [('family', row['family_id'])]
        keys += [('root', root) for root in row['root_seed_ids']]
        for key in keys:
            if key in seen:
                parent[find(i)] = find(seen[key])
            else:
                seen[key] = i
    result = defaultdict(list)
    for i in range(len(rows)):
        result[find(i)].append(i)
    return list(result.values())


def audit(rows, near_threshold=0.85, near_limit=2000):
    if not 0 <= near_threshold <= 1:
        raise ValueError('near threshold must lie in [0,1]')
    errors, warnings = [], []
    report = {'schema_version': 1, 'rows': len(rows), 'errors': errors,
              'warnings': warnings, 'scope': 'declared schema/lineage and lexical checks only'}
    if not rows:
        errors.append('empty corpus')
        report['status'] = 'FAIL'
        return report
    for i, row in enumerate(rows):
        prefix = f'row {i+1}'
        if not isinstance(row, dict) or set(row) != FIELDS:
            errors.append(f'{prefix}: schema keys must exactly match version 1')
            continue
        for field in ('id', 'text', 'family_id'):
            if not _string(row[field]):
                errors.append(f'{prefix}: invalid {field}')
        for field in ('root_seed_ids', 'parent_ids', 'evidence_refs'):
            if not _strings(row[field], nonempty=(field == 'root_seed_ids')):
                errors.append(f'{prefix}: invalid {field}')
        if type(row['generation_round']) is not int or row['generation_round'] < 0:
            errors.append(f'{prefix}: generation_round must be a nonnegative integer')
        if not isinstance(row['split'], str) or row['split'] not in SPLITS:
            errors.append(f'{prefix}: invalid split')
        if row['source_kind'] not in ('seed', 'synthetic'):
            errors.append(f'{prefix}: invalid source_kind')
        if row['label_status'] not in ('verified', 'unverified', 'not_applicable'):
            errors.append(f'{prefix}: invalid label_status')
        if row['label_status'] == 'verified' and (
                row['label'] is None or not row['evidence_refs']):
            errors.append(f'{prefix}: verified label lacks label/evidence_refs')
        if row['label_status'] == 'not_applicable' and row['label'] is not None:
            errors.append(f'{prefix}: not_applicable must have null label')
        meta = row['generator']
        if (not isinstance(meta, dict) or set(meta) != {'model', 'prompt_id', 'run_id'}
                or not all(_string(v) for v in meta.values())):
            errors.append(f'{prefix}: invalid generator metadata')
        try:
            json.dumps(row, allow_nan=False)
        except (ValueError, TypeError):
            errors.append(f'{prefix}: invalid/non-finite JSON value')
    if errors:
        report['status'] = 'FAIL'
        return report
    indexed = {}
    texts = {}
    for row in rows:
        rid = row['id']
        if rid in indexed:
            errors.append(f'duplicate id: {rid}')
        indexed[rid] = row
        key = exact_key(row['text'])
        if key in texts:
            errors.append(f'exact duplicate text: {texts[key]}, {rid}')
        texts[key] = rid
    for row in rows:
        rid = row['id']
        if row['source_kind'] == 'seed':
            if (row['generation_round'] != 0 or row['parent_ids']
                    or row['root_seed_ids'] != [rid]):
                errors.append(f'{rid}: invalid seed ancestry')
        else:
            if row['generation_round'] == 0 or not row['parent_ids']:
                errors.append(f'{rid}: synthetic row needs positive round and parents')
            expected = set()
            for pid in row['parent_ids']:
                if pid not in indexed:
                    errors.append(f'{rid}: missing parent {pid}')
                    continue
                ancestor = indexed[pid]
                if ancestor['generation_round'] >= row['generation_round']:
                    errors.append(f'{rid}: parent {pid} is not from an earlier round')
                expected.update(ancestor['root_seed_ids'])
            if expected != set(row['root_seed_ids']):
                errors.append(f'{rid}: roots differ from parent-root union')
        for root in row['root_seed_ids']:
            if root not in indexed or indexed[root]['source_kind'] != 'seed':
                errors.append(f'{rid}: root is not an actual seed: {root}')
    components = groups(rows)
    for component in components:
        splits = {rows[i]['split'] for i in component}
        if len(splits) > 1:
            errors.append('split leakage or partially assigned component: '
                          + ', '.join(rows[i]['id'] for i in component))
    counts = Counter(r['split'] for r in rows)
    labels = Counter(r['label_status'] for r in rows)
    report.update(splits=dict(counts), label_status=dict(labels),
                  declared_lineage_groups=len(components),
                  declared_families=len({r['family_id'] for r in rows}),
                  exact_unique_texts=len(texts))
    if labels['unverified']:
        warnings.append(f'{labels["unverified"]} labels unverified; not supervised ground truth')
    if any(r['label_status'] == 'verified' for r in rows):
        warnings.append('verified status and evidence_refs are declarations; inspect the artifacts')
    if counts['unassigned']:
        warnings.append('unassigned rows remain; splits are not frozen')
    else:
        for split in ('train', 'dev', 'test'):
            if not counts[split]:
                warnings.append(f'empty split: {split}; obtain independent families')
        if max(counts.values()) / len(rows) > 0.95:
            warnings.append('more than 95% of rows in one split')
    near_pairs = []
    near_pair_count = 0
    if len(rows) > near_limit:
        warnings.append(f'near-duplicate scan skipped above {near_limit} rows; semantic review required')
        report['near_scan'] = 'skipped'
    else:
        lex = [tokens(row['text']) for row in rows]
        for i in range(len(rows)):
            for j in range(i):
                union = lex[i] | lex[j]
                similarity = len(lex[i] & lex[j]) / len(union) if union else 0
                if similarity >= near_threshold:
                    near_pair_count += 1
                    if len(near_pairs) < 200:
                        near_pairs.append({'ids': [rows[j]['id'], rows[i]['id']],
                                           'lexical_jaccard': similarity})
        report['near_scan'] = 'complete'
    report['lexical_near_pairs'] = near_pairs
    report['lexical_near_pair_count'] = near_pair_count if report['near_scan'] == 'complete' else None
    report['near_pairs_truncated'] = near_pair_count > len(near_pairs)
    if near_pair_count:
        warnings.append(f'{near_pair_count} lexical near pairs (first 200 shown); '
                        'review semantic family assignments')
    report['status'] = 'FAIL' if errors else 'PASS_WITH_LIMITATIONS'
    return report


def split_rows(rows, seed=42):
    report = audit(rows, near_limit=0)
    if report['errors']:
        raise ValueError('cannot split invalid corpus: ' + '; '.join(report['errors']))
    if any(row['split'] != 'unassigned' for row in rows):
        raise ValueError('split refuses already assigned rows; preserve frozen splits')
    result = [dict(row) for row in rows]
    for component in groups(rows):
        # Content-independent stable group key, independent of row order.
        key = json.dumps([seed, sorted(rows[i]['id'] for i in component)],
                         ensure_ascii=False, separators=(',', ':')).encode('utf-8')
        bucket = int.from_bytes(hashlib.sha256(key).digest()[:8], 'big') / 2**64
        split = 'train' if bucket < 0.8 else 'dev' if bucket < 0.9 else 'test'
        for i in component:
            result[i]['split'] = split
    return result


def write_new(path, text):
    with Path(path).open('x', encoding='utf-8') as stream:
        stream.write(text)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    check = commands.add_parser('audit')
    check.add_argument('--input', required=True)
    check.add_argument('--report', required=True)
    split = commands.add_parser('split')
    split.add_argument('--input', required=True)
    split.add_argument('--output', required=True)
    split.add_argument('--seed', type=int, default=42)
    args = parser.parse_args(argv)
    try:
        source = Path(args.input)
        raw = source.read_bytes()
        rows = parse_rows(raw)
        if args.command == 'audit':
            report = audit(rows)
            report['input_sha256'] = hashlib.sha256(raw).hexdigest()
            write_new(args.report, json.dumps(report, ensure_ascii=False, indent=2,
                                              allow_nan=False) + '\n')
            print(report['status'])
            return 1 if report['errors'] else 0
        result = split_rows(rows, args.seed)
        write_new(args.output, ''.join(json.dumps(row, ensure_ascii=False,
                                                allow_nan=False) + '\n' for row in result))
        print(json.dumps(audit(result, near_limit=0)['splits']))
        return 0
    except (OSError, ValueError, TypeError) as exc:
        print(f'ERROR: {exc}', file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
