#!/usr/bin/env python3
"""Evaluate explicit, finite adapter cases for a deliberately limited schema subset.
Not a schema-inclusion proof, connector invocation, or permission check.
"""
import json,math,sys
from pathlib import Path
class InputError(ValueError):pass
def require(ok,msg):
 if not ok:raise InputError(msg)
def nonempty(x):return isinstance(x,str) and bool(x.strip())
def scalar(x):return x is None or type(x) in (str,bool,int) or type(x) is float and math.isfinite(x)
def same(a,b):
 # JSON boolean is not an integer. Numeric equality allows exact int/float equivalents.
 if type(a) is bool or type(b) is bool:return type(a) is type(b) and a==b
 if type(a) in (int,float) and type(b) in (int,float):return a==b
 if type(a) is not type(b):return False
 if isinstance(a,dict):return a.keys()==b.keys() and all(same(a[k],b[k]) for k in a)
 if isinstance(a,list):return len(a)==len(b) and all(same(x,y) for x,y in zip(a,b))
 return a==b
TYPES={'string','integer','number','boolean','null'}
def types(s):
 require(isinstance(s,dict) and 'type' in s and set(s)<={'type','enum'},'unsupported field schema')
 t=s['type'];t=[t] if isinstance(t,str) else t
 require(isinstance(t,list) and bool(t) and all(isinstance(x,str) and x in TYPES for x in t) and len(set(t))==len(t),'unsupported or duplicate scalar types')
 if 'enum' in s:
  e=s['enum']; require(isinstance(e,list) and bool(e) and all(scalar(x) for x in e),'invalid scalar enum')
  require(all(any(is_type(x,q) for q in t) for x in e),'enum outside declared types')
 return t
def is_type(v,t):
 return {'string':lambda:type(v) is str,'integer':lambda:type(v) is int,'number':lambda:type(v) in (int,float) and (type(v) is int or math.isfinite(v)), 'boolean':lambda:type(v) is bool,'null':lambda:v is None}[t]()
def inspect_schema(s):
 require(isinstance(s,dict) and set(s)=={'type','properties','required','additionalProperties'},'only closed flat object schema supported')
 require(s['type']=='object' and s['additionalProperties'] is False,'only closed objects supported')
 p=s['properties']; r=s['required']
 require(isinstance(p,dict) and all(nonempty(k) for k in p),'invalid properties')
 require(isinstance(r,list) and all(isinstance(x,str) and x in p for x in r) and len(r)==len(set(r)),'invalid required fields')
 for f in p.values():types(f)
 return p,set(r)
def validate(schema,obj):
 p,r=inspect_schema(schema)
 if not isinstance(obj,dict) or not r<=obj.keys() or not obj.keys()<=p.keys():return False
 for k,v in obj.items():
  f=p[k];ts=types(f)
  if not any(is_type(v,t) for t in ts):return False
  if 'enum' in f and not any(same(v,x) for x in f['enum']):return False
 return True

def check_mapping(mapping,source,target):
 sp,_=inspect_schema(source);tp,_=inspect_schema(target)
 require(isinstance(mapping,dict) and mapping.keys()<=tp.keys(),'unknown mapping destination')
 for dest,rule in mapping.items():
  require(isinstance(rule,dict),'mapping rule must be object')
  if set(rule) in ({'from'},{'from','if_missing'}):
   require(isinstance(rule['from'],str) and rule['from'] in sp,'undeclared source field')
   if 'if_missing' in rule:require(scalar(rule['if_missing']),'invalid missing replacement')
  elif set(rule)=={'binding'}:require(nonempty(rule['binding']),'invalid binding name')
  elif set(rule)=={'literal'}:require(scalar(rule['literal']),'non-scalar literal')
  else:raise InputError('unsupported mapping rule')

def adapt(source,target,mapping,obj,bindings):
 check_mapping(mapping,source,target)
 require(isinstance(bindings,dict) and all(nonempty(k) and scalar(v) for k,v in bindings.items()),'invalid explicit bindings')
 if not validate(source,obj):return {'status':'SOURCE_REJECTS'}
 out={};missing=[];_,required=inspect_schema(target)
 for k,rule in mapping.items():
  if 'from' in rule:
   s=rule['from']
   if s in obj:out[k]=obj[s]
   elif 'if_missing' in rule:out[k]=rule['if_missing']
   elif k in required:missing.append(k)
  elif 'binding' in rule:
   b=rule['binding']
   if b in bindings:out[k]=bindings[b]
   else:missing.append(k)
  else:out[k]=rule['literal']
 if missing:return {'status':'NEEDS_BINDING','missing':sorted(missing),'partial':out}
 if not validate(target,out):return {'status':'TARGET_REJECTS','output':out}
 return {'status':'MAPPED','output':out}

def evaluate(d):
 require(isinstance(d,dict) and set(d) in ({'source','target','mapping','cases'},{'source','target','mapping','cases','preserve_source_fields'}),'invalid case bundle')
 for side in ['source','target']:
  c=d[side];require(isinstance(c,dict) and set(c)=={'version','meaning','effect','scope','schema'},'invalid contract')
  require(nonempty(c['version']),'version required')
  require(all(c[x] is None or nonempty(c[x]) for x in ['meaning','effect','scope']),'invalid semantic declaration')
  inspect_schema(c['schema'])
 s,t=d['source'],d['target'];check_mapping(d['mapping'],s['schema'],t['schema'])
 require(isinstance(d['cases'],list) and 0<len(d['cases'])<=10000,'nonempty bounded case list required')
 protected=d.get('preserve_source_fields',[])
 require(isinstance(protected,list) and all(isinstance(k,str) and k in s['schema']['properties'] for k in protected) and len(set(protected))==len(protected),'invalid protected fields')
 ids=set();rows=[];seen={};collision=None
 def scalar_key(v):
  # Python numeric equality matches same(); type tag prevents boolean aliasing.
  return ('number',v) if type(v) in (int,float) else (type(v).__name__,v)
 def object_key(o):return tuple(sorted((k,scalar_key(v)) for k,v in o.items()))
 for c in d['cases']:
  require(isinstance(c,dict) and set(c)=={'id','input','bindings','expect'},'invalid case')
  require(nonempty(c['id']) and c['id'] not in ids,'duplicate or invalid case ID');ids.add(c['id'])
  require(validate(t['schema'],c['expect']),'expected mapping not admitted by target')
  r=adapt(s['schema'],t['schema'],d['mapping'],c['input'],c['bindings'])
  if r['status']=='MAPPED':r['status']='MATCH' if same(r['output'],c['expect']) else 'VALUE_MISMATCH'
  if protected and r['status']=='MATCH':
   key=(object_key(c['bindings']),object_key(r['output']))
   projection=object_key({k:c['input'][k] for k in protected if k in c['input']})
   if key in seen and seen[key][0]!=projection and collision is None:
    collision={'case_ids':[seen[key][1],c['id']], 'protected_fields':protected}
   else:seen.setdefault(key,(projection,c['id']))
  rows.append({'id':c['id'],**r})
 changed=[k for k in ('meaning','effect','scope') if s[k] is not None and t[k] is not None and s[k]!=t[k]]
 unknown=[k for k in ('meaning','effect','scope') if s[k] is None or t[k] is None]
 status='CONTRACT_CHANGE' if changed else 'CASES_FAIL' if any(r['status']!='MATCH' for r in rows) else 'DISTINCTION_LOST' if collision else 'UNRESOLVED_CONTRACT' if unknown else 'CASES_MATCH'
 return {'status':status,'source_version':s['version'],'target_version':t['version'],'changed_declarations':changed,'unknown_declarations':unknown,'cases':rows,**({'collision':collision} if collision else {}),'limits':'Explicit finite cases and supplied semantic declarations only; no schema inclusion, semantic equivalence, actual connector execution, or authority claim.'}
def pairs(xs):
 d={}
 for k,v in xs:require(k not in d,'duplicate JSON key');d[k]=v
 return d
def bad_constant(x):raise InputError('nonfinite JSON constant')
def main():
 try:
  require(len(sys.argv)==2,'usage: adapter_cases.py INPUT.json');p=Path(sys.argv[1]);require(p.stat().st_size<=4_000_000,'input too large')
  d=json.loads(p.read_text(),object_pairs_hook=pairs,parse_constant=bad_constant);print(json.dumps(evaluate(d),indent=2,allow_nan=False));return 0
 except (ValueError,OSError,RecursionError) as e:print(json.dumps({'status':'INVALID_INPUT','reason':str(e)}));return 2
if __name__=='__main__':sys.exit(main())
