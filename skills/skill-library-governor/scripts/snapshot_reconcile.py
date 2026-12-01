#!/usr/bin/env python3
"""Read-only comparison of supplied record snapshots, not a live catalog."""
import json,re,sys
from pathlib import Path
MAX_INPUT=4_000_000; MAX_RECORDS=2000; MAX_FILES=2000

def require(ok,message):
    if not ok: raise ValueError(message)
def text(v): return isinstance(v,str) and bool(v.strip()) and len(v)<=1024

def manifest(rows,complete):
    if rows is None:
        require(not complete,'complete manifest cannot be null'); return None
    require(isinstance(rows,list) and len(rows)<=MAX_FILES,'invalid manifest')
    out={}
    for row in rows:
        require(isinstance(row,dict) and set(row)=={'path','sha256','size'},'invalid manifest row')
        p,h,size=row['path'],row['sha256'],row['size']
        require(text(p) and not any(x in p for x in ('\\','\x00',':')) and all(x not in ('','.','..') for x in p.split('/')),'noncanonical relative path')
        require(p not in out,'duplicate manifest path')
        require(isinstance(h,str) and re.fullmatch(r'[0-9a-f]{64}',h) is not None,'invalid sha256')
        require(type(size) is int and size>=0,'invalid size'); out[p]=(h,size)
    require(not complete or 'SKILL.md' in out,'complete manifest must contain SKILL.md')
    return out

def records(rows,expected):
    require(isinstance(rows,list) and len(rows)<=MAX_RECORDS,'invalid record list');out={}
    fields={'origin','record_id','name','manifest'}|({'require_unique_name'} if expected else {'state','manifest_complete'})
    for r in rows:
        require(isinstance(r,dict) and set(r)==fields,'invalid record fields')
        require(all(text(r[k]) for k in ('origin','record_id','name')),'invalid record identity')
        key=(r['origin'],r['record_id']); require(key not in out,'duplicate qualified record identity')
        if expected: require(type(r['require_unique_name']) is bool,'require_unique_name must be boolean')
        else:
            require(r['state'] in ('active','inactive','unknown'),'invalid activity state')
            require(type(r['manifest_complete']) is bool,'manifest_complete must be boolean')
        out[key]=dict(r,manifest=manifest(r['manifest'],True if expected else r['manifest_complete']))
    return out

def evaluate(data):
    require(isinstance(data,dict) and set(data)=={'scope','coverage','expected','observed'},'invalid top-level fields')
    require(text(data['scope']),'scope required'); coverage=data['coverage']; require(coverage in ('complete','partial','unknown'),'invalid coverage')
    exp,obs=records(data['expected'],True),records(data['observed'],False);require(bool(exp),'at least one expected record required');results=[]
    for key,e in exp.items():
        o=obs.get(key);row={'origin':key[0],'record_id':key[1],'name':e['name'],'differences':[]}
        if o is None:
            row.update(identity='NOT_LISTED_IN_SCOPE' if coverage=='complete' else 'UNKNOWN',activity='UNKNOWN',content='UNKNOWN',name_status='UNKNOWN')
        else:
            row['identity']='MATCH';row['activity']={'active':'MATCH','inactive':'MISMATCH','unknown':'UNKNOWN'}[o['state']];row['name_status']='MATCH' if o['name']==e['name'] else 'MISMATCH'
            actual=o['manifest']
            if actual is None:row['content']='UNKNOWN'
            else:
                pinned=e['manifest']
                for p in sorted(actual):
                    if p not in pinned:row['differences'].append({'path':p,'kind':'EXTRA'})
                    elif pinned[p]!=actual[p]:row['differences'].append({'path':p,'kind':'DIGEST_OR_SIZE_MISMATCH'})
                if o['manifest_complete']:row['differences'].extend({'path':p,'kind':'MISSING'} for p in sorted(pinned.keys()-actual.keys()))
                row['content']='MISMATCH' if row['differences'] else 'MATCH' if o['manifest_complete'] else 'UNKNOWN'
        same=[(k,r) for k,r in obs.items() if k!=key and r['name']==e['name'] and r['state']!='inactive']
        row['other_visible_name_matches']=[{'origin':k[0],'record_id':k[1],'state':r['state']} for k,r in same]
        if not e['require_unique_name']:row['uniqueness']='NOT_REQUIRED'
        elif any(r['state']=='active' for k,r in same):row['uniqueness']='CONFLICT'
        elif same or coverage!='complete' or row['activity']!='MATCH' or row['name_status']!='MATCH':row['uniqueness']='UNKNOWN'
        else:row['uniqueness']='MATCH'
        states=[row[k] for k in ('identity','activity','content','name_status','uniqueness')]
        row['status']='MISMATCH' if any(x in ('MISMATCH','CONFLICT','NOT_LISTED_IN_SCOPE') for x in states) else 'UNKNOWN' if 'UNKNOWN' in states else 'MATCH';results.append(row)
    return {'scope':data['scope'],'coverage':coverage,'records':results,'status':'MISMATCH' if any(r['status']=='MISMATCH' for r in results) else 'UNKNOWN' if any(r['status']=='UNKNOWN' for r in results) else 'MATCH','limits':'Supplied observations only; no live catalog, installation, routing, permission or behavior verification.'}

def reject_duplicate(pairs):
    out={}
    for k,v in pairs:require(k not in out,'duplicate JSON key');out[k]=v
    return out

def reject_constant(_):raise ValueError('nonfinite JSON constant')
def main():
    try:
        require(len(sys.argv)==2,'usage: snapshot_reconcile.py INPUT.json (or -)')
        if sys.argv[1]=='-':raw=sys.stdin.buffer.read(MAX_INPUT+1)
        else:
            with Path(sys.argv[1]).open('rb') as f:raw=f.read(MAX_INPUT+1)
        require(len(raw)<=MAX_INPUT,'input exceeds 4 MB');data=json.loads(raw,object_pairs_hook=reject_duplicate,parse_constant=reject_constant)
        print(json.dumps(evaluate(data),indent=2));return 0
    except (ValueError,OSError,RecursionError) as exc:print(json.dumps({'status':'INVALID_INPUT','reason':str(exc)}));return 2
if __name__=='__main__':sys.exit(main())
