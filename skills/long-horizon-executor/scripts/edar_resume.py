#!/usr/bin/env python3
"""EDAR.1 offline decision model. Declared records only; no effects or authority."""
import argparse
import json
from pathlib import Path

FIELDS = frozenset(('project','task','gate','target_revision','attempt_key','acceptance_id','consumer_id'))
STATES = ('pending','accepted','failed','recovery','reported_complete','unavailable','unknown')
KINDS = ('EXTERNAL_OBSERVED','LOCAL_CHECKED','SOURCE_REPORTED','UNVERIFIED')
AUTHORITATIVE = KINDS[:2]
SCOPE = 'Declared-record advisory only; no external verification, scheduling, permission or execution.'

def binding(v):
    return isinstance(v,dict) and set(v)==FIELDS and all(isinstance(x,str) and x.strip() for x in v.values())

def load(path):
    def pairs(seq):
        d={}
        for k,v in seq:
            if k in d: raise ValueError('duplicate key: '+k)
            d[k]=v
        return d
    def invalid(_): raise ValueError('nonfinite JSON')
    return json.loads(Path(path).read_text(encoding='utf-8'),object_pairs_hook=pairs,parse_constant=invalid)

def assess(doc):
    def invalid(reason):
        return {'dependency':'INVALID_INPUT','consumer_action':'HOLD','prior_reconciliation_required':None,'independent_ready':[], 'reason':reason,'scope':SCOPE}
    if not isinstance(doc,dict): return invalid('object required')
    expected=doc.get('expected'); current=doc.get('current'); obs=doc.get('observation')
    authority=doc.get('authority'); effect=doc.get('effect'); prior=doc.get('prior_reconciliation'); independent=doc.get('independent_ready')
    if not binding(expected) or ('current' not in doc or (current is not None and not binding(current))): return invalid('invalid or missing binding')
    if authority not in ('valid','revoked','unknown') or effect not in ('not_started','in_progress','unknown','verified_done') or type(prior) is not bool: return invalid('invalid authority/effect/reconciliation state')
    if not isinstance(independent,list) or any(not isinstance(x,str) or not x.strip() for x in independent) or len(set(independent))!=len(independent): return invalid('invalid independent frontier')
    # Independent work is a supplied, separately admitted frontier; reject the bound task/consumer there.
    if expected['task'] in independent or expected['consumer_id'] in independent: return invalid('dependent task in independent frontier')
    if obs is not None:
        if (not isinstance(obs,dict) or not binding(obs.get('binding')) or obs.get('state') not in STATES or obs.get('evidence_kind') not in KINDS or type(obs.get('fresh')) is not bool or not isinstance(obs.get('evidence_ref'),str)):
            return invalid('invalid observation')
    reconcile=prior or effect=='unknown'
    if current is None: dep='VERIFICATION_REQUIRED'; reason='current binding unresolved'
    elif expected!=current: dep='BINDING_CHANGED'; reason='current task/revision/attempt/contract differs'
    elif obs is None: dep='VERIFICATION_REQUIRED'; reason='no domain observation'
    elif obs['binding']!=expected: dep='BINDING_CHANGED'; reason='observed result belongs to another binding'
    elif obs['state']=='unavailable': dep='SOURCE_UNAVAILABLE'; reason='source access gap'
    elif not obs['fresh'] or obs['evidence_kind'] not in AUTHORITATIVE or not obs['evidence_ref'].strip():
        dep='VERIFICATION_REQUIRED'; reason='no current admitted domain evidence'
    else:
        dep={'pending':'AWAITING_EXTERNAL_RESULT','accepted':'ACCEPTED','failed':'FAILED','recovery':'RECOVERY_REQUIRED','reported_complete':'VERIFICATION_REQUIRED','unknown':'VERIFICATION_REQUIRED'}[obs['state']]
        reason='declared domain state: '+obs['state']
    # Reconciliation stays visible even if the card is stale or authorization was revoked.
    if reconcile: action='RECONCILE_PRIOR_EFFECT'
    elif authority!='valid': action='AUTHORITY_HOLD'
    elif current!=expected or dep=='BINDING_CHANGED': action='RECONCILE_BINDING'
    elif effect=='verified_done': action='ALREADY_COMPLETED'
    elif effect=='in_progress': action='CHECK_EXISTING_EFFECT'
    elif dep=='ACCEPTED': action='RESUME_ELIGIBLE'
    elif dep=='AWAITING_EXTERNAL_RESULT': action='WAIT_FOR_SIGNAL'
    elif dep=='FAILED': action='DIAGNOSE_FAILURE'
    elif dep=='RECOVERY_REQUIRED': action='RECONCILE_PRODUCER'
    elif dep=='SOURCE_UNAVAILABLE': action='REQUEST_EVIDENCE'
    else: action='VERIFY_RESULT'
    return {'dependency':dep,'consumer_action':action,'prior_reconciliation_required':reconcile,'independent_ready':list(independent),'reason':reason,'scope':SCOPE}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('input');a=p.parse_args()
    try: out=assess(load(a.input))
    except (ValueError,OSError,RecursionError) as e: out={'dependency':'INVALID_INPUT','consumer_action':'HOLD','reason':str(e),'scope':SCOPE}
    print(json.dumps(out,ensure_ascii=False,indent=2));return 2 if out['dependency']=='INVALID_INPUT' else 0
if __name__=='__main__': raise SystemExit(main())
