#!/usr/bin/env python3
"""Recompute exact scores on a fixed, exposed local development contract.
Not a model evaluator, hidden-test runner, trusted sandbox or native admission gate.
"""
import argparse
import hashlib
import json
import re
from pathlib import Path

def require(ok, message):
    if not ok: raise ValueError(message)
def digest(x):
    return hashlib.sha256(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()
def fields(x, names):
    require(isinstance(x,dict) and set(x)==set(names.split()),'unexpected or missing fields')
def pin(x):return isinstance(x,str) and re.fullmatch('[0-9a-f]{64}',x) is not None
def text(x):return isinstance(x,str) and bool(x.strip())
def grade(case, output):
    if case['grade']=='EXACT_JSON':return int(digest(case['expected'])==digest(output))
    if case['grade']=='REFERENCE_SET':
        return int(isinstance(output,list) and all(text(v) for v in output) and len(output)==len(set(output)) and sorted(output)==sorted(case['expected']))
    raise ValueError('unsupported grader')

def assess(contract, rows, expected_contract_sha256):
    require(pin(expected_contract_sha256) and digest(contract)==expected_contract_sha256,'contract pin mismatch')
    fields(contract,'schema_version regime arms cases')
    require(type(contract['schema_version']) is int and contract['schema_version']==1 and contract['regime']=='LOCAL_DEVELOPMENT','only exposed local development supported')
    arms=contract['arms'];fields(arms,'direct candidate');require(all(pin(v) for v in arms.values()),'arm revision required')
    require(isinstance(contract['cases'],list) and 0<len(contract['cases'])<=4096,'bounded nonempty cases required')
    cases={}
    for case in contract['cases']:
        fields(case,'id family input_sha256 opportunity grade expected protected')
        k=case['id'];require(text(k) and k not in cases and text(case['family']) and text(case['opportunity']) and pin(case['input_sha256']) and type(case['protected']) is bool,'invalid case identity')
        require(case['grade'] in {'EXACT_JSON','REFERENCE_SET'} and grade(case,case['expected'])==1,'invalid grader or expected value')
        cases[k]=case
    require(isinstance(rows,list) and len(rows)<=2*len(cases),'invalid row count')
    scores={};issues=[];seen=set()
    for row in rows:
        fields(row,'case arm input_sha256 revision opportunity regime output declared_grade receipt_sha256')
        k,a=row['case'],row['arm'];require(k in cases and a in arms and (k,a) not in seen,'unknown or duplicate receipt');seen.add((k,a));case=cases[k]
        if row['regime']!='LOCAL_DEVELOPMENT' or row['revision']!=arms[a] or row['input_sha256']!=case['input_sha256'] or row['opportunity']!=case['opportunity']:
            issues.append({'case':k,'arm':a,'status':'INCOMPARABLE_RECEIPT'});continue
        body={key:value for key,value in row.items() if key!='receipt_sha256'}
        if row['receipt_sha256']!=digest(body):
            issues.append({'case':k,'arm':a,'status':'INVALID_RECEIPT'});continue
        actual=grade(case,row['output'])
        if type(row['declared_grade']) is not int or row['declared_grade']!=actual:
            issues.append({'case':k,'arm':a,'status':'INVALID_GRADE','recomputed':actual});continue
        scores[k,a]=actual
    pairs={};missing=[];protected=[];wins=[];losses=[]
    for k,case in cases.items():
        if (k,'direct') not in scores or (k,'candidate') not in scores:
            missing.append(k);continue
        x,y=scores[k,'direct'],scores[k,'candidate'];pairs[k]={'direct':x,'candidate':y,'family':case['family']}
        if y>x:wins.append(k)
        if y<x:
            losses.append(k)
            if case['protected']:protected.append(k)
    # Fixed planned-cohort contrast; absent or invalid scores are unknown,
    # not incorrect responses. Bounds use only admitted binary scores.
    lo = hi = unknown_direct = unknown_candidate = 0
    unresolved_protected_losses = []
    for k, case in cases.items():
        d, t = scores.get((k, 'direct')), scores.get((k, 'candidate'))
        unknown_direct += int(d is None)
        unknown_candidate += int(t is None)
        lower = (0 if t is None else t) - (1 if d is None else d)
        upper = (1 if t is None else t) - (0 if d is None else d)
        lo += lower
        hi += upper
        if case['protected'] and (d is None or t is None) and lower < 0:
            unresolved_protected_losses.append(k)
    bounds = {'lower_sum': lo, 'upper_sum': hi, 'denominator': len(cases),
              'unknown_direct': unknown_direct, 'unknown_candidate': unknown_candidate,
              'unresolved_protected_losses': unresolved_protected_losses}
    status=('PROTECTED_REGRESSION' if protected else 'INCOMPLETE_OR_INVALID' if missing or issues else 'LOCAL_TRADEOFF' if wins and losses else 'LOCAL_IMPROVEMENT_WITHIN_CONTRACT' if wins else 'LOCAL_REGRESSION' if losses else 'NO_OBSERVED_GAIN')
    return {'status':status,'planned_contrast_bounds':bounds,'pairs':pairs,'missing_pairs':missing,'issues':issues,'wins':wins,'losses':losses,'protected_regressions':protected,'planned_pairs':len(cases),'complete_pairs':len(pairs),'direct_total_complete':sum(v['direct'] for v in pairs.values()),'candidate_total_complete':sum(v['candidate'] for v in pairs.values()),'native_admission':False,'causal_claim':False,'scope':'Deterministic local grading on declared exposed cases; hashes are not authentication or semantic verification. No independent confirmation.'}

def load(p):
    require(p.stat().st_size<=16_000_000,'input too large')
    def pairs(seq):
        out={}
        for k,v in seq:require(k not in out,'duplicate JSON key');out[k]=v
        return out
    def bad(s):raise ValueError('nonfinite JSON')
    return json.loads(p.read_text(),object_pairs_hook=pairs,parse_constant=bad)

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('contract',type=Path);p.add_argument('rows',type=Path);p.add_argument('--contract-sha256',required=True);a=p.parse_args()
    try:print(json.dumps(assess(load(a.contract),load(a.rows),a.contract_sha256),indent=2,sort_keys=True));return 0
    except (ValueError,KeyError,TypeError,OSError,RecursionError) as e:print(json.dumps({'status':'INVALID_INPUT','reason':str(e)}));return 2
if __name__=='__main__':raise SystemExit(main())
