"""Project a revised effect DAG onto the original local replay evidence. No effects."""
import json,sys
from pathlib import Path
from replay import replay

def require(ok,msg):
    if not ok:raise ValueError(msg)
def text(v):return isinstance(v,str) and bool(v.strip())

def project(cfg):
    raw=cfg['desired'];require(isinstance(raw,list) and len(raw)<=1000,'invalid desired effects')
    desired={}
    for e in raw:
        require(isinstance(e,dict) and set(e)=={'key','revision','payload','after'} and all(text(e[k]) for k in ('key','revision','payload')),'invalid desired effect')
        require(e['key'] not in desired and isinstance(e['after'],list) and all(text(k) for k in e['after']) and len(e['after'])==len(set(e['after'])),'duplicate identity or dependency')
        desired[e['key']]=e
    for e in raw:require(set(e['after'])<=desired.keys(),'missing desired dependency')
    # Kahn sort (no execution); stable ordering for deterministic replay.
    pending=set(desired);order=[]
    while pending:
        ready=sorted(k for k in pending if set(desired[k]['after'])<=set(order))
        require(bool(ready),'dependency cycle');order.extend(ready);pending.difference_update(ready)
    r=replay({'events':cfg['events']});states=r['final'];refused={e['key'] for e in r['events'] if e['disposition']=='REFUSED'}
    basis=cfg.get('applied_basis',{});require(isinstance(basis,dict),'invalid basis map')
    for k,b in basis.items():
        require(text(k) and isinstance(b,dict) and set(b)=={'revision','payload','dependencies'} and text(b['revision']) and text(b['payload']) and isinstance(b['dependencies'],dict),'invalid basis record')
        for j,v in b['dependencies'].items():require(text(j) and isinstance(v,dict) and set(v)=={'revision','payload'} and all(text(a) for a in v.values()),'invalid dependency basis')
    out={}
    for k in order:
        e=desired[k];s=states.get(k);same=bool(s and (s['revision'],s['payload'])==(e['revision'],e['payload']));state=s['state'] if s else 'NOT_STARTED'
        blockers=[j for j in e['after'] if out[j]['status']!='SATISFIED']
        expected_basis={'revision':e['revision'],'payload':e['payload'],'dependencies':{j:{'revision':desired[j]['revision'],'payload':desired[j]['payload']} for j in e['after']}}
        basis_supported=basis.get(k)==expected_basis if e['after'] or k in basis else True
        if k in refused:status='TRACE_REVIEW'
        elif s and not same and e['revision'] in s['seen_revisions']:status='REVISION_CONFLICT'
        elif state in ('UNCERTAIN','IN_FLIGHT'):status='RECONCILE'
        elif state=='APPLIED':status=('APPLIED_REVIEW_DEPENDENCY' if blockers or not basis_supported else 'SATISFIED') if same else 'AMEND_REQUIRED'
        elif blockers:status='WAIT_DEPENDENCY'
        elif s and not same:status='REPREPARE'
        else:status='READY_FOR_PREFLIGHT'
        out[k]={'key':k,'desired_revision':e['revision'],'prior_revision':s['revision'] if s else None,'prior_state':state,'prior_payload':s['payload'] if s else None,'status':status,'blocked_by':blockers,'dependency_basis_matches':basis_supported if state=='APPLIED' else None,'reconcile_required':state in ('UNCERTAIN','IN_FLIGHT') or k in refused}
    for k in sorted((states.keys()|refused)-desired.keys()):
        s=states.get(k);state=s['state'] if s else 'UNKNOWN'
        status='TRACE_REVIEW' if k in refused else 'RECONCILE_DROPPED' if state in ('UNCERTAIN','IN_FLIGHT') else 'RETAIN_APPLIED' if state=='APPLIED' else 'RETAIN_DRAFT'
        out[k]={'key':k,'desired_revision':None,'prior_revision':s['revision'] if s else None,'prior_state':state,'prior_payload':s['payload'] if s else None,'status':status,'blocked_by':[],'reconcile_required':state in ('UNCERTAIN','IN_FLIGHT') or k in refused}
    return {'effects':[out[k] for k in list(order)+sorted(out.keys()-desired.keys())],'replay':r,'execution':'PLAN_ONLY','limits':'Supplied local replay and desired effect dependencies only. Never executes or cancels, authenticates receipts, grants approval, guarantees exactly-once or creates an automation. A changed applied effect needs an explicit authorized amendment.'}

if __name__=='__main__':
    if len(sys.argv)!=2:raise SystemExit('usage: batch_projection.py MODEL.json')
    print(json.dumps(project(json.loads(Path(sys.argv[1]).read_text())),indent=2))
