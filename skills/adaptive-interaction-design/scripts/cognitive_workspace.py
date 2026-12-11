"""AID FDL-05: finite evidence-bound planning and revision/branch previews.
All semantic admissions, offered routes, facts, costs and eligibility are caller-supplied.
Pure local computation: no retrieval, execution, approval, external effects or authentication.
"""
import argparse
import copy
import hashlib
import json
import re
from pathlib import Path
from aid_outcome_compiler import compile_outcomes

MAX_FACTS = 512
MAX_CLAIMS = 256
UNRESOLVED = {'unknown', 'pending'}
RESOLVED = {'verified', 'reconciled', 'not_applied'}


def need(condition, message):
    if not condition:
        raise ValueError(message)


def digest(value):
    data = json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=False, allow_nan=False)
    return hashlib.sha256(data.encode('utf-8')).hexdigest()


def is_text(x):
    return isinstance(x, str) and bool(x.strip())


def pin(x):
    return isinstance(x, str) and re.fullmatch(r'[0-9a-f]{64}', x) is not None


def fact_ref(s, key):
    return {'type': 'fact', 'id': key, 'pin': digest(s['facts'][key])}


def claim_identity(c):
    # This is the semantic assertion/contract, not an exact receipt for its proof.
    return digest({k:c[k] for k in ('contract', 'value', 'level')})


def claim_ref(s, key):
    return {'type': 'claim', 'id': key, 'pin': claim_identity(s['claims'][key])}


def check_refs(refs, nonempty=False):
    need(isinstance(refs, list) and (not nonempty or bool(refs)), 'invalid or empty support')
    for r in refs:
        need(isinstance(r, dict) and set(r)=={'type','id','pin'} and r['type'] in ('fact','claim') and is_text(r['id']) and pin(r['pin']), 'invalid reference')
    need(len({(r['type'],r['id']) for r in refs})==len(refs),'duplicate dependency in conjunction')


def validate(s):
    need(isinstance(s,dict) and type(s.get('schema')) is int and s['schema']==1,'workspace schema')
    scope=s.get('scope'); need(isinstance(scope,dict) and set(scope)=={'project','workspace','goal'} and all(map(is_text,scope.values())), 'workspace scope')
    need(is_text(s.get('branch')) and s.get('mode') in ('actual','scenario'),'branch/mode')
    need(s.get('parent') is None or pin(s['parent']),'parent identity')
    need(s['mode']!='scenario' or pin(s.get('parent')),'scenario parent required')
    for name,limit in [('facts',MAX_FACTS),('claims',MAX_CLAIMS)]:
        obj=s.get(name); need(isinstance(obj,dict) and len(obj)<=limit and all(map(is_text,obj)),f'{name}: invalid or search limit')
    for f in s['facts'].values():
        need(isinstance(f,dict) and {'value','source','revision','status','kind'}<=set(f),'fact record')
        need(is_text(f['source']) and is_text(f['revision']) and f['status'] in ('admitted','unadmitted') and f['kind'] in ('local_observation','domain_premise','hypothetical'),'fact admission fields')
        need(s['mode']=='scenario' or f['kind']!='hypothetical' or f['status']!='admitted','hypothetical fact in actual workspace')
    for c in s['claims'].values():
        need(isinstance(c,dict) and {'contract','value','supports','level'}<=set(c),'claim record')
        need(c['contract'] is not None and c['level'] in ('reviewed','hypothesis'),'claim contract/level')
        need(isinstance(c['supports'],list) and len(c['supports'])<=64,'support groups')
        need(c['level']=='hypothesis' or bool(c['supports']),'reviewed claim needs support')
        for group in c['supports']: check_refs(group, True)
    effects=s.get('effects'); need(isinstance(effects,dict),'effect ledger')
    for k,e in effects.items():
        need(is_text(k) and isinstance(e,dict) and is_text(e.get('identity')) and e.get('status') in UNRESOLVED|RESOLVED,'effect record')
    need(isinstance(s.get('rules'),list) and isinstance(s.get('planning'),dict),'rule/plan registry')
    # Validate acyclicity even if a particular old pin is no longer live.
    marks={}
    def visit(k):
        if marks.get(k)==2:return
        need(marks.get(k)!=1,'cyclic claim graph')
        marks[k]=1
        for group in s['claims'][k]['supports']:
            for r in group:
                if r['type']=='claim' and r['id'] in s['claims']:visit(r['id'])
        marks[k]=2
    for k in s['claims']:visit(k)
    digest(s) # rejects non-JSON and nonfinite values


def ref_issue(s, r, computed):
    key=r['id']
    if r['type']=='fact':
        f=s['facts'].get(key)
        if f is None:return 'MISSING_FACT'
        if digest(f)!=r['pin']:return 'FACT_REVISION_CHANGED'
        if f['status']!='admitted':return 'FACT_UNADMITTED'
        return None
    c=s['claims'].get(key)
    if c is None:return 'MISSING_CLAIM'
    if claim_identity(c)!=r['pin']:return 'CLAIM_CONTRACT_CHANGED'
    if computed(key)['status']!='SUPPORTED':return 'CLAIM_UNSUPPORTED'
    return None


def project(s):
    """OR of reviewed conjunctive support groups over an acyclic exact-pin graph."""
    validate(s); result={}
    def compute(key):
        if key in result:return result[key]
        c=s['claims'][key]; groups=[]; survived=[]
        for i,g in enumerate(c['supports']):
            missing=[]
            for r in g:
                why=ref_issue(s,r,compute)
                if why:missing.append({'ref':r,'reason':why})
            groups.append(missing)
            if not missing:survived.append(i)
        status='HYPOTHESIS' if c['level']=='hypothesis' else ('SUPPORTED' if survived else 'HOLD')
        result[key]={'status':status,'surviving':survived if status=='SUPPORTED' else [],'missing_by_support':groups,
                     'claim_pin':claim_identity(c),'basis':s['mode']}
        return result[key]
    for k in sorted(s['claims']):compute(k)
    return result


def issues(s, refs, p):
    check_refs(refs)
    out=[]
    for r in refs:
        why=ref_issue(s,r,lambda k:p[k])
        if why:out.append({'ref':r,'reason':why})
    return out


def effect_issues(s, ids):
    need(isinstance(ids,list) and len(ids)==len(set(ids)) and all(map(is_text,ids)),'effect references')
    return [{'effect':k,'reason':'EFFECT_MISSING_OR_UNRESOLVED'} for k in ids if s['effects'].get(k,{}).get('status') not in RESOLVED]


def fork(s, branch, changes):
    validate(s); need(is_text(branch) and branch!=s['branch'],'distinct branch')
    need(isinstance(changes,dict) and set(changes)<=set(s['facts']),'only declared facts can be revised')
    b=copy.deepcopy(s); b.update(branch=branch,mode='scenario',parent=digest(s))
    for k,v in changes.items():
        if digest(v)==digest(s['facts'][k]['value']):continue
        b['facts'][k]={**b['facts'][k],'value':copy.deepcopy(v),'source':'scenario:'+branch+':'+k,'revision':digest(v),'kind':'hypothetical','status':'admitted'}
    validate(b);return b


def compare(a,b):
    need(a['scope']==b['scope'],'different workspace scope')
    x,y=project(a),project(b); old={k for k,v in x.items() if v['status']=='SUPPORTED'}; new={k for k,v in y.items() if v['status']=='SUPPORTED'}
    stable={k for k in old&new if x[k]['claim_pin']==y[k]['claim_pin']}
    return {'retained':sorted(stable),'lost':sorted(old-stable),'gained_or_changed':sorted(new-stable),
            'unresolved_effects':sorted(k for k,e in b['effects'].items() if e['status'] in UNRESOLVED),
            'effects_unchanged':a['effects']==b['effects'],'basis':b['mode']}


def return_candidates(ancestor,target,branch,ids):
    """Preview selected, jointly supported candidate claims. Never mutates or admits them."""
    for s in (ancestor,target,branch):validate(s)
    need(ancestor['scope']==target['scope']==branch['scope'] and ancestor['branch']==target['branch'],'return scope/lineage')
    need(branch['mode']=='scenario' and branch['branch']!=target['branch'] and branch['parent']==digest(ancestor),'exact fork anchor required')
    need(branch['effects']==ancestor['effects'],'branch effect reconciliation required')
    need(target['mode']=='actual','return destination must be actual in this contract')
    need(isinstance(ids,(list,tuple)) and len(ids)==len(set(ids)) and set(ids)<=set(branch['claims']),'selected claim IDs')
    bp=project(branch); tp=project(target); draft=copy.deepcopy(target); rows={}; pending=set(ids)
    for k in sorted(pending):
        c=branch['claims'][k]; old=target['claims'].get(k)
        if old is not None and claim_identity(old)!=claim_identity(c):status='CONFLICT'
        elif bp[k]['status']!='SUPPORTED':status='SOURCE_UNSUPPORTED'
        else:continue
        rows[k]={'id':k,'status':status,'claim':copy.deepcopy(c)}
    pending-=set(rows)
    # Solve selected support transfer to a fixed point; no need to import unselected ancestors.
    while pending:
        changed=False
        for k in sorted(pending):
            c=branch['claims'][k]; p=project(draft)
            viable=[g for g in c['supports'] if not issues(draft,g,p)]
            if not viable:continue
            old=draft['claims'].get(k)
            # Keep already admitted target support; don't replace it with branch support.
            supports=copy.deepcopy(old['supports']) if old else []
            for g in viable:
                if g not in supports:supports.append(copy.deepcopy(g))
            trial=copy.deepcopy(draft); trial['claims'][k]={**copy.deepcopy(c),'supports':supports}
            try: supported=project(trial)[k]['status']=='SUPPORTED'
            except ValueError: supported=False # combined proof cycle/invalid record cannot be transferred
            if not supported:continue
            draft=trial; rows[k]={'id':k,'status':'ELIGIBLE_FOR_REVIEW','claim':copy.deepcopy(draft['claims'][k]),'surviving_branch_supports':copy.deepcopy(viable)};changed=True
        pending-=set(rows)
        if not changed:break
    for k in sorted(pending):
        rows[k]={'id':k,'status':'TARGET_SUPPORT_MISSING','claim':copy.deepcopy(branch['claims'][k]),
                 'missing_by_support':[issues(draft,g,project(draft)) for g in branch['claims'][k]['supports']]}
    return {'ancestor_sha256':digest(ancestor),'target_sha256':digest(target),'branch_sha256':digest(branch),
            'candidates':[rows[k] for k in ids],'effects_unchanged':draft['effects']==target['effects'],
            'admission':'DRAFT_ONLY_REVIEW_REQUIRED','external_effects':'NONE'}


def radar(s, goals):
    """Match reviewed source/target conditions to offered opportunities; no invented bridge proof."""
    p=project(s); out=[]; seen=set()
    need(isinstance(goals,(tuple,list)) and all(map(is_text,goals)),'target goals')
    for rule in s['rules']:
        need(isinstance(rule,dict) and {'id','source','target_requires','goal','proposal','output_claim','output_contract','effects'}<=set(rule),'rule shape')
        need(all(is_text(rule[k]) for k in ('id','goal','proposal','output_claim')) and rule['id'] not in seen,'rule identity');seen.add(rule['id'])
        check_refs(rule['source'],True); check_refs(rule['target_requires']); e=effect_issues(s,rule['effects'])
        if rule['goal'] not in goals:continue
        src=issues(s,rule['source'],p); tgt=issues(s,rule['target_requires'],p); existing=s['claims'].get(rule['output_claim'])
        if existing and digest(existing['contract'])!=digest(rule['output_contract']):status='OUTPUT_CONFLICT'
        elif existing and p[rule['output_claim']]['status']=='SUPPORTED':status='ALREADY_SUPPORTED'
        elif src:status='SOURCE_UNSUPPORTED'
        elif tgt:status='TARGET_PREMISE_MISSING'
        elif e:status='EFFECT_UNRESOLVED'
        else:status='CANDIDATE_FOR_REVIEW'
        out.append({'id':rule['id'],'status':status,'goal':rule['goal'],'proposal':rule['proposal'],
                    'source_gaps':src,'target_gaps':tgt,'effect_gaps':e,'basis':s['mode'],
                    'output_claim':rule['output_claim'],'output_contract':rule['output_contract']})
    return out


def planning_inputs(s):
    p=project(s); cfg=s['planning']; need({'model','operations','target_contracts'}<=set(cfg),'planning contract')
    model=copy.deepcopy(cfg['model']); ops=cfg['operations']; tc=cfg['target_contracts']
    need(isinstance(ops,dict) and set(ops)==set(model['costs']) and set(tc)==set(model['routes']),'operation/target menu mismatch')
    # Validate the original menu BEFORE filtering so malformed entries cannot disappear silently.
    need(all(set(r)<=set(ops) for rs in model['routes'].values() for r in rs) and all(set(pn)<=set(ops) for pn in model['panels']),'unknown operation in menu')
    retained=[]; blocked={}; bindings={}
    for k,op in ops.items():
        need(isinstance(op,dict) and {'contract','requires','effects'}<=set(op) and is_text(op['contract']),'operation contract')
        errs=issues(s,op['requires'],p)+effect_issues(s,op['effects'])
        if errs:blocked[k]=errs;continue
        # Additional output-specific pins can invalidate reuse without denying a fresh operation.
        reuse_inputs=[*op['requires'],*op.get('retention_dependencies',[])]
        reuse_gaps=issues(s,reuse_inputs,p)
        hold=op.get('retain'); use=None
        if hold is not None:
            check_refs([hold]);need(hold['type']=='claim','retention needs reviewed operation-result claim')
            if not reuse_gaps and not issues(s,[hold],p):
                c=s['claims'][hold['id']]; expected={'operation':k,'contract':op['contract'],'inputs':reuse_inputs}
                if c['contract']==expected and c['value']=='completed':retained.append(k);use=hold
        bindings[k]={'contract':op['contract'],'inputs':copy.deepcopy(op['requires']),
                     'effect_records':{e:copy.deepcopy(s['effects'][e]) for e in op['effects']},'retained':copy.deepcopy(use),
                     'retention_inputs':copy.deepcopy(reuse_inputs) if use else [],
                     'remaining_cost':0 if use else model['costs'][k]}
    model['panels']=[[k for k in pn if k not in blocked] for pn in model['panels']]
    return model,sorted(retained),blocked,bindings


def plan(s, goals, budget):
    model,retained,blocked,bindings=planning_inputs(s)
    r=compile_outcomes(model,goals,budget,retained)
    return {**r,'blocked_operations':blocked,'basis':s['mode'],'scope':copy.deepcopy(s['scope']),'branch':s['branch'],
            'unresolved_effects':sorted(k for k,e in s['effects'].items() if e['status'] in UNRESOLVED),
            'admission':'PLAN_ONLY','external_effects':'NONE'}


def prepare(s,goals,budget,chosen=None):
    """Bind one cheapest offered plan, exact goal/operation contracts and route witnesses."""
    r=plan(s,goals,budget);need(r['selected'] and r['full_within_budget'],'no nonempty full plan within budget')
    model,retained,blocked,bindings=planning_inputs(s)
    if chosen is None:chosen=r['optimal_full_plans'][0]
    need(isinstance(chosen,list) and sorted(chosen) in r['optimal_full_plans'],'chosen plan is not a current optimum')
    chosen=sorted(chosen); chosen_set=set(chosen)
    witnesses={}
    for g in r['selected']:
        witnesses[g]=sorted(sorted(set(route)) for route in model['routes'][g] if set(route)<=chosen_set)[0]
    body={'schema':1,'scope':copy.deepcopy(s['scope']),'branch':s['branch'],'mode':s['mode'],'goals':r['selected'],
          'budget':budget,'cost':r['minimum_full_cost'],'chosen':chosen,'goal_contracts':{g:copy.deepcopy(s['planning']['target_contracts'][g]) for g in r['selected']},
          'route_witnesses':witnesses,'steps':{k:bindings[k] for k in chosen},'effect':'PREVIEW_PLAN_ONLY'}
    return {**body,'preview_sha256':digest(body)}


def recheck(expected,current):
    """Check exact plan meaning; a digest is not evidence of an actual emission or consent."""
    try:
        body={k:v for k,v in expected.items() if k!='preview_sha256'}
        need(expected.get('preview_sha256')==digest(body),'preview checksum mismatch')
        new=prepare(current,expected['goals'],expected['budget'],expected['chosen'])
        need(new==expected,'relevant contract or route witness changed')
        return {'valid':True,'status':'PLAN_STILL_ELIGIBLE_LOCALLY','preview_sha256':expected['preview_sha256'],'external_effects':'NONE'}
    except (ValueError,KeyError,TypeError,AttributeError) as e:
        return {'valid':False,'status':'REVIEW_OR_REFRESH_REQUIRED','reason':str(e),'external_effects':'NONE'}


def receive(expected,submitted,current):
    if digest(expected)!=digest(submitted):return {'valid':False,'status':'REQUEST_NOT_EXPECTED','external_effects':'NONE'}
    return recheck(expected,current)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('workspace',type=Path)
    parser.add_argument('command',choices=['inspect','plan','radar','preview','recheck','receive','fork','compare','return'])
    parser.add_argument('--goals',nargs='*',default=[]);parser.add_argument('--budget',type=int,default=0)
    parser.add_argument('--branch');parser.add_argument('--changes',type=Path);parser.add_argument('--other',type=Path)
    parser.add_argument('--ancestor',type=Path);parser.add_argument('--expected',type=Path);parser.add_argument('--claims',nargs='*',default=[])
    a=parser.parse_args();load=lambda p:json.loads(p.read_text(encoding='utf-8'))
    s=load(a.workspace)
    if a.command=='inspect':result=project(s)
    elif a.command=='plan':result=plan(s,a.goals,a.budget)
    elif a.command=='radar':result=radar(s,a.goals)
    elif a.command=='preview':result=prepare(s,a.goals,a.budget)
    elif a.command=='recheck':result=recheck(load(a.expected),s)
    elif a.command=='receive':result=receive(load(a.expected),load(a.other),s)
    elif a.command=='fork':result=fork(s,a.branch,load(a.changes))
    elif a.command=='compare':result=compare(s,load(a.other))
    else:result=return_candidates(load(a.ancestor),s,load(a.other),a.claims)
    print(json.dumps(result,ensure_ascii=False,indent=2))

if __name__=='__main__':main()
