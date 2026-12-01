#!/usr/bin/env python3
"""Publish one captured local JSON artifact, without rerunning its producer or overwriting output.
Requires a trusted, already authorized local directory; not a distributed transaction or crash-durability claim.
"""
import argparse
import hashlib
import json
import os
import re
import tempfile
from pathlib import Path

def require(ok, message):
    if not ok:raise ValueError(message)
def sha(b):return hashlib.sha256(b).hexdigest()
def canonical(v):return json.dumps(v,sort_keys=True,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode()
def parse(b):
    def pairs(seq):
        d={}
        for k,v in seq:require(k not in d,'duplicate key');d[k]=v
        return d
    def bad(s):raise ValueError('nonfinite JSON')
    return json.loads(b,object_pairs_hook=pairs,parse_constant=bad)
def read(p):
    require(p.is_file() and not p.is_symlink() and p.stat().st_size<=16_000_000,'invalid local file')
    return p.read_bytes()

def publish(root,intent_name,capture_name,intent_pin,capture_pin):
    root=Path(root).resolve(strict=True);require(root.is_dir(),'local directory required')
    def local(name):
        require(isinstance(name,str) and re.fullmatch('[A-Za-z0-9][A-Za-z0-9_.-]{0,127}',name) is not None,'plain filename required')
        p=root/name;require(not p.is_symlink(),'symlink refused');return p
    intent_file=local(intent_name);cap_file=local(capture_name)
    require(intent_file!=cap_file,'distinct inputs required')
    raw=read(intent_file);require(sha(raw)==intent_pin,'intent pin mismatch');intent=parse(raw)
    require(isinstance(intent,dict) and set(intent)=={'task','producer','revision','input_sha256','output'},'invalid intent fields')
    require(all(isinstance(intent[k],str) and intent[k].strip() for k in intent),'invalid intent')
    require(re.fullmatch('[0-9a-f]{64}',intent['input_sha256']) is not None,'input digest required')
    out=local(intent['output']);require(out not in (intent_file,cap_file),'distinct output required')
    if not cap_file.exists():return 'UNKNOWN_CAPTURE_RECONCILE_NO_RETRY'
    receipt=read(cap_file);require(sha(receipt)==capture_pin,'capture pin mismatch');cap=parse(receipt)
    require(isinstance(cap,dict) and set(cap)=={'binding','payload','payload_sha256'},'invalid capture fields')
    if cap['binding']!={k:intent[k] for k in ('task','producer','revision','input_sha256')} or cap['payload_sha256']!=sha(canonical(cap['payload'])):
        return 'REJECT_STALE_OR_INVALID_CAPTURE'
    # Output includes exact capture bytes and binding, not a bare unbound payload.
    def existing():
        if out.is_symlink() or not out.is_file():return 'CONFLICT_RECONCILE'
        return 'ALREADY_PUBLISHED' if read(out)==receipt else 'CONFLICT_RECONCILE'
    if out.exists() or out.is_symlink():return existing()
    fd,name=tempfile.mkstemp(prefix='.capture-',dir=root)
    try:
        with os.fdopen(fd,'wb') as f:f.write(receipt);f.flush();os.fsync(f.fileno())
        # Atomic no-overwrite link on the same trusted filesystem. Do not fall back to replacing output.
        try:os.link(name,out)
        except FileExistsError:return existing()
        except OSError:return 'PUBLICATION_UNSUPPORTED_OR_FAILED_RECONCILE'
        if read(out)!=receipt:return 'CONFLICT_RECONCILE'
        return 'PUBLISHED_CAPTURE_WITHOUT_PRODUCER_REEXECUTION'
    finally:Path(name).unlink(missing_ok=True)

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('root',type=Path);p.add_argument('intent');p.add_argument('capture');p.add_argument('--intent-sha256',required=True);p.add_argument('--capture-sha256',required=True);a=p.parse_args()
    try:
        print(json.dumps({'status':publish(a.root,a.intent,a.capture,a.intent_sha256,a.capture_sha256),'scope':'local publication only; no producer call or authority granted'}));return 0
    except (ValueError,TypeError,KeyError,OSError,RecursionError) as e:print(json.dumps({'status':'INVALID_INPUT','reason':str(e)}));return 2
if __name__=='__main__':raise SystemExit(main())
