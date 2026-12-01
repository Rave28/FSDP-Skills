#!/usr/bin/env python3
"""Offline structural helpers for a bounded BeCreative research cycle.

No network, autonomous scheduling, source-truth inference, or model invocation.
"""
import argparse
import hashlib
import json
import random
from datetime import date
from pathlib import Path

TRACKS = ('anomaly', 'random', 'bridge', 'inversion')


class ValidationError(ValueError):
    pass


def _require_text(row, key):
    value = row.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ValidationError(f'{key} must be nonempty text')
    return value.strip()


def select_candidates(rows, seed, limit=4):
    """Seeded stratified choice: one per track if possible, then diverse filler.

    The function makes no claim of epistemic novelty or scientific worth.
    """
    if not isinstance(seed, int) or isinstance(seed, bool):
        raise ValidationError('seed must be an integer')
    if not isinstance(limit, int) or isinstance(limit, bool) or not (1 <= limit <= 20):
        raise ValidationError('limit must be integer 1..20')
    seen_ids = set()
    eligible = []
    for row in rows:
        if not isinstance(row, dict):
            raise ValidationError('candidate must be an object')
        ident = _require_text(row, 'id')
        topic = _require_text(row, 'topic')
        _require_text(row, 'domain')
        track = _require_text(row, 'track')
        status = _require_text(row, 'status')
        if ident in seen_ids:
            raise ValidationError(f'duplicate candidate id {ident}')
        seen_ids.add(ident)
        if track not in TRACKS:
            raise ValidationError(f'invalid track {track}')
        if status not in ('eligible', 'blocked', 'unverified'):
            raise ValidationError(f'invalid status {status}')
        if status == 'eligible':
            eligible.append(dict(row))
    rng = random.Random(seed)
    selected = []
    seen_topics = set()
    tracks = list(TRACKS)
    rng.shuffle(tracks)
    for track in tracks:
        if len(selected) >= limit:
            break
        options = sorted((x for x in eligible if x['track'] == track and x['topic'].casefold() not in seen_topics),key=lambda x:x['id'])
        if options:
            item = rng.choice(options)
            selected.append(item)
            seen_topics.add(item['topic'].casefold())
    while len(selected) < limit:
        choices = [x for x in eligible if x['topic'].casefold() not in seen_topics]
        if not choices:
            break
        used_domains = {x['domain'].casefold() for x in selected}
        fresh = [x for x in choices if x['domain'].casefold() not in used_domains]
        pool = fresh if fresh else choices
        item = rng.choice(sorted(pool, key=lambda x: x['id']))
        selected.append(item)
        seen_topics.add(item['topic'].casefold())
    return selected


def _date(row, field):
    value = _require_text(row, field)
    try:
        return date.fromisoformat(value)
    except ValueError as exc:
        raise ValidationError(f'{field} must be ISO date') from exc


def _prob(row, key):
    x = row.get(key)
    if isinstance(x, bool) or not isinstance(x, (float, int)) or not (0 <= x <= 1):
        raise ValidationError(f'{key} must be numeric [0,1]')
    return float(x)


def score_forecasts(rows, as_of=None):
    """Brier paired scores for resolved binary events, NEVER a skill uplift claim."""
    as_of = as_of or date.today()
    if not isinstance(as_of, date):
        raise ValidationError("as_of must be a date")
    seen = set()
    values = []
    opened = 0
    for row in rows:
        if not isinstance(row, dict):
            raise ValidationError('forecast must be an object')
        ident = _require_text(row, 'id')
        _require_text(row, 'criterion')
        if ident in seen:
            raise ValidationError(f'duplicate forecast id {ident}')
        seen.add(ident)
        issued = _date(row, 'issued_at')
        resolution = _date(row, 'resolution_date')
        if issued >= resolution:
            raise ValidationError(f'forecast {ident} not issued before resolution')
        if issued > as_of:
            raise ValidationError(f'forecast {ident} issued after as-of date')
        p = _prob(row, 'p')
        baseline = _prob(row, 'baseline_p')
        status = _require_text(row, 'status')
        if status == 'open':
            opened += 1
            if row.get('outcome') is not None:
                raise ValidationError(f'open forecast {ident} cannot contain an outcome')
        elif status == 'resolved':
            if resolution > as_of:
                raise ValidationError(f'forecast {ident} resolved in future of as-of date')
            outcome = row.get('outcome')
            if isinstance(outcome, bool) or outcome not in (0, 1):
                raise ValidationError(f'resolved forecast {ident} needs 0/1 outcome')
            values.append(((p-outcome)**2, (baseline-outcome)**2))
        else:
            raise ValidationError(f'invalid forecast status {status}')
    n = len(values)
    model = sum(x for x,_ in values)/n if n else None
    base = sum(y for _,y in values)/n if n else None
    return {
        'as_of': as_of.isoformat(), 'resolved': n, 'open': opened,
        'brier_model': model, 'brier_baseline': base,
        'delta_brier_vs_baseline': (model-base) if n else None,
        'superiority_established': False,
        'qualification': 'Descriptive only; verify event resolution, selection, leakage, uncertainty, and matched questions independently.'
    }


def _read_jsonl(path):
    records = []
    with Path(path).open(encoding='utf-8') as f:
        for n, line in enumerate(f, 1):
            if line.strip():
                try:
                    records.append(json.loads(line))
                except json.JSONDecodeError as exc:
                    raise ValidationError(f'bad JSON at line {n}: {exc}') from exc
    return records


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    a = sub.add_parser('select', help='seeded stratified scout sampling')
    a.add_argument('--input', required=True)
    a.add_argument('--out', required=True)
    a.add_argument('--seed', type=int, required=True)
    a.add_argument('--limit', type=int, default=4)
    b = sub.add_parser('forecast-report', help='descriptive Brier audit')
    b.add_argument('--input', required=True)
    b.add_argument('--out', required=True)
    b.add_argument('--as-of', default=date.today().isoformat(), help='evaluation cutoff ISO date')
    args = parser.parse_args()
    try:
        raw = Path(args.input).read_bytes()
        rows = _read_jsonl(args.input)
        result = {'input_sha256': hashlib.sha256(raw).hexdigest(), 'row_count':len(rows)}
        if args.command == 'select':
            sampled = select_candidates(rows, args.seed, args.limit)
            result.update({'seed': args.seed, 'limit': args.limit, 'selected': sampled,
                           'note': 'Sampling is structural only; selected topics require literature and safety screening.'})
        else:
            try:
                as_of = date.fromisoformat(args.as_of)
            except ValueError as exc:
                raise ValidationError('bad --as-of date') from exc
            result.update(score_forecasts(rows, as_of=as_of))
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out).write_text(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True)+'\n',encoding='utf-8')
        print(json.dumps({'command':args.command,'out':args.out,'input_sha256':result['input_sha256']}))
    except (ValidationError, OSError) as exc:
        parser.error(str(exc))


if __name__ == '__main__':
    main()
