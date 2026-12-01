#!/usr/bin/env python3
"""Review explicitly scoped optional method cues against independently admitted facts.

No retrieval, causal uplift inference, native memory mutation or automatic choice.
"""
import argparse,hashlib,json,re
from pathlib import Path

MAX_ROWS=256

def need(ok,msg):
    if not ok:raise ValueError(msg)

def fields(x,f,label):need(isinstance(x,dict) and set(x)==set(f.split()),label+': exact fields required')
def text(x):need(isinstance(x,str) and 0<len(x)<=4096 and bool(x.strip()),'nonblank bounded text required');return x
def rows(x):need(isinstance(x,list) and len(x)<=MAX_ROWS,'bounded list required');return x
def digest(x):return hashlib.sha256(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()
def eq(x,y):return digest(x)==digest(y)
def scope(x,pattern=False):
    fields(x,'project branch operation','scope')
    for k,v in x.items():
        text(v);need(pattern or v!='*','wildcard not valid in current scope')
    # A broad project scope must also be branch-neutral. A specific branch
    # under an unrestricted project would ambiguously refer to unrelated work.
    need(x['project']!='*' or x['branch']=='*','ambiguous cross-project branch scope')
def predicates(x):
    need(isinstance(x,dict) and len(x)<=MAX_ROWS,'bounded predicate map required')
    for k,v in x.items():
        text(k);need(v is not None and type(v) in {str,int,bool},'predicate requires exact known scalar (null is unknown)')
    return x

def match(p,f):
    unknown=[]
    for k,v in p.items():
        if k not in f or f[k] is None:unknown.append(k)
        elif not eq(f[k],v):return 'NO',[]
    return ('UNKNOWN',sorted(unknown)) if unknown else ('YES',[])

def select(context,cues,expected_context_sha256):
    need(isinstance(expected_context_sha256,str) and re.fullmatch('[a-f0-9]{64}',expected_context_sha256) and digest(context)==expected_context_sha256,'independent current context digest mismatch')
    fields(context,'schema_version scope facts allowed_moves direct_alternative','context')
    need(type(context['schema_version']) is int and context['schema_version']==1,'schema_version must be 1')
    scope(context['scope']);facts=context['facts'];need(isinstance(facts,dict) and len(facts)<=MAX_ROWS,'bounded facts required')
    for k,v in facts.items():text(k);need(v is None or type(v) in {str,int,bool},'facts must be known exact scalars or unknown null')
    allowed=[text(x) for x in rows(context['allowed_moves'])];need(len(allowed)==len(set(allowed)),'duplicate allowed move');direct=context['direct_alternative'];need(bool(allowed),'at least one admitted candidate move required');need(direct is None or text(direct) in allowed,'direct alternative must be allowed or explicitly unavailable')
    seen=set();out={};eligible={}
    for q in rows(cues):
        fields(q,'id scope move choice_group when unless source observations','cue')
        k=text(q['id']);need(k not in seen,'duplicate cue id');seen.add(k)
        scope(q['scope'],True);move=text(q['move']);group=text(q['choice_group']);text(q['source']);predicates(q['when'])
        exceptions=[predicates(x) for x in rows(q['unless'])];need(all(exceptions),'empty exception would exclude every context')
        evidence=[]
        for obs in rows(q['observations']):
            fields(obs,'unit verdict regime when ref','observation');text(obs['unit']);text(obs['ref']);predicates(obs['when']);need(obs['verdict'] in {'SUPPORT','COUNTER'},'invalid evidence verdict');need(obs['regime'] in {'OWNER_REPORTED','SOURCE_REPORTED','LOCAL_CHECKED','EXTERNAL_OBSERVED','INFERRED','NOT_OBSERVED'},'invalid evidence regime')
            evidence.append(obs)
        cond,missing=match(q['when'],facts); exception_matches=[match(x,facts) for x in exceptions]
        support=set();counter=set();unobserved=set();unknown_counter=set();unknown_positive=set()
        for obs in evidence:
            m,unknown=match(obs['when'],facts)
            if obs['regime'] in {'INFERRED','NOT_OBSERVED'}:
                if m!='NO':unobserved.add(obs['unit'])
                continue
            if m=='YES':(support if obs['verdict']=='SUPPORT' else counter).add(obs['unit'])
            elif m=='UNKNOWN':(unknown_positive if obs['verdict']=='SUPPORT' else unknown_counter).update(unknown)
        missing=set(missing)|set().union(*(set(unk) for state,unk in exception_matches if state=='UNKNOWN'))|unknown_counter
        in_scope=all(q['scope'][x] in ('*',context['scope'][x]) for x in q['scope'])
        if not in_scope:status='OUT_OF_SCOPE'
        elif move not in allowed:status='NOT_ALLOWED_BY_CURRENT_TASK'
        elif cond=='NO':status='NOT_APPLICABLE'
        elif any(state=='YES' for state,_ in exception_matches):status='EXCEPTION_MATCH'
        elif counter:status='REVIEW_COUNTEREVIDENCE'
        elif missing:status='RECOVER_CONTEXT'
        elif not support and unknown_positive:status='RECOVER_CONTEXT';missing|=unknown_positive
        elif not support:status='UNSUPPORTED_HYPOTHESIS'
        else:status='OPTIONAL_CANDIDATE';eligible.setdefault(group,[]).append((k,move))
        out[k]={'status':status,'move':move,'choice_group':group,'support_units':sorted(support),'counter_units':sorted(counter),'unobserved_units':sorted(unobserved),'missing_facts':sorted(missing),'source':q['source']}
    conflicts={}
    for group,candidates in eligible.items():
        alternatives=sorted({move for _,move in candidates})
        if len(alternatives)>1:
            conflicts[group]=alternatives
            for k,_ in candidates:out[k]['status']='COMPARE_ALTERNATIVES'
    return {'schema_version':1,'scope':context['scope'],'context_sha256':expected_context_sha256,'direct_alternative':direct,'cues':out,'choice_conflicts':conflicts,'automatic_application':False,'native_memory_changed':False,'limitations':'Scope and predicates are explicitly admitted descriptions, not inferred intent. Optional cues only; source units deduplicated without statistical weighting. Applicable counterevidence requires review; no causal improvement or memory persistence inferred.'}

def load(p):
    need(p.stat().st_size<=2_000_000,'input too large')
    def pairs(x):
        d={}
        for k,v in x:need(k not in d,'duplicate JSON key');d[k]=v
        return d
    def bad(x):raise ValueError('nonfinite JSON')
    return json.loads(p.read_text(encoding='utf-8'),object_pairs_hook=pairs,parse_constant=bad)
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('context',type=Path);p.add_argument('cues',type=Path);p.add_argument('--context-sha256',required=True);a=p.parse_args()
    try:print(json.dumps(select(load(a.context),load(a.cues),a.context_sha256),indent=2,sort_keys=True,ensure_ascii=False));return 0
    except (ValueError,TypeError,KeyError,AttributeError,OSError,RecursionError) as e:print(json.dumps({'status':'INVALID_INPUT','reason':str(e)}));return 2
if __name__=='__main__':raise SystemExit(main())
