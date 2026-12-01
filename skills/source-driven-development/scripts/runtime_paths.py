#!/usr/bin/env python3
"""Verify declared scenario paths on an explicitly ordered observation stream.
This checks records, not the authenticity, completeness or physical execution of observations.
"""
import json,math,sys
from pathlib import Path
class InputError(ValueError):pass
def require(ok,msg):
 if not ok:raise InputError(msg)
def text(x):return isinstance(x,str) and bool(x.strip())
def eq(a,b):
 if type(a) is bool or type(b) is bool:return type(a) is type(b) and a==b
 if type(a) in (int,float) and type(b) in (int,float):return a==b
 if type(a) is not type(b):return False
 if isinstance(a,dict):return a.keys()==b.keys() and all(eq(a[k],b[k]) for k in a)
 if isinstance(a,list):return len(a)==len(b) and all(eq(x,y) for x,y in zip(a,b))
 return a==b
def json_value(x):
 if x is None or type(x) in (bool,str,int):return True
 if type(x) is float:return math.isfinite(x)
 if type(x) is list:return all(json_value(v) for v in x)
 if type(x) is dict:return all(isinstance(k,str) and json_value(v) for k,v in x.items())
 return False

def evaluate(contract,events):
 require(isinstance(contract,dict) and set(contract)=={'run','build','environment','cases'},'invalid contract')
 meta=('run','build','environment');require(all(text(contract[k]) for k in meta),'missing run/build/environment')
 cases=contract['cases'];require(isinstance(cases,list) and 0<len(cases)<=1000,'nonempty bounded cases required')
 specs={}
 for c in cases:
  require(isinstance(c,dict) and set(c)=={'id','same','stages'},'invalid case specification')
  require(text(c['id']) and c['id'] not in specs,'duplicate or invalid case')
  same=c['same']; stages=c['stages'];require(isinstance(same,list) and all(text(x) for x in same) and len(set(same))==len(same),'invalid correlation fields')
  require(isinstance(stages,list) and bool(stages),'stages required')
  roles=[]
  for s in stages:
   require(isinstance(s,dict) and set(s)=={'role','match'} and text(s['role']) and isinstance(s['match'],dict) and json_value(s['match']),'invalid stage')
   roles.append(s['role'])
  require(len(roles)==len(set(roles)),'stage roles must be unique within case');specs[c['id']]=c
 require(isinstance(events,list) and len(events)<=50000,'bounded observation list required')
 groups={};seen=set();extra=set()
 for e in events:
  require(isinstance(e,dict) and set(e)=={'run','build','environment','case','attempt','seq','role','data'},'invalid event fields')
  require(all(text(e[k]) for k in (*meta,'case','attempt','role')),'invalid event identity')
  require(type(e['seq']) is int and e['seq']>=0 and isinstance(e['data'],dict) and json_value(e['data']),'invalid sequence or data')
  k=(e['run'],e['seq']);require(k not in seen,'duplicate sequence within run');seen.add(k)
  if e['case'] not in specs:extra.add(e['case']);continue
  groups.setdefault((e['case'],e['attempt']),[]).append(e)
 results=[]
 for case,spec in specs.items():
  attempts=[];stages=spec['stages'];roles=[s['role'] for s in stages];smap={s['role']:s['match'] for s in stages}
  for (cid,aid),rows in sorted(groups.items()):
   if cid!=case:continue
   rows=sorted(rows,key=lambda e:e['seq']); conflict=[];missing=[];correlations={};seen_roles=set();last=-1
   for e in rows:
    role=e['role']; data=e['data'];seq=e['seq']
    for field in meta:
     if e[field]!=contract[field]:conflict.append(f'{seq}: {field} mismatch')
    if role not in smap:conflict.append(f'{seq}: unexpected role {role}');continue
    if role in seen_roles:conflict.append(f'{seq}: duplicate role {role}')
    seen_roles.add(role);idx=roles.index(role)
    if idx<=last:conflict.append(f'{seq}: stage order mismatch')
    last=max(last,idx)
    for field,v in smap[role].items():
     if field not in data:missing.append(f'{seq}: missing expected field {field}')
     elif not eq(data[field],v):conflict.append(f'{seq}: expected field {field} differs')
    for field in spec['same']:
     if field not in data:missing.append(f'{seq}: missing correlation {field}')
     elif field not in correlations:correlations[field]=data[field]
     elif not eq(correlations[field],data[field]):conflict.append(f'{seq}: correlation {field} differs')
   missing.extend('missing role '+r for r in roles if r not in seen_roles)
   attempts.append({'attempt':aid,'status':'CONFLICT' if conflict else 'UNRESOLVED' if missing else 'MATCH','conflicts':conflict,'missing':missing,'seqs':[e['seq'] for e in rows]})
  status='CONFLICT' if any(a['status']=='CONFLICT' for a in attempts) else 'UNRESOLVED' if not attempts or any(a['status']=='UNRESOLVED' for a in attempts) else 'MATCH'
  results.append({'case':case,'status':status,'attempts':attempts})
 overall='CONFLICT' if any(x['status']=='CONFLICT' for x in results) else 'UNRESOLVED' if any(x['status']=='UNRESOLVED' for x in results) else 'PATHS_MATCH'
 return {'status':overall,'run':contract['run'],'build':contract['build'],'environment':contract['environment'],'cases':results,'extra_case_ids':sorted(extra),'limits':'Supplied finite ordered observations only; no proof of collection completeness, authenticity, live conformance, distributed clock order, permission, accessibility, or deployment readiness.'}
def pairs(xs):
 d={}
 for k,v in xs:require(k not in d,'duplicate JSON key');d[k]=v
 return d
def bad_constant(x):raise InputError('nonfinite JSON constant')
def read(path):
 p=Path(path);require(p.stat().st_size<=8_000_000,'input too large');return json.loads(p.read_text(),object_pairs_hook=pairs,parse_constant=bad_constant)
def main():
 try:
  require(len(sys.argv)==3,'usage: runtime_paths.py CONTRACT.json OBSERVATIONS.json');print(json.dumps(evaluate(read(sys.argv[1]),read(sys.argv[2])),indent=2,allow_nan=False));return 0
 except (ValueError,OSError,RecursionError) as e:print(json.dumps({'status':'INVALID_INPUT','reason':str(e)}));return 2
if __name__=='__main__':sys.exit(main())
