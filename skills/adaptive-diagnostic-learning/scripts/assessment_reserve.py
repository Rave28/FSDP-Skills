#!/usr/bin/env python3
"""Plan nonteaching diagnosis while reserving independent assessment opportunities."""
import json,sys
from functools import lru_cache
from pathlib import Path


def need(ok,message):
    if not ok:raise ValueError(message)


def keys(x,required,optional=()):
    need(isinstance(x,dict) and set(required)<=set(x)<=set(required)|set(optional),'invalid fields')


def name(s):
    need(isinstance(s,str) and 0<len(s)<=256 and s.strip()==s,'invalid identifier');return s


def names(xs,maximum=32,minimum=0):
    need(isinstance(xs,list) and minimum<=len(xs)<=maximum,'invalid list size')
    out=[name(s) for s in xs];need(len(set(out))==len(out),'duplicate identifier');return frozenset(out)


def integer(n,lo,hi):
    need(type(n) is int and lo<=n<=hi,'invalid integer');return n


def index(rows,required,maximum):
    need(isinstance(rows,list) and len(rows)<=maximum,'invalid row count');out={}
    for r in rows:
        keys(r,required);i=name(r['id']);need(i not in out,'duplicate row');out[i]=r
    return out


class SearchLimit(Exception):pass


def solve(d):
    keys(d,('target','rubric_revision','history_complete','families','initial_exposed','initial','states','horizon','pair_mode','probes','lessons'),('max_states',))
    name(d['target']);name(d['rubric_revision']);need(type(d['history_complete']) is bool,'invalid history declaration')
    families=names(d['families'],24,2);exposed=names(d['initial_exposed'],24);need(exposed<=families,'unknown exposure')
    H=integer(d['horizon'],0,8);limit=integer(d.get('max_states',20000),1,100000);mode=d['pair_mode'];need(mode in ('fixed','adaptive'),'invalid pair mode')
    ls=index(d['lessons'],('id','exposes','pairs'),16);need(bool(ls),'no lesson menu');lessons={};all_pairs=set()
    for i,r in sorted(ls.items()):
        exp=names(r['exposes'],24);need(exp<=families,'unknown lesson exposure');pairs=r['pairs'];need(isinstance(pairs,list) and len(pairs)<=256,'invalid pair list')
        pp=[]
        for p in pairs:
            need(len(names(p,2,2))==2 and set(p)<=families,'invalid assessment pair');pp.append(tuple(p))
        need(len(pp)==len(set(pp)),'duplicate pair');lessons[i]=(exp,tuple(sorted(pp)));all_pairs.update(pp)
    raw=d['states'];need(isinstance(raw,dict) and 1<=len(raw)<=16,'invalid state model');states={}
    for k,v in raw.items():
        a=names(v,16);need(a<=ls.keys(),'unknown acceptable lesson');states[name(k)]=a
    initial=names(d['initial'],16,1);need(initial<=states.keys(),'unknown initial state')
    ps=index(d['probes'],('id','family','exposes','outcomes'),16);probes={}
    for i,r in sorted(ps.items()):
        f=name(r['family']);e=names(r['exposes'],24)|{f};need(e<=families,'unknown probe exposure')
        o=r['outcomes'];need(isinstance(o,dict) and bool(o) and set(o)<=states.keys(),'invalid probe applicability')
        probes[i]=(f,e,{k:names(v,32,1) for k,v in o.items()})
    result={'target':d['target'],'rubric_revision':d['rubric_revision'],'pair_mode':mode,'scope':'Declared static diagnostic hypotheses and planned assessment opportunities only; no learner-state inference, grading, actual delay, instruction effect, mastery or delivery authority. Pair eligibility, resources, rubric/family identity and exposure completeness must be reviewed independently.'}
    if not d['history_complete']:return dict(result,status='UNRESOLVED_EXPOSURE_HISTORY')
    evaluations=0
    @lru_cache(None)
    def dp(b,u,h,fixed):
        nonlocal evaluations
        evaluations+=1
        if evaluations>limit:raise SearchLimit
        common=set.intersection(*(set(states[s]) for s in b))
        for l in sorted(common):
            extra,pairs=lessons[l]
            for p in pairs:
                if (fixed is None or p==fixed) and not set(p)&(u|extra):
                    return (0,{'lesson':l,'pair':list(p),'compatible_states':sorted(b),'exposed_after_lesson':sorted(u|extra)})
        if h==0:return None
        best=None
        for i,(family,extra,outcomes) in probes.items():
            if family in u or not b<=outcomes.keys():continue
            responses={}
            for s in b:
                for o in outcomes[s]:responses.setdefault(o,set()).add(s)
            new=u|extra;branches={};worst=0
            for o,ss in sorted(responses.items()):
                child=dp(frozenset(ss),new,h-1,fixed)
                if child is None:break
                worst=max(worst,child[0]);branches[o]=child[1]
            else:
                candidate=(1+worst,{'probe':i,'compatible_states':sorted(b),'exposed_after_probe':sorted(new),'branches':branches})
                if best is None or candidate[0]<best[0]:best=candidate
                if best[0]==1:break
        return best
    try:
        best=None;chosen=None
        for pair in sorted(all_pairs) if mode=='fixed' else [None]:
            v=dp(initial,exposed,H,pair)
            if v is not None and (best is None or v[0]<best[0]):best=v;chosen=pair
            if best is not None and best[0]==0:break
    except SearchLimit:return dict(result,status='SEARCH_LIMIT',states_evaluated=evaluations-1)
    if best is None:return dict(result,status='NO_POLICY_WITHIN_HORIZON',horizon=H,states_evaluated=evaluations)
    return dict(result,status='CONDITIONAL_POLICY',worst_probes=best[0],policy=best[1],fixed_pair=list(chosen) if chosen else None,states_evaluated=evaluations)


def unique_pairs(pairs):
    out={}
    for k,v in pairs:need(k not in out,'duplicate JSON key');out[k]=v
    return out


def main():
    try:
        need(len(sys.argv)==2,'usage: assessment_reserve.py INPUT.json');p=Path(sys.argv[1]);need(p.stat().st_size<=2_000_000,'input too large');d=json.loads(p.read_text(),object_pairs_hook=unique_pairs);print(json.dumps(solve(d),indent=2,ensure_ascii=False));return 0
    except (ValueError,TypeError,KeyError,OSError,RecursionError) as e:print(json.dumps({'status':'INVALID_INPUT','reason':str(e)}));return 2
if __name__=='__main__':sys.exit(main())
