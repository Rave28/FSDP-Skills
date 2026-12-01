#!/usr/bin/env python3
"""Optional byte-bound view over existing cue_selection. No retrieval or execution authority."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
from cue_selection import select, load, digest, need


def file_status(root, record):
    if not isinstance(record, dict) or set(record) != {'path', 'sha256'}:
        raise ValueError('invalid manifest record')
    path, pin = record['path'], record['sha256']
    if (not isinstance(path, str) or '\\' in path or not path or
        any(x in ('', '.', '..') for x in path.split('/')) or
        PurePosixPath(path).is_absolute() or not isinstance(pin, str) or
        len(pin) != 64 or any(c not in '0123456789abcdef' for c in pin)):
        raise ValueError('invalid manifest path or digest')
    p = root
    for part in PurePosixPath(path).parts:
        p = p / part
        if p.is_symlink():
            return 'UNSAFE_PATH'
    if not p.is_file():
        return 'UNAVAILABLE'
    if not p.resolve().is_relative_to(root) or p.stat().st_size > 16_000_000:
        return 'UNSUPPORTED_LOCAL_SOURCE'
    return 'MATCH' if hashlib.sha256(p.read_bytes()).hexdigest() == pin else 'STALE_SOURCE'


def screen(context, cues, manifest, root, context_pin, manifest_pin):
    # First validate existing schema and pin. Source validity must not silently erase a contrary observation.
    original = select(context, cues, context_pin)
    need(digest(manifest) == manifest_pin, 'independent source manifest digest mismatch')
    need(isinstance(manifest, dict) and set(manifest) == {'schema_version', 'sources'}, 'invalid manifest fields')
    need(type(manifest['schema_version']) is int and manifest['schema_version'] == 1, 'invalid manifest version')
    sources = manifest['sources']
    need(isinstance(sources, dict) and len(sources) <= 256, 'bounded source map required')
    root = Path(root).resolve(strict=True)
    need(root.is_dir(), 'source root must be a directory')
    checked, ready, withheld = {}, [], {}
    for cue in cues:
        cid = cue['id']
        refs = {cue['source']} | {obs['ref'] for obs in cue['observations']}
        for ref in sorted(refs):
            if ref not in checked:
                checked[ref] = file_status(root, sources[ref]) if ref in sources else 'UNBOUND_SOURCE'
        unresolved = {r: checked[r] for r in sorted(refs) if checked[r] != 'MATCH'}
        if not unresolved:
            ready.append(cue)
        else:
            row = dict(original['cues'][cid], source_review=unresolved)
            # Retain known non-applicability; do not treat an unverified counter as absent or a vote against truth.
            if row['status'] not in {'OUT_OF_SCOPE', 'NOT_ALLOWED_BY_CURRENT_TASK', 'NOT_APPLICABLE', 'EXCEPTION_MATCH'}:
                row['status'] = 'SOURCE_REVIEW_REQUIRED'
            withheld[cid] = row
    result = select(context, ready, context_pin)
    result['cues'].update(withheld)
    result['source_status'] = checked
    result['source_manifest_sha256'] = manifest_pin
    result['limitations'] += ' Exact local bytes are required for this view; they do not establish the truth, semantic sufficiency, independence or authority of claims. Missing source support or counterevidence needs review, not deletion.'
    return result


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('context','cues','manifest','root'):p.add_argument(name,type=Path)
    p.add_argument('--context-sha256',required=True);p.add_argument('--manifest-sha256',required=True)
    a=p.parse_args()
    try:
        print(json.dumps(screen(load(a.context),load(a.cues),load(a.manifest),a.root,a.context_sha256,a.manifest_sha256),indent=2,sort_keys=True));return 0
    except (ValueError,TypeError,KeyError,OSError,AttributeError,RecursionError) as e:
        print(json.dumps({'status':'INVALID_INPUT','reason':str(e)}));return 2
if __name__=='__main__':raise SystemExit(main())
