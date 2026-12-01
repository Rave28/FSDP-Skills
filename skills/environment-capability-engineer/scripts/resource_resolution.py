#!/usr/bin/env python3
"""Resolve a named, independently admitted local resource revision.
Read-only inspection, no discovery of remote host capabilities, no execution.
"""
import argparse,hashlib,json,re,stat,zipfile
from pathlib import Path,PurePosixPath

MAX_FILES=2048
MAX_BYTES=64_000_000

def need(b,m):
    if not b:raise ValueError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def label(x):return isinstance(x,str) and bool(x.strip()) and len(x)<=256
def digest_ok(x):return isinstance(x,str) and re.fullmatch('[0-9a-f]{64}',x) is not None
def digest(x):return sha(json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode())
def relative(x):
    need(isinstance(x,str) and x and '\\' not in x and '\x00' not in x and not any(c in x for c in ('\r','\n',':')),'Invalid relative path')
    p=PurePosixPath(x)
    need(not p.is_absolute() and '..' not in p.parts and p.parts and str(p)==x,'Unsafe or noncanonical relative path')
    return p

def contained(root,rel):
    p=Path(root).resolve(strict=True)
    for part in relative(rel).parts:
        p=p/part;need(not p.is_symlink(),'Symlink in candidate path')
    return p

def file_map(path):
    need(path.is_dir() and not path.is_symlink(),'Directory missing or invalid')
    files={};total=0;visited=0
    # Traverse only the named resource tree. Do not follow links or read special files.
    pending=[path]
    while pending:
        folder=pending.pop()
        for p in sorted(folder.iterdir()):
            visited+=1;need(visited<=MAX_FILES*2,'Too many directory entries')
            mode=p.lstat().st_mode
            if stat.S_ISDIR(mode):pending.append(p);continue
            need(stat.S_ISREG(mode),'Nonregular entry in resource tree')
            k=p.relative_to(path).as_posix();relative(k);need(k not in files,'Duplicate file')
            size=p.stat().st_size;total+=size;need(len(files)<MAX_FILES and total<=MAX_BYTES,'Resource size limit')
            data=p.read_bytes();need(len(data)==size,'File changed during read');files[k]=sha(data)
    return files

def archive_map(path,prefix):
    prefix=relative(prefix);need(path.is_file() and path.stat().st_size<=MAX_BYTES,'Archive missing or too large')
    with zipfile.ZipFile(path) as z:
        infos=z.infolist();need(len(infos)<=MAX_FILES*2,'Too many archive members')
        names=set();files={};total=0
        for i in infos:
            name=i.filename.rstrip('/') if i.is_dir() else i.filename
            p=relative(name);need(name not in names,'Duplicate archive member');names.add(name)
            mode=i.external_attr>>16
            need(not stat.S_ISLNK(mode) and (stat.S_IFMT(mode) in (0,stat.S_IFREG,stat.S_IFDIR)),'Nonregular archive entry')
            need(p==prefix or prefix in p.parents,'Archive contains entries outside named resource')
            if i.is_dir():continue
            need(p!=prefix,'Expected member within prefix')
            k=p.relative_to(prefix).as_posix();total+=i.file_size;need(total<=MAX_BYTES and len(files)<MAX_FILES,'Resource size limit')
            need(not(i.flag_bits&1),'Encrypted member not supported')
            b=z.read(i);need(len(b)==i.file_size,'Archive member size mismatch');files[k]=sha(b)
        # Reject file/directory aliases even without extraction.
        need(not any(str(parent) in files for k in files for parent in PurePosixPath(k).parents if str(parent)!='.'),'File/directory collision')
        return files

def resolve(requirement,candidates,roots):
    need(isinstance(requirement,dict) and set(requirement)=={'operation','contract_id','revisions'} and label(requirement['operation']) and label(requirement['contract_id']),'Exact consumer resource requirement')
    revs=requirement['revisions'];need(isinstance(revs,list) and 1<=len(revs)<=64,'Require independently admitted revisions')
    seen=set();maps=set()
    for r in revs:
        need(isinstance(r,dict) and set(r)=={'revision','entrypoint','files'} and label(r['revision']) and r['revision'] not in seen,'Duplicate or invalid revision')
        seen.add(r['revision']);files=r['files'];need(isinstance(files,dict) and 1<=len(files)<=MAX_FILES,'Bounded file manifest required')
        for k,v in files.items():relative(k);need(digest_ok(v),'Invalid admitted file digest')
        relative(r['entrypoint']);need(r['entrypoint'] in files,'Entrypoint absent from manifest')
        d=digest(files);need(d not in maps,'Identical closure with ambiguous revision labels');maps.add(d)
    need(isinstance(roots,dict) and roots and all(label(k) for k in roots),'Explicit allowed roots required')
    need(isinstance(candidates,list) and len(candidates)<=64,'Bounded candidates required')
    seen=set();checks=[];matches=[]
    for c in candidates:
        need(isinstance(c,dict) and c.get('kind') in ('directory','zip'),'Invalid candidate kind')
        need(set(c)==({'id','kind','root','path'}|({'prefix'} if c['kind']=='zip' else set())) and label(c['id']) and c['id'] not in seen and c['root'] in roots,'Invalid or duplicate candidate identity')
        seen.add(c['id'])
        try:
            path=contained(roots[c['root']],c['path']);actual=file_map(path) if c['kind']=='directory' else archive_map(path,c['prefix'])
            matched=next((r for r in revs if r['files']==actual),None)
            if matched is None:
                checks.append({'id':c['id'],'status':'REVISION_MISMATCH','observed_manifest_sha256':digest(actual)})
            else:
                row={'id':c['id'],'status':'EXACT_DECLARED_CLOSURE_MATCH','revision':matched['revision'],'entrypoint':matched['entrypoint'],'manifest_sha256':digest(actual),'candidate':c}
                matches.append(row);checks.append(row)
        except (ValueError,OSError,RuntimeError,zipfile.BadZipFile,NotImplementedError,EOFError) as e:
            checks.append({'id':c['id'],'status':'UNAVAILABLE_OR_INVALID','reason':str(e)})
    labels={m['revision'] for m in matches}
    selection='NO_LOCAL_MATCH' if not matches else 'ONE_ADMITTED_REVISION' if len(labels)==1 else 'MULTIPLE_ADMITTED_REVISIONS_REVIEW'
    selected=matches[0] if selection=='ONE_ADMITTED_REVISION' else None
    return {'selection':selection,'selected':selected,'status':'MATCHED_LOCAL_CANDIDATE' if matches else 'NO_MATCH','operation':requirement['operation'],'contract_id':requirement['contract_id'],'requirement_sha256':digest(requirement),'matches':matches,'checks':checks,'authority':'NOT_GRANTED','execution':'NOT_RUN','scope':'Exact read-only match to caller-admitted local file closure; not installation, authenticity, semantic equivalence, dependency availability, runtime or permission. Rebind and recheck actual bytes before a permitted execution.'}

def pairs(rows):
    d={}
    for k,v in rows:need(k not in d,'Duplicate JSON key');d[k]=v
    return d

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('input',type=Path);p.add_argument('--root',action='append',nargs=2,metavar=('ID','PATH'),required=True);p.add_argument('--requirement-sha256',required=True);a=p.parse_args()
    try:
        roots=dict(a.root);need(len(roots)==len(a.root),'Duplicate allowed root')
        need(a.input.stat().st_size<=4_000_000,'Input too large');d=json.loads(a.input.read_text(),object_pairs_hook=pairs);need(set(d)=={'requirement','candidates'},'Exact input fields')
        need(digest_ok(a.requirement_sha256) and digest(d['requirement'])==a.requirement_sha256,'Independent requirement identity mismatch')
        print(json.dumps(resolve(d['requirement'],d['candidates'],roots),indent=2,sort_keys=True));return 0
    except (ValueError,TypeError,KeyError,AttributeError,IndexError,OSError,RecursionError) as e:print(json.dumps({'status':'INVALID_INPUT','reason':str(e)}));return 2
if __name__=='__main__':raise SystemExit(main())
