#!/usr/bin/env python3
"""Exact scoped adaptive assessment and prerequisite-aware fixed-battery design."""
import argparse
from functools import lru_cache
from collections import deque
from itertools import combinations
import json
import sys
from diagnostic import prepare, require, fields, strings, identifier, unique_pairs, InputError

class SearchLimit(Exception):
    pass


def adaptive(model, max_states=200000, max_depth=None):
    require(type(max_states) is int and max_states >= 0, 'invalid state limit')
    require(max_depth is None or type(max_depth) is int and max_depth >= 0, 'invalid depth limit')
    _, items, hypotheses, rem, eligible = prepare(model, 'transfer')
    common = {'phase':model['phase'], 'remaining':rem, 'eligible':eligible,
              'scope':'finite stable response strategies; whole-phase mismatch budget; fresh families; not empirical mastery'}
    if not rem:
        return {**common,'status':'MODEL_CONFLICT'}
    hs=tuple(rem); qs=tuple(eligible)
    targets=tuple(hypotheses[h]['target'] for h in hs)
    fam=tuple(items[q]['family'] for q in qs)
    alph=tuple(tuple(items[q]['alphabet']) for q in qs)
    responses=tuple(tuple(frozenset(hypotheses[h]['responses'][q]) for h in hs) for q in qs)
    start=tuple(rem[h] for h in hs)
    available=tuple(range(len(qs)))
    full_depth=len(set(fam)); cap=full_depth if max_depth is None else min(max_depth,full_depth)
    explored=0; completed=-1

    def labels(b):
        return {targets[i] for i,v in enumerate(b) if v>=0}

    def compatible(b):
        return {h:b[i] for i,h in enumerate(hs) if b[i]>=0}

    def branches(b,q):
        for o in alph[q]:
            bb=tuple(max(-1,v-int(o not in responses[q][i])) if v>=0 else -1 for i,v in enumerate(b))
            if max(bb,default=-1)>=0:
                yield o,bb

    @lru_cache(maxsize=None)
    def search(b, av, depth):
        nonlocal explored
        tg=labels(b)
        if len(tg)==1:
            return {'target':next(iter(tg)), 'remaining':compatible(b)}
        if depth==0 or not av:
            return None
        if explored>=max_states:
            raise SearchLimit
        explored+=1
        # Pairwise indistinguishability obstruction, including family constraint.
        for i,j in combinations((i for i,v in enumerate(b) if v>=0),2):
            if targets[i]!=targets[j]:
                different={fam[q] for q in av if responses[q][i].isdisjoint(responses[q][j])}
                if len(different)<=b[i]+b[j]:
                    return None
        # Distinct singleton families with identical signatures are interchangeable
        # within the declared product-response class. Do not merge family alternatives.
        counts={f:sum(fam[q]==f for q in av) for f in {fam[q] for q in av}}
        seen=set()
        choices=[]
        for q in av:
            signature=(alph[q],tuple(responses[q][i] for i,v in enumerate(b) if v>=0))
            if counts[fam[q]]==1:
                if signature in seen:continue
                seen.add(signature)
            br=list(branches(b,q))
            if len(br)==1 and br[0][1]==b:
                continue
            # Ordering only: worst remaining number of target labels, then hypotheses.
            rank=(max(len(labels(bb)) for _,bb in br),max(sum(v>=0 for v in bb) for _,bb in br),q)
            choices.append((rank,q,br))
        for _,q,br in sorted(choices):
            rest=tuple(r for r in av if fam[r]!=fam[q])
            sub={}
            for o,bb in br:
                child=search(bb,rest,depth-1)
                if child is None:break
                sub[o]=child
            else:
                return {'item':qs[q],'remaining':compatible(b),'branches':sub}
        return None

    if len(labels(start))==1:
        return {**common,'status':'TARGET_ALREADY_FIXED','depth':0,'tree':{'target':next(iter(labels(start))),'remaining':rem},'states':0}
    try:
        for d in range(cap+1):
            tree=search(start,available,d)
            if tree is not None:
                return {**common,'status':'MINIMUM_FOUND','depth':d,'tree':tree,'states':explored,'lower_depths_exhausted':d-1}
            completed=d
    except SearchLimit:
        return {**common,'status':'SEARCH_LIMIT','states':explored,'lower_depths_exhausted':completed}
    return {**common,'status':'NO_POLICY' if cap==full_depth else 'DEPTH_LIMIT','states':explored,'lower_depths_exhausted':completed}


def concept_closures(cs, edges_raw):
    cs=strings(cs,'concepts'); universe=set(cs)
    require(isinstance(edges_raw,list),'prerequisites must be list')
    ancestors={c:set() for c in cs};edges=set()
    for edge in edges_raw:
        require(isinstance(edge,list) and len(edge)==2 and all(identifier(x) and x in universe for x in edge),'invalid prerequisite edge')
        a,b=edge;require((a,b) not in edges,'duplicate prerequisite edge');edges.add((a,b));ancestors[b].add(a)
    for _ in cs:
        for c in cs:
            ancestors[c]|=set().union(*(ancestors[x] for x in list(ancestors[c])))
    require(all(c not in ancestors[c] for c in cs),'cyclic prerequisites')
    return {c:ancestors[c]|{c} for c in cs}


def prerequisite(model):
    fields(model,'concepts prerequisites targets budget items','model')
    down=concept_closures(model['concepts'],model['prerequisites']);universe=set(down)
    targets=strings(model['targets'],'targets');require(set(targets)<=universe,'unknown target')
    e=model['budget'];require(type(e) is int and e>=0,'invalid mismatch budget')
    require(isinstance(model['items'],list),'items must be list')
    items={}
    for x in model['items']:
        fields(x,'id family exposure requires','item')
        require(identifier(x['id']) and identifier(x['family']) and x['id'] not in items,'invalid or duplicate item')
        require(x['exposure'] in ('fresh','taught','unknown'),'invalid exposure')
        r=x['requires'];require(isinstance(r,list) and all(identifier(c) and c in universe for c in r) and len(set(r))==len(r),'invalid concept requirements')
        closure=set().union(*(down[c] for c in r))
        items[x['id']]={**x,'closure':closure}
    exposed={x['family'] for x in items.values() if x['exposure']!='fresh'}
    options={c:{} for c in targets}
    for q,x in items.items():
        if x['family'] in exposed:continue
        for c in targets:
            if x['closure']==down[c]:options[c].setdefault(x['family'],q)
    slots=[(c,k) for c in targets for k in range(2*e+1)] if (2*e+1)*len(targets)<=10000 else None
    common={'scope':'all downward-closed profiles; conjunctive ideal response; common whole-phase mismatch budget; fresh family restriction',
            'needed_per_target':2*e+1,'minimum_if_feasible':len(targets)*(2*e+1),
            'principal_options':options,'closures':{c:sorted(v) for c,v in down.items()}}
    if slots is None:return {**common,'status':'SIZE_LIMIT'}
    # Unit-capacity augmenting paths, iterative to avoid recursion depth.
    match_f={};match_s={}
    for root in slots:
        parent_f={};visited={root};queue=deque([root]);end=None
        while queue and end is None:
            s=queue.popleft()
            for f in sorted(options[s[0]]):
                if f in parent_f:continue
                parent_f[f]=s
                if f not in match_f:end=f;break
                old=match_f[f]
                if old not in visited:visited.add(old);queue.append(old)
        if end is not None:
            f=end
            while f is not None:
                s=parent_f[f];old=match_s.get(s)
                match_s[s]=f;match_f[f]=s;f=old
    if len(match_s)==len(slots):
        assignments=[{'concept':s[0],'slot':s[1],'family':match_s[s],'item':options[s[0]][match_s[s]]} for s in slots]
        return {**common,'status':'MINIMUM_FOUND','items':[a['item'] for a in assignments],'assignments':assignments}
    # Reachable alternating neighborhood of all unmatched slots yields Hall witness.
    reachable_s={s for s in slots if s not in match_s};reachable_f=set();queue=deque(sorted(reachable_s))
    while queue:
        s=queue.popleft()
        for f in sorted(options[s[0]]):
            if f in reachable_f:continue
            reachable_f.add(f)
            if f in match_f and match_f[f] not in reachable_s:
                reachable_s.add(match_f[f]);queue.append(match_f[f])
    assert len(reachable_s)>len(reachable_f)
    return {**common,'status':'NO_FIXED_BATTERY','matched':len(match_s),
            'hall':{'slots':[list(s) for s in sorted(reachable_s)],'families':sorted(reachable_f),'deficit':len(reachable_s)-len(reachable_f)}}


def curriculum(model):
    """Minimum common open-loop lesson sequence in an explicitly idealized teaching law."""
    fields(model,'concepts prerequisites targets teachable profiles','model')
    down=concept_closures(model['concepts'],model['prerequisites']); universe=set(down)
    targets=strings(model['targets'],'targets');require(set(targets)<=universe,'unknown target')
    teachable=model['teachable']
    require(isinstance(teachable,list) and all(identifier(c) and c in universe for c in teachable) and len(set(teachable))==len(teachable),'invalid teaching menu')
    require(isinstance(model['profiles'],list) and model['profiles'],'nonempty compatible profile set required')
    profiles={}
    for x in model['profiles']:
        fields(x,'id mastered','profile')
        require(identifier(x['id']) and x['id'] not in profiles,'invalid or duplicate profile id')
        m=x['mastered'];require(isinstance(m,list) and all(identifier(c) and c in universe for c in m) and len(set(m))==len(m),'invalid mastered set')
        m=set(m);require(all(down[c]<=m for c in m),'profile not downward closed');profiles[x['id']]=m
    common=set.intersection(*profiles.values()); needed=set().union(*(down[c] for c in targets));missing=needed-common
    result={'scope':'fixed common sequence; deterministic single-concept teaching succeeds with prerequisites; idempotent; no forgetting; not a real learning guarantee',
            'initial_common':sorted(common),'required':sorted(needed),'must_teach':sorted(missing),
            'missing_by_profile':{h:sorted(needed-m) for h,m in profiles.items()}}
    blocked=missing-set(teachable)
    if blocked:
        return {**result,'status':'NO_COMMON_SEQUENCE','blocking':[{'concept':c,'profiles':sorted(h for h,m in profiles.items() if c not in m)} for c in sorted(blocked)]}
    known=set(common);plan=[]
    while missing-known:
        ready=[c for c in missing-known if down[c]-{c}<=known]
        assert ready
        c=min(ready,key=model['concepts'].index);plan.append(c);known.add(c)
    assert needed<=known
    return {**result,'status':'MINIMUM_COMMON_SEQUENCE','plan':plan,'length':len(plan)}


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('mode',choices=('adaptive','prerequisite','curriculum'));p.add_argument('input');p.add_argument('--max-states',type=int,default=200000);p.add_argument('--max-depth',type=int)
    args=p.parse_args()
    try:
        if args.input=='-':model=json.load(sys.stdin,object_pairs_hook=unique_pairs)
        else:
            with open(args.input,encoding='utf-8') as f:model=json.load(f,object_pairs_hook=unique_pairs)
        result=adaptive(model,args.max_states,args.max_depth) if args.mode=='adaptive' else prerequisite(model) if args.mode=='prerequisite' else curriculum(model)
        print(json.dumps(result,indent=2,ensure_ascii=False))
    except (InputError,ValueError,TypeError,KeyError,OSError,RecursionError) as exc:
        print(f'Invalid input or unsupported size: {exc}',file=sys.stderr);return 2
    return 0

if __name__=='__main__':raise SystemExit(main())
