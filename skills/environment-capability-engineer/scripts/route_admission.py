#!/usr/bin/env python3
"""Assess explicitly reviewed read/local-computation routes; never execute or grant authority."""
import argparse,json,re
from pathlib import Path
from resource_resolution import digest,pairs
GATES={'DIRECT':{},'LOCAL_TOOL':{'resource':'EXACT_RESOURCE_REVIEW','runtime':'RUNTIME_OBSERVATION'},'NATIVE_READ':{'schema':'SCHEMA_DISCOVERY','access':'ACCESS_OBSERVATION'}}
EFFECTS={'read_only','local_compute'}

def need(b,m):
    if not b:raise ValueError(m)
def exact(d,fields):need(isinstance(d,dict) and set(d)==set(fields.split()),'Invalid fields: '+fields)
def text(s):need(isinstance(s,str) and bool(s.strip()) and len(s)<=512,'Invalid label')
def sha(s):need(isinstance(s,str) and re.fullmatch('[0-9a-f]{64}',s) is not None,'Invalid digest')
def basis(q,r):return digest({'request':{k:v for k,v in q.items() if k!='routes'},'route':r})
def gates(r):return {'authority':'SCOPE_REVIEW','semantics':'DOMAIN_REVIEW',**GATES[r['mode']]}
def assess(q,observations,pin,*,current_attempt=None):
    # Preserve the legacy schema; explicit attempt mode has a separate field
    # and a receiving-side binding that is not derived from the request.
    attempt_mode = current_attempt is not None or (isinstance(q,dict) and 'attempt_id' in q)
    exact(q,'task input_sha256 target host allowed_effects routes'+(' attempt_id' if attempt_mode else ''))
    if attempt_mode:
        text(current_attempt);text(q['attempt_id'])
        need(q['attempt_id']==current_attempt,'Receiving attempt mismatch')
    sha(pin);need(digest(q)==pin,'Independent request pin mismatch');text(q['task']);text(q['host']);sha(q['input_sha256'])
    need(isinstance(q['target'],dict) and bool(q['target']),'Explicit target');a=q['allowed_effects'];need(isinstance(a,list) and len(a)==len(set(a)) and bool(a) and set(a)<=EFFECTS,'Only read/local computation allowed')
    need(isinstance(q['routes'],list) and 0<len(q['routes'])<=64,'Bounded routes');routes={}
    for r in q['routes']:
        exact(r,'id mode operation effect target_sha256');text(r['id']);text(r['operation']);sha(r['target_sha256']);need(r['id'] not in routes and r['mode'] in GATES and r['effect'] in EFFECTS,'Invalid route');need(r['mode']!='NATIVE_READ' or r['effect']=='read_only','Native read cannot have another effect');routes[r['id']]=r
    need(isinstance(observations,list) and len(observations)<=384,'Bounded observations');obs={}
    for o in observations:
        exact(o,'route gate basis_sha256 kind state ref');sha(o['basis_sha256']);text(o['ref']);text(o['kind']);need(o['route'] in routes and o['gate'] in gates(routes[o['route']]) and o['state'] in ('PASS','FAIL','UNKNOWN'),'Invalid observation');key=(o['route'],o['gate']);need(key not in obs,'Duplicate observation');obs[key]=o
    results={};eligible=[];probes=[]
    for rid,r in routes.items():
        b=basis(q,r);failed=[];pending=[]
        if r['target_sha256']!=digest(q['target']):failed.append('target')
        if r['effect'] not in a:failed.append('effect')
        for g,k in gates(r).items():
            o=obs.get((rid,g))
            if o is None or o['basis_sha256']!=b or o['kind']!=k or o['state']=='UNKNOWN':pending.append(g)
            elif o['state']=='FAIL':failed.append(g)
        status='BLOCKED' if failed else 'UNRESOLVED' if pending else 'ELIGIBLE_IN_DECLARED_REVIEW'
        results[rid]={'status':status,'failed':sorted(failed),'unresolved':sorted(pending),'basis_sha256':b}
        if status=='ELIGIBLE_IN_DECLARED_REVIEW':eligible.append(rid)
        elif status=='UNRESOLVED':probes.extend(rid+':'+g for g in pending)
    # Only unresolved requirements that could change immediate completion; no automatic probes.
    # When a sufficient route exists, another may still matter for a distinct objective.
    result = {'request_sha256':pin,'eligible':eligible,'routes':results,'probe_candidates':[] if eligible else sorted(probes),'authority':'NOT_GRANTED','execution':'NOT_RUN','scope':'Caller-reviewed requirements for a bounded read/local attempt only. References and gate states are not authenticated; no runtime, permission, semantic equivalence or optimality certificate. Recheck actual authority/resources before use.'}

    if attempt_mode:result['attempt_id']=q['attempt_id']
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('input',type=Path);p.add_argument('--request-sha256',required=True);p.add_argument('--current-attempt',help='Independently supplied current attempt ID; requires attempt_id in request');a=p.parse_args()
    try:
        need(a.input.stat().st_size<=4_000_000,'Input too large');d=json.loads(a.input.read_text(),object_pairs_hook=pairs);exact(d,'request observations');print(json.dumps(assess(d['request'],d['observations'],a.request_sha256,current_attempt=a.current_attempt),indent=2,sort_keys=True));return 0
    except (ValueError,TypeError,KeyError,AttributeError,IndexError,OSError,RecursionError) as e:print(json.dumps({'status':'INVALID_INPUT','reason':str(e)}));return 2
if __name__=='__main__':raise SystemExit(main())
