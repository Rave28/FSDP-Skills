#!/usr/bin/env python3
"""Exact shared affine-clock box bounds. No source retrieval or authority decision."""
import argparse
import json
from fractions import Fraction
from pathlib import Path


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def number(v):
    require(type(v) in (int, str), 'use exact integers or rational strings')
    require(len(str(v)) <= 100, 'number too long')
    return Fraction(v)


def analyze(model):
    require(isinstance(model, dict) and set(model) == {'parameters','times','required_stage','content_bound','semantic_match','policy_admitted'}, 'invalid fields')
    raw = model['parameters']
    require(isinstance(raw, dict) and len(raw) <= 32, 'bounded parameter map required')
    box = {}
    for k, v in sorted(raw.items()):
        require(isinstance(k, str) and k.strip() and isinstance(v,list) and len(v)==2, 'invalid interval')
        lo,hi=map(number,v);require(lo<=hi,'reversed interval');box[k]=(lo,hi)
    times = model['times']; names=('publication','receipt','ready')
    require(isinstance(times,dict) and {'publication','decision'}<=set(times)<=set(names)|{'decision'},'publication and decision required')
    require(model['required_stage'] in names,'unknown required stage')
    for k in ('content_bound','semantic_match','policy_admitted'):
        require(model[k] is None or type(model[k]) is bool,'gate must be true, false or null')
    forms={}
    for k, v in times.items():
        require(isinstance(v,dict) and set(v)=={'constant','coefficients'} and isinstance(v['coefficients'],dict) and set(v['coefficients'])<=set(box),'invalid affine time')
        forms[k]=(number(v['constant']),{p:number(v['coefficients'].get(p,0)) for p in box})
    def diff(left,right):
        a,b=forms[left],forms[right];c=a[0]-b[0];weights={p:a[1][p]-b[1][p] for p in box}
        low={p:box[p][0 if w>=0 else 1] for p,w in weights.items()};high={p:box[p][1 if w>=0 else 0] for p,w in weights.items()}
        lo=c+sum(weights[p]*low[p] for p in box);hi=c+sum(weights[p]*high[p] for p in box)
        return {'range':[str(lo),str(hi)],'min_witness':{p:str(x) for p,x in low.items()},'max_witness':{p:str(x) for p,x in high.items()},'timing':'ON_TIME' if hi<=0 else 'LATE' if lo>0 else 'MIXED'}
    available=[k for k in names if k in forms]
    order=[{'earlier':a,'later':b,**diff(a,b)} for a,b in zip(available,available[1:])]
    stages={k:diff(k,'decision') for k in available}
    stage=model['required_stage']
    if any(x['timing']!='ON_TIME' for x in order):verdict='REVIEW_CLOCK_MODEL'
    elif stage not in stages:verdict='HOLD_REQUIRED_STAGE'
    elif model['content_bound'] is not True:verdict='HOLD_PUBLICATION_EVIDENCE'
    elif model['semantic_match'] is not True:verdict='HOLD_SEMANTIC_MISMATCH'
    elif model['policy_admitted'] is not True:verdict='HOLD_POLICY'
    else:verdict={'ON_TIME':'ELIGIBLE_WITH_SOURCE','LATE':'INELIGIBLE_LATE','MIXED':'HOLD_TIMING_AMBIGUITY'}[stages[stage]['timing']]
    return {'status':'EXACT_BOX_BOUNDS','required_stage':stage,'stages':stages,'chronology':order,'verdict':verdict,'scope':'Conditional on supplied jointly admissible affine box, exact version binding and policy assertions; no clock authentication, receipt proof or domain-specific admission.'}


def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('input',type=Path);a=ap.parse_args()
    try:
        require(a.input.stat().st_size<=1000000,'input too large')
        def unique(pairs):
            d={}
            for k,v in pairs:require(k not in d,'duplicate key');d[k]=v
            return d
        print(json.dumps(analyze(json.loads(a.input.read_text(),object_pairs_hook=unique)),indent=2,sort_keys=True))
    except (ValueError,TypeError,KeyError,OSError,ZeroDivisionError) as e:
        print(json.dumps({'status':'INVALID_INPUT','reason':str(e)}));return 2
    return 0
if __name__=='__main__':raise SystemExit(main())
