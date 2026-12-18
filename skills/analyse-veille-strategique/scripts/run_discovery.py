#!/usr/bin/env python3
"""Portable JSON CLI for optional exact strategic-intelligence operations.

Read one already authorized local JSON file; write a result to stdout. No network,
execution of external actions, implicit data collection or installed dependencies.
"""
import argparse
import json
import sys
from pathlib import Path
from dynamic_policy import solve,best_fixed,replay,check_projection,quotient_model,SearchLimit
from offer_architecture import solve_offers,replay_offers
from opportunity_math import overlap_bounds
from economic_value import unit_economics,paired_value
from claim_witness import verify_policy_claim,qualify_gate,model_digest
from mechanism_qualification import qualify_worlds


def strict_json(path):
    def object_pairs(pairs):
        d={}
        for k,v in pairs:
            if k in d:raise ValueError(f'duplicate JSON key {k!r}')
            d[k]=v
        return d
    def bad_float(v):raise ValueError(f'exact integers or rational strings required, got {v!r}')
    with Path(path).open(encoding='utf-8') as f:
        text=f.read(20_000_001)
    if len(text)>20_000_000:raise ValueError('input text exceeds cap')
    return json.loads(text,object_pairs_hook=object_pairs,parse_float=bad_float,parse_constant=bad_float)


def run(command,data,mode='all'):
    if command=='dynamic':
        result={'model_sha256':model_digest(data),'direct':solve(data,order=[]),'adaptive':solve(data),'best_fixed':best_fixed(data)}
        for k,r in list(result.items()):
            if k!='model_sha256' and r['status']=='FEASIBLE':
                r['witness']=replay(data,r['policy'],order=[] if k=='direct' else r['order'] if k=='best_fixed' else None)
        return result
    if command=='projection':
        if set(data)!={'model','mapping'}:raise ValueError('model and mapping required')
        result=check_projection(data['model'],data['mapping'])
        if result['valid']:result['quotient']=quotient_model(data['model'],data['mapping'])
        return result
    if command=='overlap':return overlap_bounds(data)
    if command=='offers':
        modes=['fixed','baseline','staged','both'] if mode=='all' else [mode]
        # In an all-mode comparison an absent baseline or no offered prefixes is
        # not a measured infeasibility; keep the unavailable model class visible.
        out={}
        for m in modes:
            if m in ('baseline','both') and any(w['baseline'] is None for w in data['worlds']) and mode=='all':out[m]={'status':'NOT_SUPPLIED_BASELINE'};continue
            r=solve_offers(data,m)
            if r['status']=='FEASIBLE':r['witness']=replay_offers(data,m,r['policy'])
            out[m]=r
        return out
    if command=='economics':return unit_economics(data)
    if command=='paired-value':return paired_value(data)
    if command=='technical':return qualify_worlds(data)
    if command=='gate':return qualify_gate(data)
    if command=='claim':
        if set(data)!={'model','claim','expected'}:raise ValueError('model, claim and independently supplied expected contract required')
        return verify_policy_claim(data['model'],data['claim'],data['expected'])
    raise ValueError('unknown operation')


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('command',choices=['dynamic','projection','overlap','offers','economics','paired-value','technical','gate','claim'])
    p.add_argument('file');p.add_argument('--mode',choices=['all','fixed','baseline','staged','both'],default='all')
    a=p.parse_args(argv)
    try:r=run(a.command,strict_json(a.file),a.mode)
    except SearchLimit as e:r={'status':'LIMIT_EXCEEDED','reason':str(e)}
    except (ValueError,TypeError,KeyError,AttributeError,OSError) as e:
        print(json.dumps({'status':'INVALID_INPUT','reason':str(e)},ensure_ascii=False),file=sys.stderr);return 2
    print(json.dumps(r,ensure_ascii=False,sort_keys=True,indent=2));return 0

if __name__=='__main__':raise SystemExit(main())
