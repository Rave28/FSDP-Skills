#!/usr/bin/env python3
"""Build and audit explicit local audience/phase packets, not an access-control system."""
import hashlib,json,re,stat,sys,zipfile,os,io
from pathlib import Path
MAX=32_000_000

def req(ok,msg):
    if not ok:raise ValueError(msg)
def fields(d,keys):req(isinstance(d,dict) and set(d)==set(keys.split()),'invalid fields: '+keys)
def text(x):return isinstance(x,str) and bool(x.strip()) and len(x)<=512
def labels(x,nonempty=False):
    req(isinstance(x,list) and len(x)<=512 and all(text(v) for v in x) and len(set(x))==len(x) and (not nonempty or x),'invalid list');return set(x)
def phase(x):return type(x) is int and 0<=x<=10000
def path(p):return text(p) and not any(c in p for c in ('\\',':','\0')) and all(v not in ('','.','..') for v in p.split('/'))
def digest(b):return hashlib.sha256(b).hexdigest()
def selected(d,v):
    fields(d,'revision units files views');req(text(d['revision']),'revision');u=d['units'];f=d['files'];vs=d['views'];req(all(isinstance(a,dict) and 1<=len(a)<=512 for a in (u,f,vs)),'invalid inventories')
    for k,a in u.items():
        req(text(k),'unit id');fields(a,'audiences min_phase');labels(a['audiences'],True);req(phase(a['min_phase']),'invalid minimum phase')
    for p,a in f.items():
        req(path(p),'unsafe file path');fields(a,'units sha256 reviewed');req(labels(a['units'],True)<=set(u) and isinstance(a['sha256'],str) and re.fullmatch('[0-9a-f]{64}',a['sha256']) and type(a['reviewed']) is bool,'invalid file inventory')
    req(v in vs,'unknown view');x=vs[v];fields(x,'audience phase files required_units');req(text(x['audience']) and phase(x['phase']),'invalid view');ps=labels(x['files'],True);req(ps<=set(f),'unknown file');needed=labels(x['required_units']);req(needed<=set(u),'unknown required unit');included=set()
    for p in sorted(ps):
        a=f[p];req(a['reviewed'],f'unreviewed file {p}')
        for k in a['units']:
            t=u[k];req(x['audience'] in t['audiences'] and x['phase']>=t['min_phase'],f'forbidden content unit {k} in {p}');included.add(k)
    req(needed<=included,'missing required units: '+str(sorted(needed-included)))
    return {p:f[p]['sha256'] for p in sorted(ps)}

def build(d,v,root,out):
    expected=selected(d,v);root=Path(root);out=Path(out);req(root.is_dir() and not root.is_symlink(),'invalid root');req(not out.exists() and not out.is_symlink(),'refuse overwrite');root=root.resolve();data={};size=0
    for p,h in expected.items():
        obj=root/p
        for a in [obj,*obj.parents]:
            if a==root:break
            req(not a.is_symlink(),'symlink source')
        req(obj.is_file() and obj.resolve().is_relative_to(root),'invalid source file');size+=obj.stat().st_size;req(size<=MAX,'packet size limit');b=obj.read_bytes();req(digest(b)==h,'stale file '+p);data[p]=b
    # Write exact reviewed byte snapshot, not re-read after verification.
    buffer=io.BytesIO()
    with zipfile.ZipFile(buffer,'w',zipfile.ZIP_DEFLATED) as z:
        for p,b in data.items():
            zi=zipfile.ZipInfo(p,(1980,1,1,0,0,0));zi.compress_type=zipfile.ZIP_DEFLATED;zi.external_attr=(stat.S_IFREG|0o644)<<16;z.writestr(zi,b)
    out.parent.mkdir(parents=True,exist_ok=True)
    with out.open('xb') as stream:stream.write(buffer.getvalue())
    return audit(d,v,out)

def audit(d,v,archive):
    expected=selected(d,v);bad=[]
    try:
        with zipfile.ZipFile(archive) as z:
            ins=z.infolist();names=[i.filename for i in ins]
            if len(names)!=len(set(names)):bad.append('DUPLICATE_MEMBER')
            if set(names)!=set(expected):bad.append('MEMBER_SET_MISMATCH')
            if sum(i.file_size for i in ins)>MAX or len(ins)>512:bad.append('PACKET_LIMIT')
            if not bad:
                for i in ins:
                    mode=(i.external_attr>>16)&0xffff
                    if i.is_dir() or stat.S_ISLNK(mode):bad.append('UNSAFE_MEMBER:'+i.filename);continue
                    if digest(z.read(i))!=expected[i.filename]:bad.append('DIGEST_MISMATCH:'+i.filename)
    except (OSError,zipfile.BadZipFile,RuntimeError,NotImplementedError) as e:bad.append('UNREADABLE_ARCHIVE:'+type(e).__name__)
    return {'revision':d['revision'],'view':v,'status':'MISMATCH' if bad else 'MATCH_DECLARED_VIEW','expected_members':sorted(expected),'issues':bad,'limits':'Checks supplied reviewed inventory and actual member bytes. Cannot discover undeclared embedded content, authenticate reviewers, enforce permissions, prevent onward sharing or guarantee assessment freshness.'}

def main():
    try:
        req(len(sys.argv) in (5,6),'usage: audience_views.py build SPEC VIEW ROOT OUT.zip | audit SPEC VIEW OUT.zip');mode,p,v=sys.argv[1:4];p=Path(p);req(p.stat().st_size<=4_000_000,'input too large');d=json.loads(p.read_text())
        if mode=='build' and len(sys.argv)==6:r=build(d,v,sys.argv[4],sys.argv[5])
        elif mode=='audit' and len(sys.argv)==5:r=audit(d,v,sys.argv[4])
        else:raise ValueError('invalid mode or arguments')
        print(json.dumps(r,indent=2));return 0 if r['status']=='MATCH_DECLARED_VIEW' else 1
    except (ValueError,OSError,RecursionError) as e:print(json.dumps({'status':'INVALID_INPUT','reason':str(e)}));return 2
if __name__=='__main__':sys.exit(main())
