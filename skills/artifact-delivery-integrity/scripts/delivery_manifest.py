#!/usr/bin/env python3
"""Check local bytes and declared export/QA version bindings, not rendered content."""
import hashlib,json,re,sys,zipfile,wave
from pathlib import Path
from xml.etree import ElementTree as ET

HEX=re.compile('[0-9a-f]{64}\\Z')
ID=re.compile('[A-Za-z0-9][A-Za-z0-9_.-]{0,127}\\Z')
MAX_FILE=128*1024*1024
MAX_EXPANDED=256*1024*1024


def need(ok,msg):
    if not ok: raise ValueError(msg)

def is_id(v): return isinstance(v,str) and ID.fullmatch(v) is not None

def is_hash(v): return isinstance(v,str) and HEX.fullmatch(v) is not None

def path_parts(v):
    need(isinstance(v,str) and 0<len(v)<=1024 and not any(c in v for c in ('\\',':','\x00')),'invalid relative path')
    parts=v.split('/'); need(all(x not in ('','.','..') for x in parts),'noncanonical relative path'); return parts

def local_path(root,rel):
    p=root
    for part in path_parts(rel):
        p=p/part
        if p.is_symlink(): return None
    return p

def hash_file(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
    return h.hexdigest()


def format_check(path,fmt):
    # Shallow type/structure check ONLY; explicit format authoring/review still required.
    with path.open('rb') as f: prefix=f.read(32)
    if fmt=='pdf': return prefix.startswith(b'%PDF-')
    if fmt=='png': return prefix.startswith(b'\x89PNG\r\n\x1a\n')
    if fmt=='wav':
        try:
            with wave.open(str(path),'rb') as w: return w.getnframes()>0 and w.getframerate()>0
        except (wave.Error,EOFError): return False
    if fmt in ('zip','docx','xlsx','pptx'):
        try:
            with zipfile.ZipFile(path) as z:
                fs=z.infolist(); names={x.filename for x in fs}
                if len(fs)>10000 or len(names)!=len(fs) or sum(x.file_size for x in fs)>MAX_EXPANDED: return False
                # Never extract or run archive code. Check member CRCs within admitted cap.
                if z.testzip() is not None: return False
                if fmt=='zip': return True
                main={'docx':'word/document.xml','xlsx':'xl/workbook.xml','pptx':'ppt/presentation.xml'}[fmt]
                types='[Content_Types].xml'
                if not {main,types}<=names or z.getinfo(types).file_size>1024*1024: return False
                raw=z.read(types)
                if b'<!DOCTYPE' in raw.upper() or b'<!ENTITY' in raw.upper(): return False
                root=ET.fromstring(raw)
                expected={'docx':'application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml','xlsx':'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml','pptx':'application/vnd.openxmlformats-officedocument.presentationml.presentation.main+xml'}[fmt]
                # OPC permits a default content type by extension; a part override takes precedence.
                overrides=[c.attrib.get('ContentType') for c in root if c.tag.rsplit('}',1)[-1]=='Override' and c.attrib.get('PartName')=='/'+main]
                defaults=[c.attrib.get('ContentType') for c in root if c.tag.rsplit('}',1)[-1]=='Default' and c.attrib.get('Extension','').lower()==main.rsplit('.',1)[-1].lower()]
                resolved=overrides if overrides else defaults
                return len(resolved)==1 and resolved[0]==expected
        except (OSError,RuntimeError,NotImplementedError,zipfile.BadZipFile,ET.ParseError): return False
    if fmt in ('txt','md','csv','srt','json','html','svg'):
        try:
            t=path.read_text(encoding='utf-8')
            if fmt=='json': json.loads(t)
            if fmt=='svg':
                if '<!DOCTYPE' in t.upper() or '<!ENTITY' in t.upper(): return False
                if ET.fromstring(t).tag not in ('svg','{http://www.w3.org/2000/svg}svg'): return False
            if fmt=='srt' and '-->' not in t: return False
            if fmt=='html' and '<html' not in t.lower() and '<!doctype html' not in t.lower(): return False
            return bool(t.strip())
        except (UnicodeError,ValueError,ET.ParseError): return False
    return None


def verify(root,rows):
    root=Path(root).resolve(strict=True)
    need(root.is_dir(),'root must be a directory')
    need(isinstance(rows,list) and 0<len(rows)<=500,'invalid file list')
    byid={}; seen=set()
    for r in rows:
        need(isinstance(r,dict) and set(r)=={'id','path','sha256','parents','format','qa_sha256'},'invalid record')
        k=r['id']; need(is_id(k) and k not in byid,'duplicate or invalid ID')
        path_parts(r['path']); need(r['path'] not in seen,'duplicate path'); seen.add(r['path'])
        need(is_hash(r['sha256']) and (r['qa_sha256'] is None or is_hash(r['qa_sha256'])),'invalid digest')
        need(isinstance(r['format'],str) and r['format'] in ('pdf','png','wav','zip','docx','xlsx','pptx','txt','md','csv','srt','json','html','svg'),'unsupported shallow format check')
        need(isinstance(r['parents'],dict) and all(is_id(p) and is_hash(h) for p,h in r['parents'].items()),'invalid parent map')
        byid[k]=r
    for r in rows: need(set(r['parents'])<=byid.keys(),'unknown parent')
    order=[]; pending=dict(byid)
    while pending:
        ready=sorted(k for k,r in pending.items() if all(p in order for p in r['parents']))
        need(bool(ready),'dependency cycle')
        for k in ready: order.append(k);del pending[k]
    result={}
    for k in order:
        r=byid[k]; p=local_path(root,r['path']); actual=None; size=None; typ=None
        if p is None: status='UNSAFE_PATH'
        elif not p.is_file(): status='MISSING'
        else:
            size=p.stat().st_size
            if size==0: status='EMPTY'
            elif size>MAX_FILE: status='CHECK_LIMIT'
            else:
                actual=hash_file(p)
                if actual!=r['sha256']: status='HASH_MISMATCH'
                else:
                    typ=format_check(p,r['format'])
                    if typ is not True: status='FORMAT_MISMATCH'
                    elif any(result[q]['status']!='MATCH' for q in r['parents']): status='BLOCKED_PARENT'
                    elif any(h!=result[q]['actual_sha256'] for q,h in r['parents'].items()): status='STALE_PARENT'
                    elif r['qa_sha256'] is not None and r['qa_sha256']!=actual: status='STALE_QA'
                    else: status='MATCH'
        result[k]={'path':r['path'],'status':status,'actual_sha256':actual,'size':size,'shallow_format_match':typ,
                   'qa_binding':'NOT_SUPPLIED' if r['qa_sha256'] is None else ('MATCH' if r['qa_sha256']==actual else 'MISMATCH')}
    return {'status':'BYTE_BINDINGS_MATCH' if all(x['status']=='MATCH' for x in result.values()) else 'UNRESOLVED',
            'files':result,'limits':'Local files only; shallow format checks, byte and declared revision bindings. QA hash is a version association, not proof a review occurred. No PDF rendering, OOXML semantic QA, audio quality, receipt authentication, safe parsing of arbitrary hostile files, or link/remote verification.'}


def main():
    try:
        need(len(sys.argv)==3,'usage: delivery_manifest.py ROOT MANIFEST.json')
        with Path(sys.argv[2]).open('rb') as f: raw=f.read(2_000_001)
        need(len(raw)<=2_000_000,'manifest too large')
        def no_dups(pairs):
            out={}
            for k,v in pairs: need(k not in out,'duplicate JSON key');out[k]=v
            return out
        print(json.dumps(verify(sys.argv[1],json.loads(raw,object_pairs_hook=no_dups)),indent=2)); return 0
    except (ValueError,TypeError,OSError,RecursionError) as e:
        print(json.dumps({'status':'INVALID_INPUT','reason':str(e)}));return 2
if __name__=='__main__':sys.exit(main())
