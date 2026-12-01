#!/usr/bin/env python3
"""Compare independently admitted current local sources with pinned alternative supports.

This evaluates a declared finite, acyclic support graph, not semantic proof validity,
source authority, native memory, actual branch ancestry, or permission to act.
"""
import argparse, hashlib, json, re, stat, sys
from pathlib import Path

MAX_ROWS=256
MAX_BYTES=2_000_000
MAX_TOTAL=32_000_000
class Invalid(ValueError):pass

def need(ok,msg):
    if not ok:raise Invalid(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def digest(x):return sha(json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode('utf-8'))
def validhash(x):return isinstance(x,str) and re.fullmatch('[0-9a-f]{64}',x) is not None
def text(x):need(isinstance(x,str) and 0<len(x)<=4096 and bool(x.strip()),'expected nonblank bounded string');return x
def keys(x,expected,label):need(isinstance(x,dict) and set(x)==set(expected.split()),label+': unexpected or missing fields')
def mapping(x):
    need(isinstance(x,dict) and len(x)<=MAX_ROWS,'bounded object required')
    for k in x:text(k)
    return x
def names(x):
    need(isinstance(x,list) and len(x)<=MAX_ROWS,'bounded string list required')
    for k in x:text(k)
    need(len(set(x))==len(x),'duplicate list entry');return set(x)
def hashes(x):
    for v in mapping(x).values():need(validhash(v),'expected digest')
    return x
def decode(b):
    def pairs(rows):
        d={}
        for k,v in rows:need(k not in d,'duplicate JSON key');d[k]=v
        return d
    def bad(x):raise Invalid('nonfinite JSON')
    return json.loads(b.decode('utf-8'),object_pairs_hook=pairs,parse_constant=bad)
def load(p):
    need(p.stat().st_size<=MAX_BYTES,'input too large');return decode(p.read_bytes())

def validate(c,s,cp,sp):
    need(validhash(cp) and digest(c)==cp,'independent contract digest mismatch')
    need(validhash(sp) and digest(s)==sp,'independent snapshot digest mismatch')
    keys(c,'schema_version scope facts claims','contract');keys(s,'schema_version scope sources','snapshot')
    for x in (c,s):
        need(type(x['schema_version']) is int and x['schema_version']==1,'schema version')
        keys(x['scope'],'project branch goal','scope')
        for v in x['scope'].values():text(v)
    need(digest(c['scope'])==digest(s['scope']),'scope mismatch')
    facts=mapping(c['facts']);claims=mapping(c['claims']);sources=mapping(s['sources']);need(bool(claims),'no claims')
    for sid,src in sources.items():
        keys(src,'state path sha256 ref',sid);text(src['ref']);need(src['state'] in ('ADMITTED','HELD','WITHDRAWN','UNAVAILABLE'),'unknown source state')
        if src['state']=='ADMITTED':text(src['path']);need(validhash(src['sha256']),'admitted source digest required')
        else:need(src['path'] is None and src['sha256'] is None,'unadmitted source must not supply read path')
    for fid,f in facts.items():
        keys(f,'source mode keys fields',fid);text(f['source']);k=names(f['keys']);v=names(f['fields'])
        need(f['mode'] in ('BYTES','IDENTITY_BYTES','JSON_FIELDS'),'unknown fact mode')
        need((not k and not v) if f['mode'] in ('BYTES','IDENTITY_BYTES') else bool(v) and v<=k,'invalid projection fields')
    graph={}
    for cid,row in claims.items():
        keys(row,'claim routes',cid);need(isinstance(row['claim'],dict) and bool(row['claim']),'explicit claim object required');digest(row['claim'])
        routes=row['routes'];need(isinstance(routes,list) and 0<len(routes)<=MAX_ROWS,'bounded nonempty routes');seen=set();deps=set()
        for r in routes:
            keys(r,'id facts depends witness','route');rid=text(r['id']);need(rid not in seen,'duplicate route ID');seen.add(rid)
            fs=hashes(r['facts']);ds=hashes(r['depends']);need(set(fs)<=set(facts) and set(ds)<=set(claims),'unknown dependency')
            w=text(r['witness']);need(w in fs and facts[w]['mode']=='BYTES','route needs an exact witness byte anchor');deps.update(ds)
        graph[cid]=deps
    order=[];pending=set(graph)
    while pending:
        ready=sorted(k for k in pending if graph[k]<=set(order));need(bool(ready),'cyclic declared claim dependencies')
        order.extend(ready);pending.difference_update(ready)
    return order

def read_source(root,src,budget):
    if src is None:return {'status':'NOT_OBSERVED'},None
    if src['state']!='ADMITTED':return {'status':src['state'],'ref':src['ref']},None
    info={'ref':src['ref'],'expected_sha256':src['sha256']};rel=src['path']
    if rel.startswith('/') or '\\' in rel or ':' in rel or any(x in ('','.','..') for x in rel.split('/')):
        return dict(info,status='REJECTED_PATH'),None
    try:
        p=root
        for part in rel.split('/'):
            p=p/part
            if p.is_symlink():return dict(info,status='REJECTED_PATH'),None
        p=p.resolve(strict=True)
        if not p.is_relative_to(root) or not stat.S_ISREG(p.stat().st_mode):return dict(info,status='REJECTED_PATH'),None
        size=p.stat().st_size
        if size>MAX_BYTES or size+1>budget[0]:return dict(info,status='READ_LIMIT'),None
        budget[0]-=size+1
        with p.open('rb') as stream:b=stream.read(size+1)
        actual=sha(b);info['observed_sha256']=actual
        if len(b)!=size or actual!=src['sha256']:return dict(info,status='SOURCE_HASH_MISMATCH'),None
        return dict(info,status='OBSERVED'),b
    except FileNotFoundError:return dict(info,status='MISSING_FILE'),None
    except (OSError,RuntimeError,ValueError):return dict(info,status='READ_ERROR'),None

def evaluate(contract,snapshot,root,contract_pin,snapshot_pin):
    order=validate(contract,snapshot,contract_pin,snapshot_pin);root=Path(root).resolve(strict=True);need(root.is_dir(),'root must be directory')
    facts=contract['facts'];claims=contract['claims'];needed={f for q in claims.values() for r in q['routes'] for f in r['facts']};source_ids={facts[f]['source'] for f in needed};budget=[MAX_TOTAL];cache={k:read_source(root,snapshot['sources'].get(k),budget) for k in sorted(source_ids)}
    obs={}
    for fid in sorted(needed):
        f=facts[fid];info,b=cache[f['source']];row=dict(info,source=f['source'],mode=f['mode'])
        if b is not None:
            if f['mode']=='BYTES':row['value_sha256']=sha(b)
            elif f['mode']=='IDENTITY_BYTES':row['value_sha256']=digest({'ref':info['ref'],'sha256':sha(b)})
            else:
                try:
                    v=decode(b)
                    if not isinstance(v,dict) or set(v)!=set(f['keys']):row['status']='PROJECTION_SCHEMA_MISMATCH'
                    else:row['value_sha256']=digest({k:v[k] for k in f['fields']})
                except (UnicodeError,ValueError,TypeError,RecursionError,OverflowError):row['status']='INVALID_JSON'
        obs[fid]=row
    result={}
    for cid in order:
        q=claims[cid];matched=[];routes=[]
        for r in q['routes']:
            reasons=[]
            for k,v in sorted(r['facts'].items()):
                row=obs[k]
                if row['status']!='OBSERVED':reasons.append({'fact':k,'reason':row['status']})
                elif row.get('value_sha256')!=v:reasons.append({'fact':k,'reason':'FACT_CHANGED'})
            for k,v in sorted(r['depends'].items()):
                if result[k]['claim_sha256']!=v:reasons.append({'claim':k,'reason':'DEPENDENCY_CLAIM_MISMATCH'})
                elif result[k]['status']!='RETAINED_DECLARED_SUPPORT':reasons.append({'claim':k,'reason':'DEPENDENCY_REVIEW_REQUIRED'})
            if not reasons:matched.append(r['id'])
            routes.append({'id':r['id'],'status':'MATCH' if not reasons else 'REVIEW','reasons':reasons,'witness':r['witness']})
        result[cid]={'status':'RETAINED_DECLARED_SUPPORT' if matched else 'REVIEW_REQUIRED','claim':q['claim'],'claim_sha256':digest(q['claim']),'matched_routes':matched,'routes':routes}
    return {'schema_version':1,'scope':contract['scope'],'contract_sha256':contract_pin,'snapshot_sha256':snapshot_pin,'facts':obs,'claims':result,'semantic_validity_certified':False,'native_memory_changed':False,'limitations':'Only pinned, reviewed, sufficient support declarations and independently selected current local bytes. An unmatched route is not a false claim. Exact byte or projected-value equality is not proof of semantic adequacy, source authenticity, authority or independent evidence. No execution or re-admission of changed claims.'}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('root',type=Path);p.add_argument('contract',type=Path);p.add_argument('snapshot',type=Path);p.add_argument('--contract-sha256',required=True);p.add_argument('--snapshot-sha256',required=True);a=p.parse_args()
    try:r=evaluate(load(a.contract),load(a.snapshot),a.root,a.contract_sha256,a.snapshot_sha256);print(json.dumps(r,sort_keys=True,indent=2,ensure_ascii=False));return 0
    except (ValueError,TypeError,KeyError,OSError,AttributeError,RecursionError,OverflowError) as e:print(json.dumps({'status':'INVALID_INPUT','reason':str(e)}));return 2
if __name__=='__main__':raise SystemExit(main())
