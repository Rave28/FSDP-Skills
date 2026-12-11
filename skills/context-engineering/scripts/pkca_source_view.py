"""PKCA-004: compile a receiving view from separately pinned, reviewed JSON sources.
Read-only local operation. Does not discover sources, authenticate identity, infer authority,
select semantic requirements, execute historical commands, or claim source reports true.
"""
from __future__ import annotations
import argparse,copy,hashlib,json,sys
from pathlib import Path,PurePosixPath
import pkca
VERSION='1.0-candidate'
SCOPE='Selected reviewed JSON fields; source reports remain reports. No native identity, current permission, semantic sufficiency or model-run guarantee.'
MAX_FILE=16*1024*1024
MAX_TOTAL=128*1024*1024

def need(b,m):
    if not b:raise ValueError(m)
def path_ok(p):
    return isinstance(p,list) and len(p)<=48 and all((isinstance(x,str) and bool(x)) or (type(x) is int and x>=0) for x in p)
def get(x,parts):
    need(path_ok(parts),'invalid selector')
    for p in parts:
        if isinstance(p,str) and isinstance(x,dict) and p in x:x=x[p]
        elif type(p) is int and isinstance(x,list) and p<len(x):x=x[p]
        else:raise ValueError('selected field absent or wrong type')
    return x

def parse_bytes(raw):
    def pairs(xs):
        d={}
        for k,v in xs:need(k not in d,'duplicate JSON key');d[k]=v
        return d
    def invalid(_):raise ValueError('nonfinite JSON')
    y=json.loads(raw.decode('utf-8'),object_pairs_hook=pairs,parse_constant=invalid)
    pkca.canonical(y);return y

def file_path(root,name):
    need(pkca.text(name) and '\\' not in name and '\x00' not in name and ':' not in name,'unsafe source path')
    p=PurePosixPath(name);need(not p.is_absolute() and p.parts and '..' not in p.parts and str(p)==name,'unsafe source path')
    q=root
    for part in p.parts:
        q=q/part;need(not q.is_symlink(),'symlink refused')
    need(q.is_relative_to(root),'source escapes root');return q

def contract_check(c,expected_pin):
    need(pkca.pin(expected_pin) and pkca.digest(c)==expected_pin,'independent selector-contract pin mismatch')
    need(isinstance(c,dict) and set(c)=={'schema','binding','sources','slots','records','required_nonnull'} and c['schema']=='PKCA-source-view/1','invalid contract')
    b=c['binding'];need(isinstance(b,dict) and set(b)==set(pkca.BINDING) and all(pkca.text(v) for v in b.values()),'invalid binding')
    sources=c['sources'];need(isinstance(sources,dict) and 0<len(sources)<=128,'invalid sources')
    lane=[b[k] for k in ('scope','project','branch')]
    for sid,s in sources.items():
        need(pkca.text(sid) and isinstance(s,dict) and set(s)=={'path','sha256','size','locator','lane','checkpoint','role','identity'},'invalid source declaration')
        need(pkca.pin(s['sha256']) and type(s['size']) is int and 0<=s['size']<=MAX_FILE and pkca.text(s['locator']) and pkca.text(s['path']),'invalid source pin or locator')
        need(s['lane']==lane and pkca.text(s['checkpoint']) and s['role'] in ('CURRENT','HISTORICAL'),'source outside same reviewed lane')
        need((s['role']=='CURRENT')==(s['checkpoint']==b['checkpoint']),'current/historical checkpoint mismatch')
        ident=s['identity'];need(isinstance(ident,list) and 0<len(ident)<=12 and all(isinstance(v,dict) and set(v)=={'path','value'} and path_ok(v['path']) and len(v['path'])>0 and pkca.text(v['value']) for v in ident),'source identity assertions required')
    need(sum(s['size'] for s in sources.values())<=MAX_TOTAL,'aggregate source byte limit')
    slots=c['slots'];records=c['records'];need(isinstance(slots,dict) and slots and isinstance(records,dict) and len(slots)+len(records)<=4096,'invalid selections')
    for group,rows in [('slots',slots),('records',records)]:
        for k,x in rows.items():
            keys={'source','path'} if group=='slots' else {'source','path','kind'}
            need(pkca.text(k) and isinstance(x,dict) and set(x)==keys and x['source'] in sources and path_ok(x['path']) and x['path'],'invalid selection')
            if group=='slots':need(sources[x['source']]['role']=='CURRENT','historical record cannot supply live slot')
            else:need(pkca.text(x['kind']),'record class required')
    required=c['required_nonnull'];need(isinstance(required,list) and all(pkca.text(k) and k in slots for k in required) and len(set(required))==len(required),'invalid nonnull requirement')

def compile_view(root,c,expected_pin):
    contract_check(c,expected_pin);root=Path(root).resolve(strict=True);need(root.is_dir(),'source root must be directory')
    rows=c['sources'];needed={x['source'] for x in list(c['slots'].values())+list(c['records'].values())};source_status={};decoded={}
    for sid in sorted(needed):
        s=rows[sid]
        try:
            p=file_path(root,s['path'])
            if not p.is_file():raise ValueError('local source unavailable')
            need(p.stat().st_size==s['size'],'source size mismatch')
            with p.open('rb') as f:raw=f.read(MAX_FILE+1)
            need(len(raw)==s['size'] and hashlib.sha256(raw).hexdigest()==s['sha256'],'source digest mismatch')
            obj=parse_bytes(raw)
            for a in s['identity']:need(pkca.canonical(get(obj,a['path']))==pkca.canonical(a['value']),'source identity mismatch')
            decoded[sid]=obj;source_status[sid]={'status':'PINNED_JSON_OBSERVED','sha256':s['sha256'],'locator':s['locator']}
        except (OSError,ValueError,TypeError,RecursionError) as e:source_status[sid]={'status':'SOURCE_HOLD','reason':str(e),'locator':s['locator']}
    slot_values={};record_values={};unresolved={}
    for group,rows2,values in [('slots',c['slots'],slot_values),('records',c['records'],record_values)]:
        for k,x in rows2.items():
            sid=x['source'];label=group+':'+k
            if sid not in decoded:unresolved[label]='SOURCE_HOLD:'+sid;continue
            try:v=copy.deepcopy(get(decoded[sid],x['path']))
            except ValueError as e:unresolved[label]=str(e);continue
            if group=='slots':
                values[k]=v
                if k in c['required_nonnull'] and v is None:unresolved[label]='SOURCE_VALUE_NULL'
            else:
                s=c['sources'][sid]
                values[k]={'kind':x['kind'],'anchor':s['locator']+'@'+s['sha256']+'#'+json.dumps(x['path'],ensure_ascii=False,separators=(',',':')),'value':v,'evidence':'SOURCE_REPORTED'}
    view={'binding':copy.deepcopy(c['binding']),'slots':slot_values,'records':record_values}
    return {'status':'SOURCE_VIEW_PARTIAL' if unresolved else 'SOURCE_VIEW_COMPILED','view':view,'snapshot':None if unresolved else copy.deepcopy(view),'snapshot_sha256':None if unresolved else pkca.digest(view),'source_status':source_status,'unresolved':unresolved,'contract_sha256':expected_pin,'scope_note':SCOPE}

def review(root,c,expected_pin,received):
    r=compile_view(root,c,expected_pin);view=r['view'];diff=[]
    if not isinstance(received,dict) or set(received)!={'binding','slots','records'} or not isinstance(received.get('slots'),dict) or not isinstance(received.get('records'),dict):
        diff.append('INVALID_RECEIVED_VIEW')
    else:
        if pkca.canonical(received['binding'])!=pkca.canonical(view['binding']):diff.append('binding')
        for group in ('slots','records'):
            # Compare available independently sourced fields; unseen fields remain unresolved.
            for k,v in view[group].items():
                if k not in received[group] or pkca.canonical(received[group][k])!=pkca.canonical(v):diff.append(group+':'+k)
            diff.extend(group+':extra:'+k for k in sorted(set(received[group])-set(c[group])))
            diff.extend(group+':missing:'+k for k in sorted(set(c[group])-set(received[group])) if group+':'+k not in diff)
    if diff:status='RECEIVED_VIEW_MISMATCH'
    elif r['unresolved']:status='RECEIVING_SOURCE_HOLD'
    else:
        result=pkca.admit_snapshot(c['binding'],r['snapshot_sha256'],received,c['required_nonnull'])
        status='SOURCE_VIEW_MATCH_DECLARED' if result=='MATCH_DECLARED_NOT_AUTHORITY' else 'RECEIVED_VIEW_MISMATCH'
    r.update(review_status=status,differences=diff);return r

def main():
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('root');a.add_argument('contract');a.add_argument('--contract-pin',required=True);a.add_argument('--received');x=a.parse_args()
    try:
        c=pkca.strict_load(x.contract)
        out=review(x.root,c,x.contract_pin,pkca.strict_load(x.received)) if x.received else compile_view(x.root,c,x.contract_pin)
        print(json.dumps(out,indent=2,ensure_ascii=False));return 0
    except (ValueError,TypeError,KeyError,OSError,RecursionError) as e:print(json.dumps({'status':'INVALID_INPUT','reason':str(e),'scope_note':SCOPE}));return 2
if __name__=='__main__':sys.exit(main())
