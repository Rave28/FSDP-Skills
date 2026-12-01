#!/usr/bin/env python3
"""Exact, bounded interaction information model. No external actions or UI inspection."""
import argparse
from collections import defaultdict
from functools import lru_cache
import json
from pathlib import Path
import sys


def require(condition, message):
    if not condition:
        raise ValueError(message)


def fields(obj, names):
    require(isinstance(obj, dict) and set(obj) == set(names), 'expected fields: '+', '.join(names))


def token(x):
    require(isinstance(x,str) and 0 < len(x) <= 256 and bool(x.strip()), 'nonempty string token required (max 256 chars)')
    return x


def tokens(seq, *, cap=32, empty=False):
    require(isinstance(seq,list) and (0 if empty else 1) <= len(seq) <= cap, 'invalid token list length')
    out=[token(x) for x in seq]
    require(len(set(out)) == len(out), 'duplicate token')
    return set(out)


def mapping(obj, cap, empty=False):
    require(isinstance(obj,dict) and 1 <= len(obj) <= cap, 'invalid mapping length')
    return {token(k):tokens(v,empty=empty) for k,v in obj.items()}


def parse_contexts(data, cap):
    fields(data, ['mode','contexts'])
    cs=data['contexts']
    require(isinstance(cs,list) and 1 <= len(cs) <= cap, f'context count must be in 1..{cap}')
    out=[]; ids=set(); ch=None; gs=None
    for c in cs:
        fields(c,['id','views','goals'])
        ident=token(c['id']); require(ident not in ids,'duplicate context id'); ids.add(ident)
        views=mapping(c['views'],8); goals=mapping(c['goals'],16,empty=True)
        if ch is None: ch=set(views); gs=set(goals)
        require(set(views)==ch and set(goals)==gs,'all contexts must explicitly specify the same channels and goals')
        out.append({'id':ident,'views':views,'goals':goals})
    return out


def requirements(cs, indices):
    req=defaultdict(list)
    for i in indices:
        c=cs[i]
        for h,obs in c['views'].items():
            for o in obs:
                for g,a in c['goals'].items():
                    req[(h,o,g)].append((c['id'],a))
    return req


def intersect(rows):
    return set.intersection(*(a for _,a in rows))


def analyze(cs, indices, detail=True):
    dec=[]; conflicts=[]
    for (h,o,g),rows in sorted(requirements(cs,indices).items()):
        common=intersect(rows)
        if not common:
            if not detail: return False,[],[]
            # Delete redundant contexts until inclusion-minimal; not minimum-cardinality.
            witness=list(rows)
            for x in rows:
                trial=[v for v in witness if v[0]!=x[0]]
                if trial and not intersect(trial): witness=trial
            conflicts.append({'channel':h,'observation':o,'goal':g,'contexts':[i for i,_ in rows],
                              'minimal_contexts':[i for i,_ in witness],
                              'success_sets':{i:sorted(a) for i,a in witness}})
        elif detail:
            dec.append({'channel':h,'observation':o,'goal':g,'action':min(common),'common_actions':sorted(common)})
    return not conflicts,dec,conflicts


def audit(data):
    cs=parse_contexts(data,256)
    good,dec,conf=analyze(cs,range(len(cs)))
    return {'status':'SUFFICIENT' if good else 'AMBIGUOUS','decoder':dec,'conflicts':conf,
            'scope':'supplied contexts, goals, action sets and possible received observations; not measured human behavior'}


def cue_design(data):
    cs=parse_contexts(data,12); n=len(cs)
    impossible=[c['id'] for c in cs if any(not a for a in c['goals'].values())]
    if impossible:
        return {'status':'NO_SUCCESS_ACTION','contexts':impossible,'minimum_cues':None}
    full=(1<<n)-1
    good=[False]*(full+1); good[0]=True
    for s in range(1,full+1):
        # Downward closure of feasible color blocks makes the subset test cheaper.
        low=s&-s
        if good[s^low]: good[s]=analyze(cs,[i for i in range(n) if s>>i&1],False)[0]
    @lru_cache(None)
    def best(s):
        if not s: return (0,())
        if good[s]: return (1,(s,))
        anchor=s&-s; best_result=(n+1,())
        b=s
        while b:
            if b&anchor and good[b]:
                count,blocks=best(s^b)
                cand=(count+1,(b,)+blocks)
                if cand<best_result: best_result=cand
            b=(b-1)&s
        return best_result
    count,blocks=best(full)
    code={}; dec=[]; groups=[]
    for k,b in enumerate(blocks):
        ix=[i for i in range(n) if b>>i&1]
        ok,d,_=analyze(cs,ix); assert ok
        ids=[cs[i]['id'] for i in ix]; groups.append(ids)
        for i in ids: code[i]=k
        for entry in d: dec.append({'cue':k,**entry})
    return {'status':'EXACT_MINIMUM','minimum_cues':count,'minimum_fixed_bits':(count-1).bit_length(),
            'code':code,'blocks':groups,'decoder':dec,'compatible_nonempty_blocks':sum(good)-1,
            'scope':'one fixed cue per context, received exactly on every declared channel; all modeled goals; finite subset partition optimality only'}


def undo_information(data):
    fields(data,['mode','histories']); hs=data['histories']
    require(isinstance(hs,list) and 1<=len(hs)<=4096,'history count must be in 1..4096')
    groups=defaultdict(list); ids=set()
    for h in hs:
        fields(h,['id','record','target']); i=token(h['id']); r=token(h['record']); t=token(h['target'])
        require(i not in ids,'duplicate history id'); ids.add(i); groups[r].append((i,t))
    code={}; dec=[]; coll=[]; k=1
    for r,rows in sorted(groups.items()):
        ts=sorted({t for _,t in rows}); lookup={t:j for j,t in enumerate(ts)}; k=max(k,len(ts))
        for i,t in rows: code[i]=lookup[t]
        for t,j in lookup.items(): dec.append({'record':r,'symbol':j,'target':t})
        if len(ts)>1: coll.append({'record':r,'targets':ts,'histories':[i for i,_ in rows]})
    return {'status':'EXACT_INFORMATION_REQUIREMENT','minimum_extra_symbols':k,'minimum_fixed_bits':(k-1).bit_length(),
            'code':code,'decoder':dec,'collisions':coll,
            'scope':'exact recovery target identification, encoder knows history and record, symbol received exactly; not actual reversibility or storage/latency proof'}


def solve(data):
    require(isinstance(data,dict) and 'mode' in data,'mode required')
    mode=data['mode']
    require(isinstance(mode,str),'mode must be string')
    methods={'audit':audit,'cue-design':cue_design,'undo-information':undo_information}
    require(mode in methods,'unsupported mode')
    return methods[mode](data)


def strict_object(pairs):
    result={}
    for k,v in pairs:
        require(k not in result,'duplicate JSON key: '+k); result[k]=v
    return result


def main():
    ap=argparse.ArgumentParser(description=__doc__); ap.add_argument('input',nargs='?'); args=ap.parse_args()
    try:
        raw=Path(args.input).read_text(encoding='utf-8') if args.input else sys.stdin.read(2_000_001)
        require(len(raw)<=2_000_000,'input exceeds character limit')
        data=json.loads(raw,object_pairs_hook=strict_object)
        print(json.dumps(solve(data),indent=2,ensure_ascii=False,allow_nan=False))
    except (ValueError,TypeError,OSError,RecursionError) as exc:
        print('INVALID_INPUT: '+str(exc),file=sys.stderr); return 2
    return 0

if __name__=='__main__': raise SystemExit(main())
