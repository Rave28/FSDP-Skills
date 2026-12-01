#!/usr/bin/env python3
"""Compare complete admitted local resource maps for a scoped adoption review.
Do not infer equivalence, permission, runtime availability, or installation.
"""
import argparse,json,zipfile
from pathlib import Path
from resource_resolution import need,digest,digest_ok,relative,MAX_FILES,file_map,archive_map,contained,pairs

ICON='assets/icon.svg'

def validate_map(m,reference=False):
    need(isinstance(m,dict) and len(m)<=MAX_FILES,'Bounded file map required')
    for path,h in m.items():
        relative(path);need(digest_ok(h),'Invalid content digest')
    need(not reference or 'SKILL.md' in m,'Reference entrypoint missing')
    need(not any(str(p) in m for k in m for p in relative(k).parents if str(p)!='.'),'File/directory alias')

def compare_maps(reference,actual,*,expected_reference_sha256,ignore_icon=False,requires_provider_identity=False):
    validate_map(reference,True);validate_map(actual)
    need(type(ignore_icon) is bool and type(requires_provider_identity) is bool,'Explicit Boolean review settings')
    need(digest_ok(expected_reference_sha256) and digest(reference)==expected_reference_sha256,'Independent reference manifest mismatch')
    missing=sorted(reference.keys()-actual.keys());extra=sorted(actual.keys()-reference.keys())
    changed=sorted(k for k in reference.keys()&actual.keys() if reference[k]!=actual[k])
    delta=set(missing+extra+changed)
    classification=('EXACT_BYTES' if not delta else 'PRESENTATION_ONLY_REVIEW' if ignore_icon and not requires_provider_identity and delta<={ICON} else 'MATERIAL_DELTA')
    return {'classification':classification,'missing':missing,'extra':extra,'changed':changed,
            'reference_sha256':digest(reference),'observed_sha256':digest(actual),'ignore_icon_for_review':ignore_icon,
            'requires_provider_identity':requires_provider_identity,'authority':'NOT_GRANTED','execution':'NOT_RUN','execution_ready':False,
            'scope':'Complete named file maps; icon-only review is conditional on its irrelevance to the consumer. Even exact bytes do not establish provider identity, semantic sufficiency, runtime, authority or execution. Use strict resource_resolution for actual admitted revisions.'}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('reference',type=Path);p.add_argument('candidate',type=Path);p.add_argument('--root',required=True);p.add_argument('--reference-sha256',required=True);p.add_argument('--prefix');p.add_argument('--ignore-icon',action='store_true');p.add_argument('--requires-provider-identity',action='store_true');a=p.parse_args()
    try:
        need(a.reference.stat().st_size<=4_000_000,'Reference manifest too large');r=json.loads(a.reference.read_text(),object_pairs_hook=pairs)
        candidate=contained(a.root,a.candidate.as_posix());m=archive_map(candidate,a.prefix) if a.prefix else file_map(candidate)
        print(json.dumps(compare_maps(r,m,expected_reference_sha256=a.reference_sha256,ignore_icon=a.ignore_icon,requires_provider_identity=a.requires_provider_identity),indent=2,sort_keys=True));return 0
    except (ValueError,TypeError,KeyError,AttributeError,OSError,RuntimeError,zipfile.BadZipFile,NotImplementedError,EOFError,RecursionError) as e:
        print(json.dumps({'status':'INVALID_OR_UNAVAILABLE','reason':str(e)}));return 2
if __name__=='__main__':raise SystemExit(main())
