#!/usr/bin/env python3
"""Finite, explicit rule semantics comparison; not a legal reasoning engine."""
import argparse
import itertools as it
import json
import math
import sys
from pathlib import Path

EFFECTS={'DUTY','FORBIDDEN','PERMITTED','EXEMPT'}
CONFLICTS=[{'DUTY','FORBIDDEN'},{'DUTY','EXEMPT'},{'PERMITTED','FORBIDDEN'}]
MAX_WORLDS=4096
MAX_FIELDS=12
MAX_RULES=100
class ModelError(ValueError): pass

def require(ok,msg):
    if not ok: raise ModelError(msg)

def load_json(raw):
    def unique(pairs):
        d={}
        for k,v in pairs:
            require(k not in d,'duplicate JSON key: '+k); d[k]=v
        return d
    def reject(x): raise ModelError('non-finite JSON value: '+x)
    try: return json.loads(raw,object_pairs_hook=unique,parse_constant=reject)
    except json.JSONDecodeError as e: raise ModelError(str(e)) from e

def keys(obj,req,opt=(),label='object'):
    require(isinstance(obj,dict),label+' must be object')
    require(set(req)<=set(obj)<=set(req)|set(opt),label+' keys invalid')

def scalar(v): return type(v) in (str,int) and (type(v)!=str or bool(v))
def text(v): return type(v)==str and bool(v.strip())
def matches(w,g): return all(w[k] in vals for k,vals in g.items())

def check_guard(g,domains):
    require(isinstance(g,dict) and set(g)<=set(domains),'unknown guard field')
    for f,vals in g.items():
        require(isinstance(vals,list) and vals and all(scalar(v) and v in domains[f] and type(v)==type(domains[f][0]) for v in vals),'guard values outside domain')
        require(len(set(vals))==len(vals),'duplicate guard values')

def compile_model(m):
    keys(m,['domains','atoms','source','target'],['exclude'],'model')
    d=m['domains']; a=m['atoms']
    require(isinstance(d,dict) and 0<len(d)<=MAX_FIELDS and all(text(k) for k in d),'invalid fields or field limit')
    for k,vs in d.items():
        require(isinstance(vs,list) and vs and all(scalar(v) for v in vs),'invalid domain '+k)
        require(len(set(vs))==len(vs) and len({type(v) for v in vs})==1,'duplicate/mixed domain '+k)
    require(math.prod(map(len,d.values()))<=MAX_WORLDS,'enumeration limit exceeded; unresolved')
    require(isinstance(a,list) and a and all(text(x) for x in a) and len(set(a))==len(a),'invalid atoms')
    ex=m.get('exclude',[]); require(isinstance(ex,list),'exclude must be list')
    for g in ex: check_guard(g,d)
    worlds=[dict(zip(d,vs)) for vs in it.product(*d.values())]
    worlds=[w for w in worlds if not any(matches(w,g) for g in ex)]
    require(worlds,'empty admissible world set; no vacuous success')
    sides={}
    for side in ('source','target'):
        rs=m[side]; require(isinstance(rs,list) and len(rs)<=MAX_RULES,'rule list/limit')
        ids={}
        for r in rs:
            keys(r,['id','atom','effect','when','overrides','anchor'],['period'],'rule')
            require(text(r['id']) and r['id'] not in ids and text(r['anchor']),'duplicate/invalid rule id or anchor')
            require(r['atom'] in a and isinstance(r['effect'],str) and r['effect'] in EFFECTS,'unknown atom/effect')
            check_guard(r['when'],d)
            ovs=r['overrides'];require(isinstance(ovs,list) and all(text(x) for x in ovs) and len(set(ovs))==len(ovs),'bad overrides')
            if 'period' in r:
                p=r['period']; keys(p,['clock','start','end'],['published','knowledge_clock'],'period')
                require(p['clock'] in d and type(d[p['clock']][0])==int,'effective clock must be integer field')
                require(type(p['start'])==int and type(p['end'])==int and p['start']<p['end'],'bad half-open interval')
                require(('published' in p)==('knowledge_clock' in p),'publication requires knowledge clock')
                if 'published' in p:
                    require(type(p['published'])==int and p['knowledge_clock'] in d and type(d[p['knowledge_clock']][0])==int,'invalid knowledge clock')
            ids[r['id']]=r
        for r in rs:
            for q in r['overrides']:
                require(q in ids and ids[q]['atom']==r['atom'],'unknown or cross-atom priority')
        reach={}
        def visit(k,path):
            require(k not in path,'priority cycle')
            if k not in reach:
                reach[k]=set()
                # Compute into local set before caching, so active recursion is checked.
                x=set()
                for q in ids[k]['overrides']:
                    x.add(q);x.update(visit(q,path|{k}))
                reach[k]=x
            return reach[k]
        for k in ids: visit(k,set())
        sides[side]=(rs,reach)
    return d,a,worlds,sides

def run(a,side,w):
    rs,reach=side; active=[]; unavailable=set()
    for r in rs:
        if not matches(w,r['when']): continue
        p=r.get('period')
        if p and not p['start']<=w[p['clock']]<p['end']: continue
        active.append(r)
        # Retrospective audit of the complete supplied catalog, NOT a live oracle.
        if p and 'published' in p and w[p['knowledge_clock']]<p['published']:
            unavailable.add(r['atom'])
    dominated=set().union(*(reach[r['id']] for r in active))
    winners=[r for r in active if r['id'] not in dominated]
    norms={}; trace={}
    for atom in a:
        wa=[r for r in winners if r['atom']==atom]; effects={r['effect'] for r in wa}
        if not effects: effects={'UNSPECIFIED'}
        if any(c<=effects for c in CONFLICTS): effects.add('CONFLICT')
        norms[atom]=sorted(effects);trace[atom]=[{'id':r['id'],'anchor':r['anchor']} for r in wa]
    return {'norms':norms,'unavailable_atoms':sorted(unavailable),'maximal_rules':trace}

def signature(result):
    return (tuple((k,tuple(v)) for k,v in result['norms'].items()),tuple(result['unavailable_atoms']))

def check_partial(p,d):
    require(isinstance(p,dict) and set(p)<=set(d),'unknown fact field')
    for k,v in p.items(): require(scalar(v) and type(v)==type(d[k][0]) and v in d[k],'fact outside domain')

def evaluate(m,side,w):
    d,a,worlds,sides=compile_model(m);require(side in sides,'unknown side');check_partial(w,d)
    require(set(w)==set(d) and w in worlds,'complete admissible world required')
    return run(a,sides[side],w)

def project(m,side,partial):
    d,a,worlds,sides=compile_model(m);require(side in sides,'unknown side');check_partial(partial,d)
    result={};count=0
    for w in worlds:
        if not all(w[k]==v for k,v in partial.items()): continue
        count+=1;r=run(a,sides[side],w);result.setdefault(signature(r),{'witness':w,'outcome':r})
    require(count,'no compatible worlds')
    determination='DETERMINED_IN_MODEL' if len(result)==1 else 'AMBIGUOUS_IN_MODEL'
    blocked=any(x['outcome']['unavailable_atoms'] for x in result.values())
    return {'worlds':count,'joint_outcomes':list(result.values()),'determination':determination,'status':'BLOCKED_UNAVAILABLE_RULE_IN_COMPATIBLE_WORLD' if blocked else determination}

def choose_hit(masks,fields):
    for k in range(len(fields)+1):
        for ix in it.combinations(range(len(fields)),k):
            mask=sum(1<<i for i in ix)
            if all(mask&v for v in masks): return [fields[i] for i in ix]
    return None

def diffmask(a,b,fields): return sum(1<<i for i,f in enumerate(fields) if a[f]!=b[f])

def validate_rows(rows,fields):
    require(rows and len(rows)<=MAX_WORLDS,'empty/large row family')
    require(isinstance(fields,list) and len(fields)<=MAX_FIELDS and len(set(fields))==len(fields),'invalid field catalog')
    require(all(set(fields)<=set(w) for w,_ in rows),'unknown field in catalog')

def minimum_fields(rows,fields):
    """Exact minimum fixed field set distinguishing unequal declared outputs."""
    validate_rows(rows,fields); masks={}
    for (w,r),(v,s) in it.combinations(rows,2):
        if r==s: continue
        b=diffmask(w,v,fields)
        if not b: return {'status':'IMPOSSIBLE_IN_CATALOG','collision':[w,v]}
        masks.setdefault(b,[w,v])
    chosen=choose_hit(masks,fields)
    # Deletion witnesses for every selected coordinate, plus cardinality from full enumeration.
    cert={}
    for f in chosen:
        rest=sum(1<<fields.index(x) for x in chosen if x!=f)
        cert[f]=next(pair for b,pair in masks.items() if not rest&b)
    return {'status':'MINIMUM_IN_CATALOG','fields':chosen,'distinct_pair_masks':len(masks),'deletion_witnesses':cert}

def minimal_certificate(rows,w,fields):
    """Smallest facts of this witness forcing True for all compatible rows."""
    validate_rows(rows,fields); require(any(v==w and r is True for v,r in rows),'witness is not positive')
    require(all(type(r)==bool for _,r in rows),'certificate labels must be boolean')
    masks={}
    for v,r in rows:
        if r: continue
        b=diffmask(w,v,fields)
        if not b: return {'status':'IMPOSSIBLE_IN_CATALOG','collision':[w,v]}
        masks.setdefault(b,v)
    chosen=choose_hit(masks,fields); cert={}
    for f in chosen:
        rest=sum(1<<fields.index(x) for x in chosen if x!=f)
        cert[f]=next(v for b,v in masks.items() if not rest&b)
    return {'status':'MINIMUM_IN_CATALOG','fields':chosen,'facts':{f:w[f] for f in chosen},'deletion_witnesses':cert}

def audit(m):
    d,a,worlds,sides=compile_model(m); fs=[]; gs=[]; rows=[]; first=None; diff={k:0 for k in a}; availability=0
    for w in worlds:
        f=run(a,sides['source'],w);g=run(a,sides['target'],w); sf=signature(f);sg=signature(g);fs.append(sf);gs.append(sg);bad=sf!=sg;rows.append((w,bad))
        for k in a: diff[k]+=f['norms'][k]!=g['norms'][k]
        availability+=f['unavailable_atoms']!=g['unavailable_atoms']
        if bad and first is None: first={'world':w,'source':f,'target':g}
    if first: first['minimum_mismatch_facts']=minimal_certificate(rows,first['world'],list(d))
    marginals_equal=all({x[0][i][1] for x in fs}=={x[0][i][1] for x in gs} for i in range(len(a)))
    return {'status':'MATERIAL_DELTA_IN_MODEL' if first else 'EQUIVALENT_IN_DECLARED_MODEL','worlds':len(worlds),'mismatch_worlds':sum(r for _,r in rows),'norm_mismatches_by_atom':diff,'availability_mismatches':availability,'norm_marginals_equal':marginals_equal,'joint_sets_equal':set(fs)==set(gs),'first_mismatch':first}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('mode',choices=['audit','project','fields']);p.add_argument('input',type=Path);p.add_argument('--side',choices=['source','target'],default='source');p.add_argument('--facts',default='{}');p.add_argument('--fields',nargs='*');args=p.parse_args()
    try:
        m=load_json(args.input.read_text());d,a,ws,sides=compile_model(m)
        facts=load_json(args.facts);check_partial(facts,d)
        if args.mode=='audit': out=audit(m)
        elif args.mode=='project': out=project(m,args.side,facts)
        else:
            rows=[(w,signature(run(a,sides[args.side],w))) for w in ws if all(w[k]==v for k,v in facts.items())]
            out=minimum_fields(rows,list(d) if args.fields is None else args.fields)
        print(json.dumps(out,indent=2,sort_keys=True))
    except (ModelError,TypeError,KeyError,IndexError,OSError) as e:
        print(json.dumps({'status':'UNRESOLVED_INVALID_OR_LIMIT','reason':str(e)}),file=sys.stderr);return 2
    return 0
if __name__=='__main__': sys.exit(main())
