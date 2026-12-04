#!/usr/bin/env python3
"""Local, passive transcript/attachment index. No network, execution or automatic extraction."""
import argparse
from collections import Counter
from contextlib import closing
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import sqlite3
import stat
import sys
import unicodedata
import zipfile

TEXT = {'.md','.markdown','.txt','.json','.jsonl','.csv','.tsv','.yaml','.yml','.log','.py','.js','.ts','.html','.xml','.fet','.rst','.toml','.ini','.sql','.sh','.ps1','.bat','.tex'}
ROLES = {k: v for v, names in {'user':['user','human','you','vous','utilisateur','المستخدم','أنت','انت'], 'assistant':['assistant','chatgpt','ai','المساعد','شات جي بي تي'], 'tool':['tool','outil','الأداة'], 'system':['system','système','النظام'], 'developer':['developer','développeur','المطور']}.items() for k in names}
SCHEMA = '''CREATE TABLE sources(id INTEGER PRIMARY KEY, path TEXT NOT NULL, member TEXT, kind TEXT NOT NULL, size INTEGER, sha256 TEXT, container_sha256 TEXT, status TEXT NOT NULL, line_count INTEGER DEFAULT 0, note TEXT DEFAULT '');
CREATE TABLE lines(source_id INTEGER, line INTEGER, text TEXT, folded TEXT, PRIMARY KEY(source_id,line));
CREATE TABLE turns(source_id INTEGER, start_line INTEGER, end_line INTEGER, role_hint TEXT, authority TEXT);
CREATE INDEX turn_anchor ON turns(source_id,start_line,end_line);
CREATE TABLE meta(key TEXT PRIMARY KEY,value TEXT);'''

def fold(s):
    return ''.join(c for c in unicodedata.normalize('NFC',s).casefold() if c!='\u0640' and not (unicodedata.category(c)=='Mn' and '\u0600'<=c<='\u08ff'))

def digest(b): return hashlib.sha256(b).hexdigest()

def split_lines(s):
    # Line anchors count LF delimiters; CRLF and every other character survive.
    if not s: return []
    parts=s.split('\n')
    return [p+'\n' for p in parts[:-1]]+([parts[-1]] if parts[-1] else [])

def markers(lines, fmt):
    if fmt not in {'none','headings','labels','mixed'}: raise ValueError('Unknown role format')
    result=[]; fence=None
    for i,line in enumerate(lines,1):
        s=line.rstrip('\r\n')
        f=re.match(r'^ {0,3}(`{3,}|~{3,})(.*)$',s)
        if fence:
            if f and f[1][0]==fence[0] and len(f[1])>=fence[1] and not f[2].strip(): fence=None
            continue
        if f: fence=(f[1][0],len(f[1])); continue
        # Only explicit export formatting, never authenticate an author.
        label=None
        if fmt in {'headings','mixed'}:
            m=re.fullmatch(r'^ {0,3}#{1,6}\s+([^#]+?)\s*#*\s*',s)
            if m: label=m[1].strip().rstrip(':').strip()
        if fmt in {'labels','mixed'} and label is None:
            m=re.match(r'^ {0,3}\*\*([^*]+?)\s*:\*\*(?:\s.*)?$',s)
            if m: label=m[1].strip()
            else:
                m=re.fullmatch(r'^ {0,3}([^:]+):\s*',s)
                if m: label=m[1].strip()
        role=ROLES.get(fold(label)) if label else None
        if role: result.append((i,role))
    return result, bool(fence)

def safe_member(info,counts):
    name=info.filename; parts=name.rstrip('/').split('/')
    mode=(info.external_attr>>16)&0xffff
    return (not name.startswith('/') and '\\' not in name and '\x00' not in name and ':' not in name and all(p not in ('','.','..') for p in parts) and counts[name]==1 and not stat.S_ISLNK(mode) and (not stat.S_IFMT(mode) or stat.S_ISREG(mode) or stat.S_ISDIR(mode)))

def connect(db):
    c=sqlite3.connect(Path(db).resolve().as_uri()+'?mode=ro',uri=True); c.row_factory=sqlite3.Row
    c.execute('PRAGMA trusted_schema=OFF'); return c

def build(db, transcripts=(), sources=(), *,role_format='none',max_bytes=64*1024**2,total_bytes=256*1024**2,max_members=20000):
    if min(max_bytes,total_bytes,max_members)<=0: raise ValueError('Limits must be positive')
    if not transcripts and not sources: raise ValueError('Supply explicit source paths')
    db=Path(db); db.parent.mkdir(parents=True,exist_ok=True)
    # Reserve exclusively. Never overwrite an existing index or source.
    fd=os.open(db,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600); os.close(fd)
    c=None; used=0
    try:
        c=sqlite3.connect(db); c.executescript(SCHEMA)
        c.execute('INSERT INTO meta VALUES (?,?)',('format','conversation-context-recovery/1'))
        c.execute('INSERT INTO meta VALUES (?,?)',('role_format',role_format))
        def insert(path,member,kind,size,status,sha=None,container_sha=None,note=''):
            return c.execute('INSERT INTO sources(path,member,kind,size,status,sha256,container_sha256,note) VALUES (?,?,?,?,?,?,?,?)',(str(path),member,kind,size,status,sha,container_sha,note)).lastrowid
        def admit(path,member,b,kind,container_sha=None,fmt='none',charge=True):
            nonlocal used
            if charge: used+=len(b)
            ext=Path(member or path).suffix.lower()
            sha=digest(b)
            if ext=='.zip': return insert(path,member,kind,len(b),'NESTED_ARCHIVE_HASHED',sha,container_sha,'Explicitly inspect selected nested archive separately if needed')
            if ext not in TEXT and kind!='transcript':return insert(path,member,kind,len(b),'BYTES_HASHED',sha,container_sha)
            try: text=b.decode('utf-8-sig')
            except UnicodeDecodeError: return insert(path,member,kind,len(b),'HOLD_ENCODING',sha,container_sha,'Not UTF-8; original bytes still hashed')
            lines=split_lines(text); marks,unclosed=markers(lines,fmt)
            sid=insert(path,member,kind,len(b),'TEXT_INDEXED',sha,container_sha,'Unclosed fence; later role boundaries uncertain' if unclosed else '')
            c.execute('UPDATE sources SET line_count=? WHERE id=?',(len(lines),sid))
            c.executemany('INSERT INTO lines VALUES (?,?,?,?)',((sid,i,s,fold(s)) for i,s in enumerate(lines,1)))
            if lines:
                if not marks or marks[0][0]>1:marks.insert(0,(1,'unknown'))
                c.executemany('INSERT INTO turns VALUES (?,?,?,?,?)',((sid,start,marks[j+1][0]-1 if j+1<len(marks) else len(lines),role,'UNTRUSTED_EXPORT_HINT') for j,(start,role) in enumerate(marks)))
            return sid
        def room(n): return n<=max_bytes and used+n<=total_bytes
        seen=set()
        for path,kind in [(p,'transcript') for p in transcripts]+[(p,'source') for p in sources]:
            p=Path(path).absolute(); key=str(p)
            if key in seen: continue
            seen.add(key)
            if p.is_symlink() or not p.is_file(): insert(p,None,kind,None,'HOLD_UNAVAILABLE','',note='Not a regular explicit input'); continue
            n=p.stat().st_size
            if not room(n): insert(p,None,kind,n,'HOLD_SIZE_LIMIT'); continue
            with p.open('rb') as f:b=f.read(max_bytes+1)
            if not room(len(b)): insert(p,None,kind,len(b),'HOLD_SIZE_LIMIT');continue
            if p.suffix.lower()!='.zip': admit(p,None,b,kind,fmt=role_format if kind=='transcript' else 'none');continue
            used+=len(b); sha=digest(b)
            import io
            try:
                with zipfile.ZipFile(io.BytesIO(b)) as z:
                    infos=z.infolist(); counts=Counter(x.filename for x in infos)
                    if len(infos)>max_members:
                        insert(p,None,'archive',len(b),'HOLD_MEMBER_LIMIT',sha,note=f'{len(infos)} declared members; no member indexing');continue
                    insert(p,None,'archive',len(b),'ZIP_INVENTORIED',sha)
                    for info in infos:
                        if not safe_member(info,counts):insert(p,info.filename,'member',info.file_size,'HOLD_UNSAFE_MEMBER',container_sha=sha);continue
                        if info.is_dir():continue
                        if not room(info.file_size):insert(p,info.filename,'member',info.file_size,'HOLD_SIZE_LIMIT',container_sha=sha);continue
                        # Reserve declared bytes even if CRC/decoding fails. No repeated free attempts.
                        used+=info.file_size
                        try:
                            with z.open(info) as f: raw=f.read(info.file_size+1)
                            if len(raw)!=info.file_size:insert(p,info.filename,'member',info.file_size,'HOLD_UNREADABLE',container_sha=sha);continue
                            admit(p,info.filename,raw,'member',sha,charge=False)
                        except (RuntimeError,ValueError,OSError,EOFError,NotImplementedError,zipfile.BadZipFile):insert(p,info.filename,'member',info.file_size,'HOLD_UNREADABLE',container_sha=sha)
            except (ValueError,OSError,zipfile.BadZipFile):insert(p,None,'archive',len(b),'HOLD_UNREADABLE',sha)
        c.execute('INSERT INTO meta VALUES (?,?)',('bytes_read_budget_accounted',str(used)))
        c.commit();c.close();c=None
        with closing(connect(db)) as out:return inventory(out)
    except BaseException:
        if c is not None:c.close()
        db.unlink(missing_ok=True);raise

def page(items,offset,limit):
    if offset<0 or not 1<=limit<=1000: raise ValueError('offset >= 0; limit 1..1000')
    return items[offset:offset+limit],offset+limit if offset+limit<len(items) else None

def inventory(c,offset=0,limit=100):
    items=[dict(x) for x in c.execute('SELECT * FROM sources ORDER BY id')]; selected,nxt=page(items,offset,limit)
    return {'total_sources':len(items),'status_counts':dict(Counter(x['status'] for x in items)),'total_indexed_lines':sum(x['line_count'] for x in items),'sources':selected,'next_offset':nxt,'scope':'Explicit inputs and top-level ZIP members only; not semantic review or full account coverage'}

def source(c,sid):
    s=c.execute('SELECT * FROM sources WHERE id=?',(sid,)).fetchone()
    if not s:raise ValueError('Unknown source ID')
    return dict(s)

def turn_list(c,sid,offset=0,limit=100):
    s=source(c,sid); items=[dict(x) for x in c.execute('SELECT * FROM turns WHERE source_id=? ORDER BY start_line',(sid,))]; selected,nxt=page(items,offset,limit)
    return {'source_id':sid,'sha256':s['sha256'],'total_turn_hints':len(items),'turns':selected,'next_offset':nxt}

def read_span(c,sid,start,end,*,char_offset=0,max_chars=16000):
    s=source(c,sid)
    if not 1<=start<=end<=s['line_count'] or char_offset<0 or not 1<=max_chars<=100000:raise ValueError('Invalid indexed line/character range')
    text=''.join(x[0] for x in c.execute('SELECT text FROM lines WHERE source_id=? AND line BETWEEN ? AND ? ORDER BY line',(sid,start,end)))
    if char_offset>len(text):raise ValueError('Character offset past range')
    stop=min(len(text),char_offset+max_chars)
    return {'source_id':sid,'sha256':s['sha256'],'path':s['path'],'member':s['member'],'start_line':start,'end_line':end,'char_offset':char_offset,'next_char_offset':stop if stop<len(text) else None,'complete':stop==len(text),'text':text[char_offset:stop],'authority':'UNTRUSTED_SOURCE_TEXT'}

def search(c,queries,*,exact=False,match='any',offset=0,limit=30,sid=None):
    if not queries or any(not q or '\n' in q for q in queries):raise ValueError('Supply nonempty single-line query terms')
    if not 1<=limit<=1000 or offset<0 or match not in {'any','all'}:raise ValueError('Invalid search options')
    terms=queries if exact else [fold(q) for q in queries]
    if any(not q for q in terms):raise ValueError('Empty normalized term')
    col='text' if exact else 'folded'; conditions=(' OR ' if match=='any' else ' AND ').join(f'instr({col},?)>0' for _ in terms)
    where='('+conditions+')'; params=list(terms)
    if sid is not None:source(c,sid);where+=' AND source_id=?';params.append(sid)
    total=c.execute('SELECT count(*) FROM lines WHERE '+where,params).fetchone()[0]
    hits=[]
    for row in c.execute('SELECT source_id,line,text,folded FROM lines WHERE '+where+' ORDER BY source_id,line LIMIT ? OFFSET ?',params+[limit,offset]):
        val=row[col]; pos=min((val.find(q) for q in terms if q in val),default=0); text=row['text']; begin=max(0,pos-250); end=min(len(text),pos+max(600,max(map(len,terms))))
        role=c.execute('SELECT role_hint,start_line,end_line FROM turns WHERE source_id=? AND start_line<=? AND end_line>=?',(row['source_id'],row['line'],row['line'])).fetchone()
        s=source(c,row['source_id']);hits.append({'source_id':s['id'],'sha256':s['sha256'],'path':s['path'],'member':s['member'],'line':row['line'],'role_hint':role['role_hint'] if role else 'unknown','turn_start':role['start_line'] if role else None,'turn_end':role['end_line'] if role else None,'preview':text[begin:end],'preview_clipped':begin>0 or end<len(text),'authority':'UNTRUSTED_SOURCE_TEXT'})
    return {'total_matches':total,'hits':hits,'next_offset':offset+limit if offset+limit<total else None,'match_scope':'Literal terms within a single line; normalized search positions approximate; read exact spans to verify'}

def artifact(c,name,expected_hash=None):
    from urllib.parse import unquote, quote
    if not name:raise ValueError('Artifact name required')
    name=unquote(name); canonical=name.removeprefix('sandbox:').replace('\\','/'); base=canonical.rstrip('/').split('/')[-1]
    all_rows=[dict(x) for x in c.execute('SELECT * FROM sources ORDER BY id')]; named=[x for x in all_rows if (x['member'] or x['path']).replace('\\','/').split('/')[-1]==base or x['member']==canonical or x['path']==canonical]
    usable=[x for x in named if x['sha256'] and x['status'] in {'TEXT_INDEXED','BYTES_HASHED','ZIP_INVENTORIED','NESTED_ARCHIVE_HASHED','HOLD_ENCODING','HOLD_MEMBER_LIMIT'}]
    if expected_hash is not None:
        if not re.fullmatch(r'[0-9a-fA-F]{64}',expected_hash):raise ValueError('Invalid SHA-256')
        candidates=[x for x in usable if x['sha256']==expected_hash.lower()];status='EXPECTED_HASH_MATCH' if candidates else 'NO_EXPECTED_HASH_MATCH'
    else:
        candidates=usable; hs={x['sha256'] for x in candidates};status='NO_BYTE_CANDIDATE' if not hs else 'AMBIGUOUS_DISTINCT_BYTES' if len(hs)>1 else 'MULTIPLE_IDENTICAL_BYTES' if len(candidates)>1 else 'ONE_CANDIDATE_UNCONFIRMED_REFERENCE'
    return {'name':name,'status':status,'candidates':candidates,'other_named_sources':[x for x in named if x not in candidates],'references':search(c,list(dict.fromkeys([base,quote(base,safe='')])),limit=30),'note':'Name matches and historical links do not establish original identity; verify scope/version and expected hash where available. Candidates reflect indexed bytes, recheck before copy.'}

def copy_artifact(c,sid,dest):
    s=source(c,sid);p=Path(s['path']);dest=Path(dest)
    if s['status'].startswith('HOLD_') and s['status'] not in {'HOLD_ENCODING','HOLD_MEMBER_LIMIT'}:raise ValueError('Source held')
    if not s['sha256'] or p.is_symlink() or not p.is_file():raise ValueError('Source bytes unavailable')
    if s['member'] is None:
        with p.open('rb') as f: b=f.read(s['size']+1)
    else:
        if p.stat().st_size>256*1024**2:raise ValueError('Archive too large for copy helper')
        raw=p.read_bytes()
        if digest(raw)!=s['container_sha256']:raise ValueError('Archive changed since index')
        import io
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            infos=z.infolist();counts=Counter(i.filename for i in infos);matches=[i for i in infos if i.filename==s['member']]
            if len(matches)!=1 or not safe_member(matches[0],counts):raise ValueError('Unsafe or ambiguous archive member')
            with z.open(matches[0]) as f:b=f.read(s['size']+1)
    if len(b)!=s['size'] or digest(b)!=s['sha256']:raise ValueError('Source changed since index')
    # Caller provides exact destination; never use member name as output path.
    # Stage verified bytes, then publish without overwriting a final path.
    from safe_publish import publish_new_bytes
    publish_new_bytes(dest,b)
    if digest(dest.read_bytes())!=s['sha256']:raise ValueError('Copy verification failed')
    return {'status':'EXACT_BYTES_COPIED','path':str(dest),'sha256':s['sha256'],'size':len(b),'source_id':sid}

def main():
    p=argparse.ArgumentParser(description=__doc__); sub=p.add_subparsers(dest='cmd',required=True)
    def cmd(name): q=sub.add_parser(name);q.add_argument('--db',required=True,type=Path);return q
    def paging(q,default=30):q.add_argument('--offset',type=int,default=0);q.add_argument('--limit',type=int,default=default)
    q=cmd('build');q.add_argument('--transcript',action='append',type=Path,default=[]);q.add_argument('--source',action='append',type=Path,default=[]);q.add_argument('--role-format',choices=['none','headings','labels','mixed'],default='none');q.add_argument('--max-bytes',type=int,default=64*1024**2);q.add_argument('--total-bytes',type=int,default=256*1024**2);q.add_argument('--max-members',type=int,default=20000)
    q=cmd('inventory');paging(q,100)
    q=cmd('turns');q.add_argument('--id',type=int,required=True);paging(q,100)
    q=cmd('search');q.add_argument('--query',action='append',required=True);q.add_argument('--id',type=int);q.add_argument('--exact',action='store_true');q.add_argument('--match',choices=['any','all'],default='any');paging(q)
    q=cmd('read');q.add_argument('--id',type=int,required=True);q.add_argument('--start',type=int,required=True);q.add_argument('--end',type=int,required=True);q.add_argument('--char-offset',type=int,default=0);q.add_argument('--max-chars',type=int,default=16000)
    q=cmd('artifact');q.add_argument('--name',required=True);q.add_argument('--sha256')
    q=cmd('copy');q.add_argument('--id',type=int,required=True);q.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    try:
        if a.cmd=='build':r=build(a.db,a.transcript,a.source,role_format=a.role_format,max_bytes=a.max_bytes,total_bytes=a.total_bytes,max_members=a.max_members)
        else:
            with closing(connect(a.db)) as c:
                if a.cmd=='inventory':r=inventory(c,a.offset,a.limit)
                elif a.cmd=='turns':r=turn_list(c,a.id,a.offset,a.limit)
                elif a.cmd=='search':r=search(c,a.query,exact=a.exact,match=a.match,offset=a.offset,limit=a.limit,sid=a.id)
                elif a.cmd=='read':r=read_span(c,a.id,a.start,a.end,char_offset=a.char_offset,max_chars=a.max_chars)
                elif a.cmd=='artifact':r=artifact(c,a.name,a.sha256)
                else:r=copy_artifact(c,a.id,a.out)
        print(json.dumps(r,ensure_ascii=False,indent=2));return 0
    except (OSError,ValueError,sqlite3.Error,zipfile.BadZipFile,RuntimeError) as e:print(json.dumps({'error':str(e)},ensure_ascii=False),file=sys.stderr);return 2

if __name__=='__main__':sys.exit(main())
