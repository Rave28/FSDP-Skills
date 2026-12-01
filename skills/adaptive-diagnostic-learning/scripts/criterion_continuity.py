#!/usr/bin/env python3
"""Project historical rubric support into narrow entry candidates after a revision."""
import hashlib,json,sys
from pathlib import Path
from transfer_evidence import review, req, fields, text, labels

QUALIFIED={'BASELINE_IN_LEDGER','INDEPENDENT_IN_LEDGER','DELAYED_IN_LEDGER'}
ADVERSE={'FRESH_CRITERION_FAILURE','UNRESOLVED_CRITERIA'}

def digest(d):
    return hashlib.sha256(json.dumps(d,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()).hexdigest()

def validate(c):
    fields(c,'target rubric_revision rubric_source rules criteria')
    req(all(text(c[k]) for k in ('target','rubric_revision','rubric_source')),'contract identity')
    rules=c['rules'];crit=c['criteria']
    req(isinstance(rules,dict) and len(rules)<=256 and all(text(k) and text(v) for k,v in rules.items()),'rule anchors')
    req(isinstance(crit,dict) and 1<=len(crit)<=128 and all(text(k) for k in crit),'criteria')
    for v in crit.values():
        fields(v,'statement scope needs reads allowed_supports')
        req(text(v['statement']) and text(v['scope']),'criterion meaning/scope')
        req(labels(v['needs'])<=set(crit),'unknown prerequisite')
        req(labels(v['reads'])<=set(rules),'missing rule anchor')
        labels(v['allowed_supports'])
    order=[];visiting=set();done=set()
    def dfs(k):
        req(k not in visiting,'prerequisite cycle')
        if k in done:return
        visiting.add(k)
        for p in sorted(crit[k]['needs']):dfs(p)
        visiting.remove(k);done.add(k);order.append(k)
    for k in sorted(crit):dfs(k)
    return order

def canonical_criterion(c):
    return {k:(sorted(v) if isinstance(v,list) else v) for k,v in c.items()}

def project(d):
    fields(d,'old new prior_ledger');old,new,ledger=d['old'],d['new'],d['prior_ledger']
    validate(old);order=validate(new)
    reviewed=review(ledger)
    applicable=[i for i in ledger['items'] if i['target']==old['target']]
    req(bool(applicable),'no old-target items')
    req(all(i['rubric_revision']==old['rubric_revision'] and set(i['criteria'])==set(old['criteria']) for i in applicable),'old rubric or criterion binding mismatch')
    old_hash=digest(ledger)
    attempts=[a for a in reviewed['attempts'] if a['target']==old['target']]
    result={};entry={};changed=set();oldc=old['criteria'];newc=new['criteria']
    def historical(k):
        if k not in oldc:return None,False
        candidates=[a for a in attempts if a['status'] in QUALIFIED and a['criterion_results'][k]=='PASS' and set(a['supports'])<=set(oldc[k]['allowed_supports'])]
        if not candidates:return None,False
        a=candidates[-1]
        adverse=any(b['event_index']>a['event_index'] and b['status'] in ADVERSE and b['criterion_results'][k]!='PASS' for b in attempts)
        return {v:a[v] for v in ('event_index','time','item','family','phase','status','response_ref','supports')},adverse
    for k in order:
        c=newc[k];support,adverse=historical(k);diff=[]
        if k in oldc:
            p=oldc[k]
            if canonical_criterion(c)!=canonical_criterion(p):diff.append('criterion_contract')
            for r in sorted(set(c['reads'])|set(p['reads'])):
                if old['rules'].get(r)!=new['rules'].get(r):diff.append('rule:'+r)
        dep=sorted(p for p in c['needs'] if p not in entry)
        semantic_dep=sorted(p for p in c['needs'] if p in changed)
        if k not in oldc:status='NEW_CRITERION';changed.add(k)
        elif diff:status='REASSESS_CHANGED';changed.add(k)
        elif semantic_dep:status='REASSESS_DEPENDENCY';changed.add(k)
        elif adverse:status='REVIEW_LATER_EVIDENCE'
        elif not support:status='NO_QUALIFYING_PRIOR_EVIDENCE'
        elif dep:status='REVIEW_PREREQUISITE_EVIDENCE'
        else:
            status='RETAIN_SCOPE';entry[k]=f'prior-ledger:{old_hash}:event:{support["event_index"]}:criterion:{k}'
        result[k]={'status':status,'scope':c['scope'],'changes':diff,'affected_dependencies':dep,'historical_support':support,'new_observation':False}
    retired={}
    for k in sorted(set(oldc)-set(newc)):
        support,adverse=historical(k);retired[k]={'old_scope':oldc[k]['scope'],'historical_support':support,'later_adverse':adverse}
    return {'status':'ENTRY_REVIEW_ONLY','scope':reviewed['scope'],'authority':'NOT_GRANTED','input_sha256':digest(d),'prior_ledger_sha256':old_hash,'old_contract_sha256':digest(old),'new_contract_sha256':digest(new),'old_rubric_source':old['rubric_source'],'new_rubric_source':new['rubric_source'],'criteria':result,'retired_criteria':retired,'entry_candidates':entry,'reassessment_or_instruction_review':sorted(set(newc)-set(entry)),'exposed_families':reviewed['exposed_families'],'current_revision_attempts':[],'limits':'Exact declared criterion/rule/dependency comparison and prior ledger review only. Confirm original rubric correspondence, dependency completeness, scope and current entry applicability with instructor/learner. No new attempt, actual learning, psychometric score, retention guarantee, independent freshness beyond declared history, or authority. Synthetic stays synthetic.'}

def main():
    try:
        req(len(sys.argv)==2,'usage: criterion_continuity.py INPUT.json');p=Path(sys.argv[1]);req(p.stat().st_size<=8_000_000,'input too large');print(json.dumps(project(json.loads(p.read_text())),ensure_ascii=False,indent=2));return 0
    except (ValueError,OSError,RecursionError,TypeError) as e:print(json.dumps({'status':'INVALID_INPUT','reason':str(e)}));return 2
if __name__=='__main__':sys.exit(main())
