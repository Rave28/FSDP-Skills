#!/usr/bin/env python3
"""Strict same-attempt normalized CI consistency check. No network or trust verification."""
import argparse,json,re
from pathlib import Path
IDENTITY=('repository_id','workflow_id','run_id','run_attempt','event','ref','head_sha','workflow_revision')
INTS=IDENTITY[:4]
SHA_FIELDS=('head_sha','tested_sha','target_sha','workflow_revision')
NONTERMINAL=('queued','in_progress','requested','waiting','pending')
SCOPE='Declared normalized record consistency only; no actual provider, attestation, authority or CI success verified.'

def nonblank(v): return isinstance(v,str) and bool(v.strip())
def pos(v): return type(v) is int and v>0
def sha(v): return isinstance(v,str) and re.fullmatch(r'(?:[a-f0-9]{40}|[a-f0-9]{64})',v) is not None
def digest(v): return isinstance(v,str) and re.fullmatch(r'[a-f0-9]{64}',v) is not None
def assess(doc):
    def out(status,reason): return {'status':status,'reason':reason,'scope':SCOPE,'verified_ci_success':False}
    def invalid(reason): return out('INVALID_INPUT',reason)
    def gap(reason): return out('EVIDENCE_INCOMPLETE',reason)
    if not isinstance(doc,dict) or not isinstance(doc.get('expected'),dict): return invalid('expected contract required')
    e=doc['expected']; o=doc.get('observed'); rj=e.get('required_jobs'); ra=e.get('required_artifacts')
    if not all(pos(e.get(k)) for k in INTS) or not all(sha(e.get(k)) for k in SHA_FIELDS) or not all(nonblank(e.get(k)) for k in ('event','ref','acceptance_id')): return invalid('invalid contract identity')
    if not isinstance(rj,dict) or not rj or any(not nonblank(k) or not isinstance(v,list) or any(not nonblank(x) for x in v) or len(set(v))!=len(v) for k,v in rj.items()): return invalid('required job/step identities must be explicit')
    if not isinstance(ra,dict) or any(not nonblank(k) or not isinstance(v,dict) or type(v.get('attestation_required')) is not bool or 'expected_sha256' not in v or (v['expected_sha256'] is not None and not digest(v['expected_sha256'])) for k,v in ra.items()): return invalid('invalid artifact requirements')
    if o is None: return out('SOURCE_UNAVAILABLE','no observation')
    if not isinstance(o,dict): return invalid('invalid observation')
    if o.get('evidence_kind')!='EXTERNAL_OBSERVED' or o.get('fresh') is not True or not nonblank(o.get('evidence_ref')): return out('VERIFICATION_REQUIRED','missing current provider observation; reports are not passes')
    run=o.get('run')
    if not isinstance(run,dict): return gap('missing run observation')
    if not sha(o.get('current_target_sha')) or not pos(o.get('latest_attempt')): return gap('current target/attempt unresolved')
    if o['current_target_sha']!=e['target_sha'] or o['latest_attempt']!=e['run_attempt']: return out('BINDING_CHANGED','target or latest attempt changed')
    for k in IDENTITY:
        check=pos if k in INTS else sha if k in SHA_FIELDS else nonblank
        if not check(run.get(k)): return gap('run identity absent or malformed: '+k)
        if run[k]!=e[k]: return out('BINDING_CHANGED','run identity mismatch: '+k)
    status=run.get('status'); conclusion=run.get('conclusion')
    if status in NONTERMINAL:
        return out('AWAITING_EXTERNAL_RESULT','observed nonterminal state') if conclusion is None else gap('inconsistent nonterminal conclusion')
    if status!='completed': return out('VERIFICATION_REQUIRED','unrecognized or absent run state')
    if conclusion=='failure': return out('FAILED','observed terminal failure')
    if conclusion in ('cancelled','timed_out','action_required','stale'): return out('RECOVERY_REQUIRED','non-success terminal outcome: '+conclusion)
    if conclusion!='success': return out('REQUIRED_CHECK_NOT_PASSED','run did not conclude success') if nonblank(conclusion) else gap('terminal conclusion missing')
    if o.get('jobs_complete') is not True or not isinstance(o.get('jobs'),list): return gap('attempt job coverage incomplete')
    def index(rows):
        d={}
        for v in rows:
            if not isinstance(v,dict) or not nonblank(v.get('key')) or v['key'] in d: return None
            d[v['key']]=v
        return d
    jobs=index(o['jobs'])
    if jobs is None: return gap('ambiguous job identities')
    def same_attempt(v):
        return pos(v.get('run_id')) and pos(v.get('run_attempt')) and v['run_id']==e['run_id'] and v['run_attempt']==e['run_attempt'] and sha(v.get('tested_sha')) and v['tested_sha']==e['tested_sha']
    def check_executed(v,raw=False):
        if not isinstance(v,dict): return 'missing'
        if v.get('status')!='completed' or v.get('conclusion') not in ('success','failure','skipped','neutral','cancelled','timed_out') or type(v.get('executed')) is not bool: return 'missing'
        if v['conclusion']!='success' or not v['executed']: return 'failed'
        if raw:
            if not nonblank(v.get('outcome')): return 'missing'
            if v['outcome']!='success': return 'failed'
        return 'pass'
    for key,steps in rj.items():
        j=jobs.get(key)
        if j is None: return gap('required job not observed in this attempt: '+key)
        if not same_attempt(j): return out('BINDING_CHANGED','required job belongs to another attempt/revision: '+key)
        result=check_executed(j)
        if result=='missing': return gap('job execution evidence incomplete: '+key)
        if result=='failed': return out('REQUIRED_CHECK_NOT_PASSED','required job did not execute successfully: '+key)
        if steps and not isinstance(j.get('steps'),dict): return gap('required step coverage absent: '+key)
        for step in steps:
            result=check_executed(j['steps'].get(step),raw=True)
            if result=='missing': return gap('required step/raw outcome unobserved: '+key+'/'+step)
            if result=='failed': return out('REQUIRED_CHECK_NOT_PASSED','required step failed or was skipped/masked: '+key+'/'+step)
    if ra:
        if not isinstance(o.get('artifacts'),list): return gap('artifact evidence missing')
        artifacts=index(o['artifacts'])
        if artifacts is None: return gap('ambiguous artifact identities')
        for key,requirement in ra.items():
            a=artifacts.get(key)
            if a is None: return gap('required artifact missing: '+key)
            if not same_attempt(a): return out('BINDING_CHANGED','artifact from another attempt/revision: '+key)
            if not digest(a.get('sha256')) or a.get('bytes_match') is not True or a.get('origin_match') is not True: return gap('artifact byte/origin proof incomplete: '+key)
            if requirement['expected_sha256'] is not None and requirement['expected_sha256']!=a['sha256']: return out('REQUIRED_CHECK_NOT_PASSED','artifact digest mismatch: '+key)
            if requirement['attestation_required'] and a.get('attestation_verified') is not True: return gap('required attestation not established: '+key)
    return out('CONTRACT_MATCH','declared strict same-attempt checks match; obtain actual domain admission before resume')

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('input');a=p.parse_args()
    def pairs(seq):
        d={}
        for k,v in seq:
            if k in d: raise ValueError('duplicate key: '+k)
            d[k]=v
        return d
    def invalid(_): raise ValueError('nonfinite JSON')
    try: out=assess(json.loads(Path(a.input).read_text(encoding='utf-8'),object_pairs_hook=pairs,parse_constant=invalid))
    except (ValueError,OSError,RecursionError) as e: out={'status':'INVALID_INPUT','reason':str(e),'scope':SCOPE,'verified_ci_success':False}
    print(json.dumps(out,ensure_ascii=False,indent=2));return 2 if out['status']=='INVALID_INPUT' else 0
if __name__=='__main__': raise SystemExit(main())
