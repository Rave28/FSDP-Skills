#!/usr/bin/env python3
"""PKH/1 local packet builder, byte verifier and advisory three-way return projection.
No account access, semantic redaction, authentication, permission grant, extraction,
code execution from payloads, or mutation of a project state. Trusted local staging only.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys
import tempfile
import unicodedata
import zipfile
from collections import defaultdict, deque

SCHEMA = 'PKH/1'
MANIFEST = 'MANIFEST.json'
PURPOSES = {'CONTINUATION', 'VERIFICATION', 'INDEPENDENT_EVALUATION', 'ADVISORY', 'KNOWLEDGE_TRANSFER', 'REPRODUCTION'}
ROLES = {'START','TASK','STATE','CLAIMS','DECISIONS','SOURCE','INPUT','CODE','ENVIRONMENT','RUN_CARD','CHECK','EXPECTED_OUTPUT','RUBRIC','CANDIDATE','GAPS','POINTER','HISTORY','METHOD','RESULT','RETURN_DELTA','PRIOR_EVALUATION','REFERENCE_ANSWER','HOLDOUT'}
BLIND_COMMON = {'START','TASK','INPUT','CODE','ENVIRONMENT','RUBRIC','GAPS'}
ALWAYS_WITHHELD = {'REFERENCE_ANSWER','HOLDOUT'}
BLIND_SUFFIX = {'.md','.txt','.json','.csv','.tsv','.py','.r','.jl','.js','.ts','.yaml','.yml','.tex'}
SOURCE_STATUS = {'OPENED_ORIGINAL_BYTES','OPENED_TEXT','METADATA_OR_SEARCH_HIT','SOURCE_REPORTED','UNAVAILABLE','PRODUCED_LOCAL'}
MODES = {'COPIED_ALLOWED','SANITIZED_DERIVATIVE','POINTER_ONLY'}
MAX_FILE = 64 * 1024 * 1024
MAX_TOTAL = 256 * 1024 * 1024
MAX_MEMBERS = 1024
MAX_MANIFEST = 4 * 1024 * 1024
SCOPE_KEYS = {'packet_id','revision','origin','destination','branch','purpose','kind','evaluation_mode','parent'}
ITEM_KEYS = {'id','path','role','revision','classification','mode','source_status','evidence_class','original_sha256','sha256','size','routes'}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def canonical(obj):
    return json.dumps(obj,sort_keys=True,separators=(',',':'),ensure_ascii=True,allow_nan=False).encode('utf-8')


def fingerprint(obj):
    return sha(canonical(obj))


def is_sha(x):
    return isinstance(x,str) and bool(re.fullmatch('[0-9a-f]{64}',x))


def opaque(x):
    return isinstance(x,str) and bool(re.fullmatch('[A-Za-z0-9_.:-]{1,128}',x))


def fields(obj, keys, msg):
    require(isinstance(obj,dict) and set(obj)==keys,msg)


def parse(raw):
    def pairs(seq):
        out={}
        for k,v in seq:
            require(k not in out,'duplicate JSON key')
            out[k]=v
        return out
    def bad(_):
        raise ValueError('nonfinite JSON number')
    return json.loads(raw,object_pairs_hook=pairs,parse_constant=bad)


def read_json(path, limit=MAX_MANIFEST):
    return parse(read_bounded(Path(path),limit))


def read_bounded(p, limit=MAX_FILE):
    require(p.is_file() and not p.is_symlink(),'regular file required')
    require(p.stat().st_size<=limit,'local file limit exceeded')
    raw=p.read_bytes()
    require(len(raw)<=limit,'local file limit exceeded')
    return raw


def path_key(name):
    require(isinstance(name,str) and 0<len(name)<=512 and name==unicodedata.normalize('NFC',name),'invalid or non-NFC path')
    require(not any(ord(c)<32 or ord(c)==127 or unicodedata.category(c) in {'Cf','Cs'} for c in name),'control character in path')
    require(not any(c in name for c in '\\:<>"|?*'),'nonportable path character')
    parts=name.split('/')
    for p in parts:
        require(p not in {'','.','..'} and len(p)<=255 and not p.endswith((' ','.')),'unsafe path segment')
        require(p.split('.')[0].upper() not in {'CON','PRN','AUX','NUL',*(f'COM{i}' for i in range(1,10)),*(f'LPT{i}' for i in range(1,10))},'reserved path segment')
    return name.casefold()


def validate_scope(s):
    fields(s,SCOPE_KEYS,'invalid scope fields')
    require(all(opaque(s[k]) for k in ('packet_id','revision','origin','destination','branch')),'invalid scope identifier')
    require(s['purpose'] in PURPOSES and s['kind'] in {'HANDOFF','RETURN'},'invalid purpose or kind')
    require(s['evaluation_mode'] in ({'SOLVE','JUDGE'} if s['purpose']=='INDEPENDENT_EVALUATION' else {'NONE'}),'evaluation mode incompatible')
    if s['kind']=='RETURN':
        fields(s['parent'],{'packet_id','archive_sha256'},'return parent required')
        require(opaque(s['parent']['packet_id']) and is_sha(s['parent']['archive_sha256']),'invalid parent identity')
        require(s['parent']['packet_id']!=s['packet_id'],'return needs its own identity')
    else:
        require(s['parent'] is None,'handoff cannot claim return parent')


def review_key(scope, item):
    # Identifies what was reviewed; it does not create or authenticate a review.
    return fingerprint({'schema':SCHEMA,'scope':scope,'item':item})


def packet_review_key(scope,items):
    # Joint disclosure review binds the complete selected envelope, not only each item.
    return fingerprint({'schema':SCHEMA,'scope':scope,'items':items,'review_kind':'WHOLE_PACKET'})


def validate_item(s, i):
    fields(i,ITEM_KEYS,'invalid item fields')
    require(all(opaque(i[k]) for k in ('id','revision','evidence_class')),'invalid item identifier')
    k=path_key(i['path']); require(k.split('/')[0]!=MANIFEST.casefold(),'reserved manifest path')
    require(i['role'] in ROLES and i['role'] not in ALWAYS_WITHHELD,'role prohibited in a destination packet')
    require(i['classification']=='ORDINARY','protected or unknown item cannot enter packet')
    require(i['mode'] in MODES and i['source_status'] in SOURCE_STATUS,'invalid mode/source status')
    require(is_sha(i['sha256']) and type(i['size']) is int and 0<=i['size']<=MAX_FILE,'invalid payload identity')
    require(i['original_sha256'] is None or (i['source_status']=='OPENED_ORIGINAL_BYTES' and is_sha(i['original_sha256'])),'invalid original digest')
    if i['mode']=='COPIED_ALLOWED':
        require(i['source_status']=='OPENED_ORIGINAL_BYTES' and i['original_sha256']==i['sha256'],'copy does not bind inspected original')
    if i['mode']=='POINTER_ONLY' or i['role']=='POINTER':
        require(i['mode']=='POINTER_ONLY' and i['role']=='POINTER','pointer role/mode must agree')
    if i['source_status']=='UNAVAILABLE':
        require(i['mode']=='POINTER_ONLY','unavailable original cannot provide content')
    if s['kind']=='HANDOFF':
        require(i['role']!='RETURN_DELTA','return delta not an input')
    if s['kind']=='HANDOFF' and s['purpose']=='INDEPENDENT_EVALUATION':
        allowed=BLIND_COMMON | ({'CANDIDATE'} if s['evaluation_mode']=='JUDGE' else set())
        require(i['role'] in allowed,'evaluation role not permitted in this phase')
        require(Path(i['path']).suffix.lower() in BLIND_SUFFIX,'opaque/nested payload refused in evaluation input')
        require(i['mode']!='POINTER_ONLY','blind input may not follow unrestricted pointers')
    require(isinstance(i['routes'],list),'routes must be a list')
    for route in i['routes']:
        require(isinstance(route,list) and route,'empty route')
        seen=set()
        for d in route:
            fields(d,{'id','record_sha256','basis'},'invalid dependency fields')
            require(opaque(d['id']) and is_sha(d['record_sha256']) and d['basis'] in {'PAYLOAD','ORIGINAL'},'invalid dependency')
            require(d['id'] not in seen,'duplicate dependency');seen.add(d['id'])


def check_layout(s, items):
    validate_scope(s)
    require(isinstance(items,list) and 0<len(items)<MAX_MEMBERS,'invalid item count')
    ids={};paths=set();roles=defaultdict(list)
    for i in items:
        validate_item(s,i);k=path_key(i['path'])
        require(i['id'] not in ids and k not in paths,'duplicate id/path or case collision')
        ids[i['id']]=i;paths.add(k);roles[i['role']].append(i)
    for p in paths:
        seg=p.split('/')
        require(not any('/'.join(seg[:n]) in paths for n in range(1,len(seg))),'file/directory collision')
    for role,name in [('START','START_HERE.md'),('TASK','RECEIVER_TASK.md'),('GAPS','GAPS_AND_EXCLUSIONS.md')]:
        require(len(roles[role])==1 and roles[role][0]['path']==name,'missing or misplaced '+role)
    if s['kind']=='RETURN':
        require(len(roles['RETURN_DELTA'])==1 and roles['RETURN_DELTA'][0]['path']=='RETURN_DELTA.json' and roles['RESULT'],'return needs delta and result')
    else:
        required={'CONTINUATION':'STATE','VERIFICATION':'CLAIMS','REPRODUCTION':'RUN_CARD'}.get(s['purpose'])
        if required: require(roles[required],'missing required role '+required)
        if s['purpose']=='KNOWLEDGE_TRANSFER':require(roles['CLAIMS'] or roles['METHOD'],'knowledge item missing')
        if s['purpose']=='INDEPENDENT_EVALUATION' and s['evaluation_mode']=='JUDGE':require(roles['CANDIDATE'],'judge needs candidate output')
    require(sum(i['size'] for i in items)<=MAX_TOTAL,'local total payload limit exceeded')
    # Inspect entire declared graph, including alternatives; missing IDs remain gaps.
    incoming={k:set() for k in ids};children=defaultdict(set)
    for k,i in ids.items():
        for r in i['routes']:
            for d in r:
                if d['id'] in ids:
                    incoming[k].add(d['id']);children[d['id']].add(k)
    todo=deque(sorted(k for k in ids if not incoming[k]));order=[]
    while todo:
        k=todo.popleft();order.append(k)
        for child in sorted(children[k]):
            incoming[child].remove(k)
            if not incoming[child]:todo.append(child)
    require(len(order)==len(ids),'cyclic dependency graph')
    return ids,order


def closure(s,items):
    ids,order=check_layout(s,items);res={}
    for k in order:
        i=ids[k];ok=[];blocked=[]
        for j,r in enumerate(i['routes']):
            why=[]
            for d in r:
                q=ids.get(d['id'])
                if q is None:reason='MISSING_DEPENDENCY'
                elif fingerprint(q)!=d['record_sha256']:reason='RECORD_MISMATCH'
                elif res[d['id']]['status']=='HOLD_DEPENDENCY':reason='DEPENDENCY_HELD'
                elif q['mode']=='POINTER_ONLY':reason='POINTER_NOT_PAYLOAD'
                elif d['basis']=='ORIGINAL' and q['mode']!='COPIED_ALLOWED':reason='ORIGINAL_NOT_EMBEDDED'
                else:continue
                why.append({'id':d['id'],'reason':reason})
            if why:blocked.append({'route':j,'blocked':why})
            else:ok.append(j)
        status='POINTER_ONLY' if i['mode']=='POINTER_ONLY' else ('HOLD_DEPENDENCY' if i['routes'] and not ok else 'PAYLOAD_PRESENT')
        res[k]={'status':status,'evidence_class':i['evidence_class'],'satisfied_routes':ok,'blocked_routes':blocked,'declared_routes':len(i['routes'])}
    return res


def staged(root, name):
    path_key(name);p=root
    for part in name.split('/'):
        p=p/part
        require(not p.is_symlink(),'symlink in staging path')
    return read_bounded(p)


def pack(root,plan,output):
    fields(plan,{'schema','scope','items','reviews'},'invalid private plan fields')
    require(plan['schema']==SCHEMA,'unsupported schema')
    s=plan['scope'];items=plan['items'];check_layout(s,items)
    require(isinstance(plan['reviews'],list),'reviews must be list')
    receipts=defaultdict(list)
    for r in plan['reviews']:
        fields(r,{'binding','outcome'},'invalid private review')
        require(is_sha(r['binding']) and r['outcome'] in {'PASS','FAIL'},'invalid review value');receipts[r['binding']].append(r['outcome'])
    require(set(receipts[packet_review_key(s,items)])=={'PASS'},'whole-packet review missing, stale or conflicting')
    root=Path(root).resolve(strict=True);require(root.is_dir(),'staging directory required')
    payload={}
    for i in items:
        require(set(receipts[review_key(s,i)])=={'PASS'},'review missing, stale or conflicting for '+i['id'])
        b=staged(root,i['path']);require(len(b)==i['size'] and sha(b)==i['sha256'],'staging payload changed for '+i['id']);payload[i['path']]=b
    # No unlisted files, private receipts, exclusions ledger or source workspace are copied.
    m=canonical({'schema':SCHEMA,'scope':s,'items':items})
    require(len(m)<=MAX_MANIFEST,'manifest too large')
    output=Path(output);require(output.parent.is_dir() and not output.exists() and not output.is_symlink(),'new output path required')
    require(not output.resolve().is_relative_to(root),'output must be outside staging')
    fd,tmp=tempfile.mkstemp(prefix='.pkh-',suffix='.zip',dir=output.parent);os.close(fd)
    try:
        with zipfile.ZipFile(tmp,'w',zipfile.ZIP_DEFLATED) as z:
            z.writestr(MANIFEST,m)
            for name in sorted(payload):z.writestr(name,payload[name])
        report=verify(tmp)
        # Atomic no-overwrite publication within the trusted local filesystem where supported.
        os.link(tmp,output)
        require(verify(output)['archive_sha256']==report['archive_sha256'],'published byte mismatch')
        return report
    finally:
        Path(tmp).unlink(missing_ok=True)


def archive_bytes(path):
    return read_bounded(Path(path),MAX_TOTAL+MAX_MANIFEST+4*1024*1024)


def checked_archive(path, expected=None):
    import io
    raw=archive_bytes(path);digest=sha(raw)
    if expected is not None:require(is_sha(expected) and digest==expected,'archive pin mismatch')
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        infos=z.infolist();require(1<len(infos)<=MAX_MEMBERS,'invalid ZIP member count')
        seen=set();names=set();total=0
        for info in infos:
            require(info.orig_filename==info.filename,'truncated or altered ZIP name')
            k=path_key(info.filename);require(k not in seen,'duplicate/colliding ZIP name');seen.add(k);names.add(info.filename)
            require(not info.is_dir() and not info.flag_bits&1,'directory or encrypted member refused')
            t=stat.S_IFMT(info.external_attr>>16)
            require(t in {0,stat.S_IFREG},'nonregular ZIP member refused')
            require(0<=info.file_size<=(MAX_MANIFEST if info.filename==MANIFEST else MAX_FILE),'member size exceeds local bound');total+=info.file_size
        require(total<=MAX_TOTAL+MAX_MANIFEST and MANIFEST in names,'ZIP budget or manifest invalid')
        mraw=z.read(MANIFEST);m=parse(mraw);fields(m,{'schema','scope','items'},'invalid manifest fields');require(m['schema']==SCHEMA,'unsupported packet schema')
        s=m['scope'];items=m['items'];check_layout(s,items)
        require(names=={MANIFEST}|{i['path'] for i in items},'unlisted or missing members')
        data={}
        for i in items:
            b=z.read(i['path']);require(len(b)==i['size'] and sha(b)==i['sha256'],'payload digest or size mismatch: '+i['id'])
            if s['kind']=='HANDOFF' and s['purpose']=='INDEPENDENT_EVALUATION':
                text=b.decode('utf-8');require(not any(ord(c)<32 and c not in '\r\n\t' for c in text),'non-text payload in evaluation input')
            data[i['path']]=b
    report={'schema':SCHEMA,'status':'PACKET_BYTES_CHECKED','archive_sha256':digest,'manifest_sha256':sha(mraw),'external_pin_matched':expected is not None,'scope':s,'members':len(items)+1,'payload_bytes':sum(i['size'] for i in items),'closure':closure(s,items),'semantic_review_established':False,'native_authority_granted':False,'destination_access_established':False,'independence_established':False}
    return m,data,report


def verify(path,expected=None):
    return checked_archive(path,expected)[2]


def validate_state(state):
    fields(state,{'schema','scope','records'},'invalid state fields')
    require(state['schema']=='PKH-state/1','state schema mismatch')
    fields(state['scope'],{'project','branch'},'invalid state scope')
    require(all(opaque(x) for x in state['scope'].values()) and isinstance(state['records'],dict),'invalid state scope/records')
    for k,r in state['records'].items():
        require(opaque(k),'invalid state record id');validate_record(r)


def validate_record(r):
    fields(r,{'kind','evidence_class','value'},'invalid state record')
    require(r['kind'] in {'FACT','CLAIM','DECISION','TASK','NOTE','AUTHORITY'} and opaque(r['evidence_class']),'invalid state record kind/evidence')
    canonical(r['value'])


def same(a,b):
    return canonical(a)==canonical(b)


def reconcile(base_packet, return_packet, current_path, base_pin, return_pin=None):
    require(is_sha(base_pin),'independently supplied base pin required')
    bm,bd,br=checked_archive(base_packet,base_pin);rm,rd,rr=checked_archive(return_packet,return_pin)
    b= bm['scope'];r=rm['scope']
    require(b['kind']=='HANDOFF' and r['kind']=='RETURN','expected handoff and return')
    require(r['parent']=={'packet_id':b['packet_id'],'archive_sha256':br['archive_sha256']},'wrong return parent')
    require(r['origin']==b['destination'] and r['destination']==b['origin'] and r['purpose']==b['purpose'] and r['evaluation_mode']==b['evaluation_mode'],'return scope mismatch')
    states=[i for i in bm['items'] if i['role']=='STATE' and i['path']=='CURRENT_STATE.json']
    require(len(states)==1,'structured base state missing; use manual return review')
    si=states[0];di=next(i for i in rm['items'] if i['role']=='RETURN_DELTA')
    require(br['closure'][si['id']]['status']=='PAYLOAD_PRESENT' and rr['closure'][di['id']]['status']=='PAYLOAD_PRESENT','state or delta dependencies not present')
    base_raw=bd[si['path']];base=parse(base_raw);current=read_json(current_path);delta=parse(rd[di['path']])
    validate_state(base);validate_state(current)
    require(base['scope']==current['scope'] and base['scope']['branch']==b['branch'],'current state belongs to another branch/project')
    fields(delta,{'base_state_sha256','changes'},'invalid return delta')
    require(delta['base_state_sha256']==sha(base_raw) and isinstance(delta['changes'],list),'base state mismatch')
    seen=set();results=[]
    for c in delta['changes']:
        fields(c,{'id','before_sha256','op','after'},'invalid change fields');k=c['id']
        require(opaque(k) and k not in seen and c['op'] in {'UPSERT','DELETE'},'duplicate/invalid change');seen.add(k)
        before=base['records'].get(k);now=current['records'].get(k);after=c['after']
        require(c['before_sha256']==(fingerprint(before) if before is not None else None),'incorrect before pin: '+k)
        if c['op']=='DELETE':require(after is None and before is not None,'invalid tombstone')
        else:validate_record(after)
        if any(x is not None and x['kind']=='AUTHORITY' for x in (before,now,after)):status='HOLD_AUTHORITY'
        elif same(after,before):status='NO_CHANGE'
        elif same(now,after):status='ALREADY_REFLECTED'
        elif not same(now,before):status='HOLD_CONFLICT'
        elif c['op']=='DELETE':status='PROPOSE_TOMBSTONE_REVIEW'
        elif before is not None and before['kind']!=after['kind']:status='HOLD_KIND_CHANGE'
        else:status='PROPOSE_CHANGE_REVIEW'
        results.append({'id':k,'status':status,'base':before,'current':now,'proposed':after})
    return {'status':'ADVISORY_RETURN_PROJECTION','base_archive_sha256':br['archive_sha256'],'return_archive_sha256':rr['archive_sha256'],'current_state_sha256':fingerprint(current),'branch':r['branch'],'changes':results,'state_mutated':False,'authority_granted':False,'claim_validity_established':False}


def main():
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest='cmd',required=True)
    a=sub.add_parser('pack');a.add_argument('staging');a.add_argument('private_plan');a.add_argument('output')
    a=sub.add_parser('verify');a.add_argument('packet');a.add_argument('--sha256')
    a=sub.add_parser('review-keys');a.add_argument('private_plan')
    a=sub.add_parser('reconcile');a.add_argument('base');a.add_argument('returned');a.add_argument('current_state');a.add_argument('--base-sha256',required=True);a.add_argument('--return-sha256')
    args=p.parse_args()
    try:
        if args.cmd=='pack':out=pack(args.staging,read_json(args.private_plan),args.output)
        elif args.cmd=='verify':out=verify(args.packet,args.sha256)
        elif args.cmd=='review-keys':
            q=read_json(args.private_plan);check_layout(q['scope'],q['items']);out={'keys':{i['id']:review_key(q['scope'],i) for i in q['items']},'whole_packet_key':packet_review_key(q['scope'],q['items']),'reviews_created':False}
        else:out=reconcile(args.base,args.returned,args.current_state,args.base_sha256,args.return_sha256)
        print(json.dumps(out,indent=2,ensure_ascii=False,sort_keys=True));return 0
    except (ValueError,TypeError,KeyError,AttributeError,OSError,RuntimeError,zipfile.BadZipFile,NotImplementedError,RecursionError) as exc:
        print(json.dumps({'status':'INVALID_OR_UNSUPPORTED','reason':str(exc)}),file=sys.stderr);return 2

if __name__=='__main__':raise SystemExit(main())
