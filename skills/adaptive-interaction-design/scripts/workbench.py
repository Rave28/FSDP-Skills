"""Typed requests and evidence-bound workflow projection, never an execution engine."""
import argparse
import copy
import json
import re
from pathlib import Path
from prompt_library import digest, need, word, nonblank, LANGS

ROOT = Path(__file__).resolve().parents[1]
TOKEN = re.compile(r'\{\{([a-z][a-z0-9_]*)\}\}')
FIELD = re.compile(r'[a-z][a-z0-9_]*\Z')
SHA = re.compile(r'[0-9a-f]{64}\Z')
STATES = ('verified', 'pending', 'unknown', 'failed')


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def fields_equal(d, keys, label):
    need(isinstance(d, dict) and set(d) == set(keys), label)


def string_list(a, valid, label):
    need(isinstance(a, list) and all(isinstance(v, str) and valid(v) for v in a), label)
    need(len(a) == len(set(a)), label + ' duplicates')


def is_sha(s):
    return isinstance(s, str) and bool(SHA.fullmatch(s))


def validate_library(lib):
    fields_equal(lib, ('schema','library_id','scope','fields','operations'), 'library fields')
    need(type(lib['schema']) is int and lib['schema'] == 1 and word(lib['library_id']) and nonblank(lib['scope']), 'library identity')
    fs, ops = lib['fields'], lib['operations']
    need(isinstance(fs, dict) and fs and isinstance(ops, dict) and ops, 'empty library')
    for k, f in fs.items():
        need(isinstance(k, str) and FIELD.fullmatch(k), 'field name')
        need(isinstance(f, dict) and f.get('type') in ('text','choice','integer','boolean'), 'field type')
        kind = f['type']
        fields_equal(f, {'type','max_length'} if kind=='text' else {'type','choices'} if kind=='choice' else {'type','min','max'} if kind=='integer' else {'type'}, 'field contract')
        if kind=='text':
            need(type(f['max_length']) is int and 1 <= f['max_length'] <= 20000, 'text limit')
        elif kind=='choice':
            string_list(f['choices'], nonblank, 'choices'); need(f['choices'], 'empty choices')
        elif kind=='integer':
            need(type(f['min']) is int and type(f['max']) is int and f['min'] <= f['max'], 'integer bounds')
    for key, op in ops.items():
        need(word(key), 'operation id')
        fields_equal(op, ('fields','requires','provides','outcomes','variants'), 'operation fields')
        string_list(op['fields'], lambda x:x in fs, 'parameter names')
        string_list(op['requires'], word, 'artifact inputs')
        need(word(op['provides']), 'output kind')
        string_list(op['outcomes'], word, 'outcomes'); need(op['outcomes'], 'no outcomes')
        fields_equal(op['variants'], LANGS, 'language variants')
        for v in op['variants'].values():
            fields_equal(v, ('title','body'), 'variant fields')
            need(nonblank(v['title']) and nonblank(v['body']), 'empty variant')
            tokens = TOKEN.findall(v['body'])
            need(set(tokens)==set(op['fields']), 'variant parameter mismatch')
            rest = TOKEN.sub('',v['body'])
            need('{{' not in rest and '}}' not in rest, 'unknown token syntax')
    return lib


def validate_values(lib, values, required=None):
    required=set(lib['fields'] if required is None else required)
    need(isinstance(values,dict) and required <= set(values) <= set(lib['fields']), 'parameter set')
    for k in values:
        f=lib['fields'][k]
        v = values[k]; kind = f['type']
        ok = (nonblank(v) and len(v)<=f['max_length']) if kind=='text' else (isinstance(v,str) and v in f['choices']) if kind=='choice' else (type(v) is int and f['min']<=v<=f['max']) if kind=='integer' else type(v) is bool
        need(ok, 'invalid parameter: '+k)
    return values


def operation_request(lib, op_id, values, locale):
    validate_library(lib)
    need(locale in LANGS and isinstance(op_id,str) and op_id in lib['operations'], 'operation or locale')
    op=lib['operations'][op_id]; v=op['variants'][locale]
    validate_values(lib,values,op['fields'])
    # Substitute once, as quoted JSON data, never as a second template or program.
    body=TOKEN.sub(lambda m:json.dumps(values[m[1]],ensure_ascii=False,separators=(',',':')),v['body'])
    return dict(operation=op_id,title=v['title'],body=body,locale=locale,
                requires=list(op['requires']),provides=op['provides'],
                operation_sha256=digest(dict(contract={k:x for k,x in op.items() if k!='variants'},variant=v,field_contracts={k:lib['fields'][k] for k in op['fields']})),parameters={k:copy.deepcopy(values[k]) for k in op['fields']},
                execution_performed=False,authority_granted=False)


def compose(lib, order, values, locale):
    """Produce an ordered plan, not the artifacts or evidence it requires."""
    validate_library(lib)
    need(locale in LANGS,'locale');string_list(order,lambda x:x in lib['operations'],'operation order');need(order,'empty composition')
    validate_values(lib,values,{k for op in order for k in lib['operations'][op]['fields']})
    producers={};stages=[]
    for k in order:
        op=lib['operations'][k]
        need(all(a in producers for a in op['requires']), 'missing predecessor for '+k)
        need(op['provides'] not in producers, 'ambiguous producer: '+op['provides'])
        # Repeated operation types or alternate producers require explicit workflow inputs.
        r=operation_request(lib,k,values,locale)
        stages.append(dict(request=r,inputs={a:producers[a] for a in op['requires']}))
        producers[op['provides']]=k
    return dict(stages=stages,composition_sha256=digest(stages),state='PLAN_ONLY',execution_performed=False)


def validate_workflow(lib, plan):
    validate_library(lib)
    fields_equal(plan,('schema','workflow_id','library_id','scope','nodes'),'workflow fields')
    need(type(plan['schema']) is int and plan['schema']==1 and word(plan['workflow_id']), 'workflow identity')
    need(plan['library_id']==lib['library_id'] and plan['scope']==lib['scope'],'library or scope mismatch')
    need(isinstance(plan['nodes'],list) and 1<=len(plan['nodes'])<=100,'node count')
    seen={}
    for node in plan['nodes']:
        fields_equal(node,('id','operation','inputs','when'),'node fields')
        k=node['id'];op_id=node['operation']
        need(word(k) and k not in seen and isinstance(op_id,str) and op_id in lib['operations'],'node identity')
        op=lib['operations'][op_id]
        fields_equal(node['inputs'],op['requires'],'required artifact inputs')
        need(isinstance(node['when'],dict),'conditions')
        for parent, allowed in node['when'].items():
            need(parent in seen,'unknown/forward dependency')
            string_list(allowed,lambda x:x in lib['operations'][seen[parent]['operation']]['outcomes'],'outcome conditions')
            need(allowed,'empty condition')
        for artifact, parent in node['inputs'].items():
            need(isinstance(parent,str) and parent in seen and parent in node['when'],'unbound input dependency')
            need(lib['operations'][seen[parent]['operation']]['provides']==artifact,'artifact mismatch')
        seen[k]=node
    return plan


def validate_receipt(r):
    fields_equal(r,('binding_sha256','state','outcome','evidence_ref','artifact_sha256'),'receipt fields')
    need(is_sha(r['binding_sha256']) and r['state'] in STATES and nonblank(r['evidence_ref']),'receipt identity')
    if r['state']=='verified':
        need(word(r['outcome']) and is_sha(r['artifact_sha256']),'verified receipt content')
    else:
        need(r['outcome'] is None and r['artifact_sha256'] is None,'nonverified receipt must not certify output')
    return r


def project(lib, plan, snapshot):
    """Project declared state. A digest is neither proof nor current authority."""
    validate_workflow(lib,plan)
    fields_equal(snapshot,('project','branch','locale','parameters','receipts'),'snapshot fields')
    need(nonblank(snapshot['project']) and nonblank(snapshot['branch']) and snapshot['locale'] in LANGS,'workspace identity')
    values=validate_values(lib,snapshot['parameters'],{k for n in plan['nodes'] for k in lib['operations'][n['operation']]['fields']});receipts=snapshot['receipts'];locale=snapshot['locale']
    need(isinstance(receipts,dict),'receipt map')
    for k,r in receipts.items():
        need(word(k),'receipt id');validate_receipt(r)
    views={};accepted={}
    for n in plan['nodes']:
        k=n['id'];op=lib['operations'][n['operation']];r=receipts.get(k)
        # A false branch is only established by a currently admitted verified predecessor.
        mismatch=[p for p,a in n['when'].items() if (p in accepted and accepted[p]['outcome'] not in a) or views[p]['status']=='BRANCH_NOT_SELECTED']
        absent=[p for p in n['when'] if p not in accepted and p not in mismatch]
        binding=None;req=None
        if not mismatch and not absent:
            req=operation_request(lib,n['operation'],values,locale)
            binding=digest(dict(project=snapshot['project'],branch=snapshot['branch'],locale=locale,
                                library_id=lib['library_id'],scope=lib['scope'],workflow_id=plan['workflow_id'],
                                node=n,operation_sha256=req['operation_sha256'],parameters=req['parameters'],
                                parent_receipts={p:digest(accepted[p]) for p in n['when']}))
        # Never hide unresolved effects even if a branch became unselected or its inputs changed.
        if r and r['state']=='unknown': status='RECONCILE_EFFECT'
        elif r and r['state']=='pending': status='WAIT_EXTERNAL' if binding==r['binding_sha256'] else 'RECONCILE_EFFECT'
        elif mismatch: status='BRANCH_NOT_SELECTED'
        elif absent: status='WAIT_DEPENDENCY'
        elif not r: status='READY_TO_REQUEST'
        elif r['binding_sha256']!=binding: status='REFRESH_RECEIPT'
        elif r['state']=='failed': status='HOLD_FAILURE'
        else:
            need(r['outcome'] in op['outcomes'],'outcome not offered by operation')
            status='VERIFIED_DECLARED';accepted[k]=r
        v=dict(id=k,status=status,binding_sha256=binding,waiting_for=absent,unselected_by=mismatch,
               historical_receipt=copy.deepcopy(r),request=None)
        if status=='READY_TO_REQUEST':
            v['request']=dict(request=req,workspace={x:snapshot[x] for x in ('project','branch','locale')},
                              library_id=lib['library_id'],scope=lib['scope'],workflow_id=plan['workflow_id'],node_id=k,binding_sha256=binding,
                              inputs={a:copy.deepcopy(accepted[p]) for a,p in n['inputs'].items()},
                              execution_performed=False,authority_granted=False)
        views[k]=v
    orphans={k:dict(receipt=copy.deepcopy(r),status='RECONCILE_EFFECT' if r['state'] in ('unknown','pending') else 'HISTORICAL_ONLY') for k,r in receipts.items() if k not in views}
    return dict(nodes=list(views.values()),ready=[k for k,v in views.items() if v['status']=='READY_TO_REQUEST'],
                unresolved=[k for k,v in views.items() if v['status'] in ('WAIT_EXTERNAL','RECONCILE_EFFECT')]+[k for k,v in orphans.items() if v['status']=='RECONCILE_EFFECT'],
                orphan_receipts=orphans,execution_performed=False,authority_granted=False,
                evidence_scope='DECLARED_RECEIPTS_ONLY')


def prepare(lib,plan,snapshot,node_id,expected_binding):
    """Compare current inputs before a request. No effect or authorization follows."""
    view=project(lib,plan,snapshot)
    n=next((n for n in view['nodes'] if n['id']==node_id),None)
    if n is None or n['status']!='READY_TO_REQUEST' or not is_sha(expected_binding) or n['binding_sha256']!=expected_binding:
        return dict(status='REFRESH_OR_RECONCILE',execution_performed=False,authority_granted=False)
    return dict(status='REQUEST_READY',envelope=n['request'],unresolved=view['unresolved'],
                execution_performed=False,authority_granted=False)


def compare(lib,plan,before,after):
    """Compare two views without discarding receipts or approving any transition."""
    a,b=project(lib,plan,before),project(lib,plan,after)
    old={n['id']:n for n in a['nodes']}; new={n['id']:n for n in b['nodes']}
    kept=[k for k in old if old[k]['status']==new[k]['status']=='VERIFIED_DECLARED' and old[k]['historical_receipt']==new[k]['historical_receipt']]
    lost=[k for k in old if old[k]['status']=='VERIFIED_DECLARED' and k not in kept]
    return dict(retained_verified=kept,not_currently_verified=lost,
                new_ready=[k for k in b['ready'] if k not in a['ready']],
                changed=[dict(id=k,before=old[k]['status'],after=new[k]['status']) for k in old if old[k]['status']!=new[k]['status']],
                unresolved=b['unresolved'],scope='DECLARED_COMPARISON_ONLY',execution_performed=False)


def checkpoint(lib,plan,snapshot):
    """Portable content-bound snapshot; no persistent save or source authentication."""
    project(lib,plan,snapshot)
    payload=dict(schema=1,library_sha256=digest(lib),workflow_sha256=digest(plan),snapshot=copy.deepcopy(snapshot))
    return dict(payload=payload,sha256=digest(payload),saved=False)


def restore(lib,plan,packet):
    fields_equal(packet,('payload','sha256','saved'),'checkpoint fields')
    need(packet['saved'] is False,'helper checkpoint must not claim persistence')
    p=packet['payload'];fields_equal(p,('schema','library_sha256','workflow_sha256','snapshot'),'checkpoint payload')
    need(type(p['schema']) is int and p['schema']==1 and packet['sha256']==digest(p),'checkpoint digest')
    need(p['library_sha256']==digest(lib) and p['workflow_sha256']==digest(plan),'checkpoint resource revision changed')
    return dict(snapshot=copy.deepcopy(p['snapshot']),view=project(lib,plan,p['snapshot']),restored_locally=True,authority_granted=False)


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('mode',choices=['render','compose','project','prepare','compare','checkpoint','restore']);p.add_argument('input',type=Path)
    p.add_argument('--library',type=Path,default=ROOT/'references/workbench-operations.json');p.add_argument('--workflow',type=Path,default=ROOT/'references/workbench-review.json');p.add_argument('--locale',choices=LANGS)
    a=p.parse_args();lib=read(a.library);d=read(a.input)
    if a.mode=='render': out=operation_request(lib,d['operation'],d['parameters'],a.locale or d.get('locale','en'))
    elif a.mode=='compose': out=compose(lib,d['order'],d['parameters'],a.locale or d.get('locale','en'))
    elif a.mode=='project': out=project(lib,read(a.workflow),d)
    elif a.mode=='compare': out=compare(lib,read(a.workflow),d['before'],d['after'])
    elif a.mode=='checkpoint': out=checkpoint(lib,read(a.workflow),d)
    elif a.mode=='restore': out=restore(lib,read(a.workflow),d)
    else: out=prepare(lib,read(a.workflow),d['snapshot'],d['node_id'],d['binding_sha256'])
    print(json.dumps(out,ensure_ascii=False,indent=2))

if __name__=='__main__': main()
