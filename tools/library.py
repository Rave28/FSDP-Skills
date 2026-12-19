"""FSDP library: local structural checks, explicit indexing and reproducible packages.
No network, no Skill execution, no native installation. Historical holds are not installable.
"""
import argparse, ast, csv, hashlib, io, json, pathlib, re, stat, tempfile, zipfile
from pathlib import Path, PurePosixPath

MAX_FILES=20000
MAX_BYTES=100_000_000
NAME=re.compile(r'[a-z0-9]+(?:-[a-z0-9]+)*\Z')
SECRET=re.compile(rb'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----|\bgh[pousr]_[A-Za-z0-9]{30,}\b|\bgithub_pat_[A-Za-z0-9_]{50,}\b|\bsk-(?:proj-|live-)?[A-Za-z0-9_-]{32,}\b|\bAKIA[0-9A-Z]{16}\b')

def need(ok,msg):
    if not ok: raise ValueError(msg)

def sha(data): return hashlib.sha256(data).hexdigest()

def safe_path(name):
    need(isinstance(name,str) and name and '\\' not in name and ':' not in name and '\x00' not in name,'unsafe path')
    p=PurePosixPath(name)
    need(not p.is_absolute() and str(p)==name and all(x not in ('','.','..') for x in p.parts),'unsafe path: '+name)
    return p

def allowed_member(name):
    p=safe_path(name); lower=[x.lower() for x in p.parts]
    need(not any(x in ('.git','__pycache__','.env','private','sealed','protected-evaluation') or x.startswith('.env.') for x in lower),'excluded path: '+name)
    need(p.suffix.lower() not in {'.pem','.key','.p12','.pfx','.pyc','.zip','.db','.sqlite'},'excluded file: '+name)
    need(p.name not in ('heldout_frozen.json','HELDOUT_SHA256.txt'),'protected evaluation: '+name)
    return p

def file_map(root):
    need(root.is_dir() and not root.is_symlink(),'invalid skill root')
    out={}; total=0
    for f in sorted(root.rglob('*')):
        need(not f.is_symlink(),'symlink forbidden: '+str(f))
        if f.is_dir(): continue
        rel=f.relative_to(root).as_posix(); allowed_member(rel)
        need(f.is_file(),'not a regular file: '+rel)
        b=f.read_bytes(); total+=len(b)
        need(total<=MAX_BYTES and len(out)<MAX_FILES,'skill bounds exceeded')
        need(not SECRET.search(b),'possible credential: '+rel)
        out[rel]=sha(b)
    return out

def frontmatter(root,name):
    p=root/'SKILL.md'; need(p.is_file(),'missing SKILL.md: '+name)
    t=p.read_text(encoding='utf-8'); lines=t.splitlines()
    need(lines and lines[0]=='---' and '---' in lines[1:],'missing frontmatter: '+name)
    end=lines.index('---',1); raw='\n'.join(lines[1:end]);
    try: import yaml
    except ImportError: yaml=None
    if yaml:
        y=yaml.safe_load(raw); need(isinstance(y,dict) and set(y)=={'name','description'} and y['name']==name and isinstance(y['description'],str) and y['description'].strip(),'bad frontmatter: '+name)
        mode='YAML'
    else:
        need(re.search(r'^name:\s*'+re.escape(name)+r'\s*$',raw,re.M) is not None and re.search(r'^description:\s*\S',raw,re.M) is not None,'bad basic frontmatter: '+name)
        mode='BASIC'
    p=root/'agents/openai.yaml';need(p.is_file() and p.stat().st_size>0,'missing UI metadata: '+name)
    if yaml: need(isinstance(yaml.safe_load(p.read_text(encoding='utf-8')),dict),'invalid UI metadata: '+name)
    return mode

def load_catalog(root):
    c=json.loads((root/'catalog/library.json').read_text(encoding='utf-8'))
    need(c.get('schema')==1 and c.get('state') in ('BOOTSTRAP_EMPTY','IMPORTED') and isinstance(c.get('skills'),list),'invalid catalog')
    return c

def check(root):
    root=Path(root); c=load_catalog(root); seen=set(); admitted=set(); held=0; files=0; modes=set(); errors=[]
    for r in c['skills']:
        n=r.get('name'); need(isinstance(n,str) and NAME.fullmatch(n) and n not in seen,'bad or duplicate skill identity'); seen.add(n)
        p=root/'skills'/n
        if r.get('status')=='HOLD':
            need(not p.exists() and not r.get('files') and r.get('reason'),'held skill must not be active: '+n); held+=1; continue
        need(r.get('status')=='ADMITTED','unsupported status: '+n)
        if 'redistribution_hold' in r:
            reason = r['redistribution_hold']
            need(isinstance(reason, str) and reason.strip(), 'invalid redistribution hold: ' + n)
        actual=file_map(p); need(actual==r.get('files'),'file closure mismatch: '+n)
        modes.add(frontmatter(p,n)); admitted.add(n); files+=len(actual)
        for rel in actual:
            f=p/rel
            if f.suffix=='.py': ast.parse(f.read_text(encoding='utf-8'),filename=str(f))
    s=root/'skills'; need(not s.is_symlink(),'symlink skills directory')
    actual=set(x.name for x in s.iterdir()) if s.exists() else set()
    need(actual==admitted,'unindexed active paths: '+str(sorted(actual^admitted)))
    need((c['state']=='IMPORTED' and bool(admitted)) or (c['state']=='BOOTSTRAP_EMPTY' and not seen),'state/count mismatch')
    return {'state':c['state'],'admitted':len(admitted),'held':held,'files':files,'frontmatter_modes':sorted(modes),'scope':'Static file closure, frontmatter and Python syntax; no Skill execution, installation or model-performance claim.'}

def check_adoption_scope(root, name):
    records = root / 'provenance/reconciliation'
    workfront = records / 'WORKFRONT.csv'
    scope = records / 'RM1_OWNER_SCOPE_EXCLUSIONS_20261201.json'
    excluded = set()
    if workfront.exists():
        with workfront.open(encoding='utf-8', newline='') as stream:
            rows = csv.DictReader(stream, strict=True)
            need({'name', 'status'} <= set(rows.fieldnames or []), 'invalid adoption workfront')
            for row in rows:
                need(row['name'] and row['status'] and None not in row, 'invalid adoption workfront row')
                if row['status'] == 'EXCLUDED_OWNER_SCOPE':
                    excluded.add(row['name'])
    if scope.exists():
        recorded = json.loads(scope.read_text(encoding='utf-8'))['excluded_rows']
        need(isinstance(recorded, list), 'invalid RM1 scope exclusions')
        names = {row['name'] for row in recorded}
        need(workfront.is_file() and excluded == names, 'adoption scope records disagree')
    need(name not in excluded, 'skill excluded from adoption: ' + name)

def package(root,name,out):
    root=Path(root)
    check_adoption_scope(root, name)
    check(root); r=next((x for x in load_catalog(root)['skills'] if x['name']==name),None)
    need(r is not None and r['status']=='ADMITTED','skill not admitted')
    need('redistribution_hold' not in r, 'redistribution hold: ' + str(r.get('redistribution_hold')))
    p=Path(out)/name/'skill.zip'; p.parent.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(p,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for rel in sorted(r['files']):
            info=zipfile.ZipInfo(name+'/'+rel,(1980,1,1,0,0,0)); info.compress_type=zipfile.ZIP_DEFLATED; info.external_attr=(stat.S_IFREG|0o644)<<16
            z.writestr(info,(root/'skills'/name/rel).read_bytes())
    with zipfile.ZipFile(p) as z:
        need(z.testzip() is None and {x:sha(z.read(name+'/'+x)) for x in r['files']}==r['files'],'package verification failed')
    return p

def read_seed(path):
    with zipfile.ZipFile(path) as z:
        infos=z.infolist(); need(len(infos)<=MAX_FILES and sum(i.file_size for i in infos)<=MAX_BYTES,'seed limits exceeded')
        names=[i.filename for i in infos]; need(len(names)==len(set(names)),'duplicate seed path')
        need('SEED_MANIFEST.json' in names,'missing seed manifest')
        for i in infos:
            p=safe_path(i.filename); need(not i.is_dir() and not stat.S_ISLNK(i.external_attr>>16),'unsupported zip entry')
            if p.name=='SEED_MANIFEST.json' and len(p.parts)==1: continue
            need((p.parts[0]=='skills' and len(p.parts)>=3) or str(p) in ('catalog/library.json','provenance/initial-import.json'),'seed path outside allowlist')
            allowed_member(i.filename)
        manifest=json.loads(z.read('SEED_MANIFEST.json')); data={n:z.read(n) for n in names if n!='SEED_MANIFEST.json'}
        need(manifest=={n:sha(b) for n,b in data.items()},'seed manifest mismatch')
        need(not any(SECRET.search(b) for b in data.values()),'possible credential in seed')
        return data

def import_seed(root,path,expected):
    root=Path(root); need(sha(Path(path).read_bytes())==expected,'seed archive identity mismatch')
    data=read_seed(path)
    with tempfile.TemporaryDirectory() as t:
        stage=Path(t)
        for n,b in data.items():
            p=stage/n; p.parent.mkdir(parents=True,exist_ok=True); p.write_bytes(b)
        result=check(stage)
    existing=root/'catalog/library.json'
    if existing.exists(): need(load_catalog(root)=={'schema':1,'state':'BOOTSTRAP_EMPTY','skills':[]},'catalog is not empty; reconcile instead')
    for n in data:
        p=root/n
        need(not any(q.is_symlink() for q in [p,*p.parents] if q==root or root in q.parents),'symlink destination')
        need(not p.exists() or n=='catalog/library.json','existing destination: '+n)
    # Fully validated before writes; no overwrite except the exact empty catalog.
    for n,b in data.items():
        p=root/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
    check(root);return result

def reindex(root,name,note):
    # Accept one owner or several: a multi-owner change must reindex atomically,
    # because the closing check would fail (and roll back) on every owner not yet updated.
    names=[name] if isinstance(name,str) else list(name)
    root=Path(root); c=load_catalog(root)
    need(bool(names) and len(set(names))==len(names) and note.strip(),'explicit admitted owner(s) and reason required')
    staged=[]
    for n in names:
        r=next((x for x in c['skills'] if x['name']==n),None)
        need(r is not None and r['status']=='ADMITTED','explicit admitted owner and reason required: '+str(n))
        p=root/'skills'/n; new=file_map(p); frontmatter(p,n)
        for rel in new:
            if rel.endswith('.py'): ast.parse((p/rel).read_text(encoding='utf-8'))
        staged.append((r,new))
    for r,new in staged:
        r['previous_file_map_sha256']=sha(json.dumps(r['files'],sort_keys=True).encode());r['files']=new;r['last_change_note']=note
    path=root/'catalog/library.json'; old=path.read_bytes(); path.write_text(json.dumps(c,ensure_ascii=False,indent=2,sort_keys=True)+'\n',encoding='utf-8')
    try: return check(root)
    except Exception: path.write_bytes(old);raise

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[1]); sub=p.add_subparsers(dest='op',required=True)
    sub.add_parser('check'); q=sub.add_parser('package', help='build a scope-eligible adoption package');q.add_argument('skill');q.add_argument('--out',type=Path,default=Path('dist'))
    q=sub.add_parser('import-seed');q.add_argument('archive',type=Path);q.add_argument('--sha256',required=True);q.add_argument('--apply',action='store_true',required=True)
    q=sub.add_parser('reindex');q.add_argument('skill',nargs='+',help='one or more owners, reindexed atomically');q.add_argument('--note',required=True)
    a=p.parse_args()
    try:
        r=check(a.root) if a.op=='check' else {'package':str(package(a.root,a.skill,a.out))} if a.op=='package' else import_seed(a.root,a.archive,a.sha256) if a.op=='import-seed' else reindex(a.root,a.skill,a.note)
        print(json.dumps(r,ensure_ascii=False,indent=2))
    except (ValueError,OSError,SyntaxError,KeyError,TypeError,csv.Error,zipfile.BadZipFile) as e: p.exit(2,'ERROR: '+str(e)+'\n')
if __name__=='__main__': main()
