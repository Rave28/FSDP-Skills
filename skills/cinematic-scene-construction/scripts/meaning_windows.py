#!/usr/bin/env python3
"""Check declared temporal meaning constraints on edited cuts, not infer meaning."""
import hashlib
import json
import sys
from pathlib import Path
from input_util import need, integer, text, items, unique_text, loads, mapping
from scene_cut import solve

CHANNELS = {'visual', 'text', 'audio'}


def digest(obj):
    return hashlib.sha256(json.dumps(obj, ensure_ascii=False, sort_keys=True,
        separators=(',', ':'), allow_nan=False).encode('utf-8')).hexdigest()


def fields(obj, keys):
    need(isinstance(obj, dict) and set(obj) == set(keys.split()), 'invalid fields: ' + keys)


def uncovered(interval, covers):
    """Return exact uncovered half-open subintervals of a union."""
    lo, hi = interval
    cursor = lo
    gaps = []
    for a, b in sorted(covers):
        if b <= cursor or a >= hi:
            continue
        if a > cursor:
            gaps.append([cursor, min(a, hi)])
        cursor = max(cursor, min(b, hi))
        if cursor >= hi:
            break
    if cursor < hi:
        gaps.append([cursor, hi])
    return gaps


def audit(scene, policy, review, expected_scene, expected_policy):
    need(digest(scene) == expected_scene, 'scene pin mismatch')
    need(digest(policy) == expected_policy, 'policy pin mismatch')
    fields(policy, 'anchors cuts')
    anchors = set(unique_text(policy['anchors'], 1, 256))
    checked = solve(scene)
    shots = {s['id']: s for s in scene['shots']}
    cuts = checked['cuts']
    need(isinstance(policy['cuts'], dict) and set(policy['cuts']) == set(cuts), 'policy cut coverage mismatch')
    need(isinstance(review, dict) and set(review) == set(cuts), 'review cut coverage mismatch')
    violations = []
    results = {}
    def key(anchor, channel):
        need(isinstance(anchor, str) and anchor in anchors, 'unknown meaning anchor')
        need(isinstance(channel, str) and channel in CHANNELS, 'unknown channel')
        return anchor, channel
    for cut, data in cuts.items():
        rules = policy['cuts'][cut]
        fields(rules, 'require forbid precede cover')
        intervals = {}
        records = items(review[cut], len(data['timeline']), len(data['timeline']))
        for index, (row, frame) in enumerate(zip(records, data['timeline'])):
            fields(row, 'shot_id shot_sha256 cues')
            sid = frame['shot_id']
            need(row['shot_id'] == sid, 'wrong shot occurrence')
            need(row['shot_sha256'] == digest(shots[sid]), 'shot revision mismatch')
            seen = set()
            for c in items(row['cues'], 0, 512):
                fields(c, 'anchor channel from_ms to_ms')
                k = key(c['anchor'], c['channel'])
                a = integer(c['from_ms'], 0, frame['duration_ms'])
                b = integer(c['to_ms'], 0, frame['duration_ms'])
                need(a < b, 'empty or reversed meaning window')
                need((k, a, b) not in seen, 'duplicate cue')
                seen.add((k, a, b))
                intervals.setdefault(k, []).append((frame['start_ms']+a, frame['start_ms']+b, index))
        def add(kind, **kw):
            violations.append(dict(cut=cut, kind=kind, **kw))
        for name in ('require', 'forbid'):
            rule_keys = []
            for row in items(rules[name], 0, 768):
                k = key(*items(row, 2, 2))
                need(k not in rule_keys, 'duplicate policy rule')
                rule_keys.append(k)
                spans = intervals.get(k, [])
                if name == 'require' and not spans:
                    add('REQUIRED_MISSING', anchor=k[0], channel=k[1])
                if name == 'forbid':
                    for a, b, i in spans:
                        add('FORBIDDEN_CUE', anchor=k[0], channel=k[1], occurrence=i, window_ms=[a,b])
        for name in ('precede', 'cover'):
            seen_rules = set()
            for row in items(rules[name], 0, 768):
                guard, trigger, channel = items(row, 3, 3)
                g = key(guard, channel)
                t = key(trigger, channel)
                need(g != t, 'self-qualification or self-precedence')
                need((g,t) not in seen_rules, 'duplicate relational rule')
                seen_rules.add((g,t))
                prior = intervals.get(g, [])
                for a, b, i in intervals.get(t, []):
                    if name == 'precede' and not any(y <= a for x,y,j in prior):
                        add('PRECEDENCE_MISSING', prerequisite=guard, trigger=trigger, channel=channel, occurrence=i, window_ms=[a,b])
                    if name == 'cover':
                        gaps = uncovered((a,b), [(x,y) for x,y,j in prior])
                        if gaps:
                            add('COVERAGE_GAP', qualifier=guard, trigger=trigger, channel=channel, occurrence=i, missing_ms=gaps)
        results[cut] = {'occurrences': len(records), 'duration_ms': data['duration_ms'], 'cue_count': sum(map(len,intervals.values()))}
    return {'status': 'MEANING_WINDOW_REVIEW_REQUIRED' if violations else 'DECLARED_MEANING_WINDOWS_CONSISTENT',
            'scene_sha256': expected_scene, 'policy_sha256': expected_policy, 'review_sha256':digest(review),
            'cuts':results,'violations':violations,'actual_audience_observed':False,
            'limits':'Reviewed declaration and exact planned interval arithmetic only; no automatic prose, asset, subtitle or audience-semantic validation. A cue absent from the review may still exist in the real artifact. Independently inspect all channels and bind actual media bytes; do not substitute this check for rendering or reader review.'}


def main():
    try:
        need(len(sys.argv)==4, 'usage: meaning_windows.py INPUT.json SCENE_SHA256 POLICY_SHA256')
        p=Path(sys.argv[1]);need(p.stat().st_size<=2_000_000,'input too large')
        d=loads(p.read_text(encoding='utf-8'));fields(d,'scene policy review')
        print(json.dumps(audit(d['scene'],d['policy'],d['review'],sys.argv[2],sys.argv[3]),ensure_ascii=False,indent=2,sort_keys=True))
        return 0
    except (ValueError, KeyError, TypeError, IndexError, OSError, RecursionError, OverflowError) as e:
        print(json.dumps({'status':'INVALID_INPUT','reason':str(e)}));return 2
if __name__=='__main__':sys.exit(main())
