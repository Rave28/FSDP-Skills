#!/usr/bin/env python3
"""Finite, fixed-phase teaching decision and transfer-battery design.
No inference about actual minds; the results are conditional on supplied models.
"""
import argparse
from fractions import Fraction
from itertools import combinations
import json
import sys


class InputError(ValueError):
    pass


def require(ok, message):
    if not ok:
        raise InputError(message)


def fields(obj, names, where):
    require(isinstance(obj, dict) and set(obj) == set(names.split()),
            f'{where}: expected exactly {names}')


def identifier(v):
    return isinstance(v, str) and bool(v.strip()) and v == v.strip()


def strings(v, where):
    require(isinstance(v, list) and v and all(map(identifier, v)),
            f'{where}: nonempty list of strings required')
    require(len(set(v)) == len(v), f'{where}: duplicate string')
    return v


def nonnegative(v, where):
    require(type(v) is int or identifier(v), f'{where}: use integer or exact rational string')
    try:
        f = Fraction(v)
    except (ValueError, ZeroDivisionError, OverflowError) as e:
        raise InputError(f'{where}: invalid rational') from e
    require(f >= 0, f'{where}: negative value')
    return f


def prepare(m, mode):
    fields(m, 'phase items actions hypotheses attempts', 'model')
    require(identifier(m['phase']), 'invalid phase')
    actions = [] if mode == 'transfer' and m['actions'] == [] else strings(m['actions'], 'actions')
    require(isinstance(m['items'], list) and m['items'], 'items must be nonempty list')
    items = {}
    for q in m['items']:
        fields(q, 'id family alphabet exposure cost', 'item')
        require(identifier(q['id']) and identifier(q['family']), 'invalid item/family id')
        require(q['id'] not in items, 'duplicate item id')
        alphabet = strings(q['alphabet'], q['id'])
        require(q['exposure'] in ('fresh','taught','unknown'), 'invalid exposure')
        items[q['id']] = {**q, 'alphabet':alphabet, 'cost':nonnegative(q['cost'], 'cost')}
    require(isinstance(m['hypotheses'], list) and m['hypotheses'], 'hypotheses must be nonempty list')
    models = {}
    for h in m['hypotheses']:
        fields(h, 'id target budget responses loss', 'hypothesis')
        require(identifier(h['id']) and identifier(h['target']), 'invalid hypothesis/target')
        require(h['id'] not in models, 'duplicate hypothesis id')
        require(type(h['budget']) is int and h['budget'] >= 0, 'budget must be nonnegative integer')
        require(isinstance(h['responses'],dict) and set(h['responses'])==set(items),'response table must cover exactly items')
        require(isinstance(h['loss'],dict) and set(h['loss'])==set(actions),'loss table must cover exactly actions')
        resp = {}
        for q, v in h['responses'].items():
            resp[q] = set(strings(v, 'allowed responses'))
            require(resp[q] <= set(items[q]['alphabet']), 'response outside alphabet')
        losses = {a:nonnegative(h['loss'][a], 'loss') for a in actions}
        models[h['id']] = {**h, 'responses':resp, 'loss':losses,
                          'regret':{a:v-min(losses.values()) for a,v in losses.items()}}
    require(isinstance(m['attempts'],list),'attempts must be list')
    seen = set(); exposed = {q['family'] for q in items.values() if q['exposure']!='fresh'}
    remaining = {h:x['budget'] for h,x in models.items()}
    for a in m['attempts']:
        fields(a, 'item phase response', 'attempt')
        require(a['phase']==m['phase'], 'attempt phase mismatch; do not reuse old learner state')
        q = a['item']
        require(identifier(q) and q in items, 'unknown attempt item')
        require(q not in seen, 'duplicate attempt')
        require(items[q]['exposure']=='fresh' and items[q]['family'] not in exposed,
                'attempt must have been fresh at presentation; use new phase after teaching')
        require(a['response'] in items[q]['alphabet'], 'uncoded response; revise rubric/model, do not guess')
        seen.add(q); exposed.add(items[q]['family'])
        for h in remaining:
            remaining[h] -= int(a['response'] not in models[h]['responses'][q])
    eligible = [q for q,x in items.items() if x['exposure']=='fresh' and x['family'] not in exposed]
    return actions, items, models, {h:k for h,k in remaining.items() if k>=0}, eligible


def best_action(actions, models, remaining):
    values = {a:max(models[h]['regret'][a] for h in remaining) for a in actions}
    v = min(values.values())
    return v, [a for a in actions if values[a]==v]


def probe(actions, items, models, rem, eligible):
    base, aa = best_action(actions, models, rem)
    baseline = {'question':None, 'actions':aa, 'regret':str(base), 'total':str(base)}
    best = baseline; best_value=base; candidates=[]
    for q in eligible:
        branches={}; worst=Fraction(0)
        for o in items[q]['alphabet']:
            rr={h:k-int(o not in models[h]['responses'][q]) for h,k in rem.items()}
            rr={h:k for h,k in rr.items() if k>=0}
            if not rr:
                continue
            v, aa=best_action(actions,models,rr);worst=max(worst,v)
            branches[o]={'remaining':rr,'actions':aa,'regret':str(v)}
        total=items[q]['cost']+worst
        row={'question':q,'cost':str(items[q]['cost']),'regret':str(worst),'total':str(total),'branches':branches}
        candidates.append(row)
        if total<best_value:
            best,best_value=row,total
    return {'status':'CONDITIONAL_PLAN','baseline':baseline,'best':best,'candidates':candidates}


def pair_rows(models, rem, eligible):
    rows=[]
    for a,b in combinations(rem,2):
        if models[a]['target']==models[b]['target']:
            continue
        clash={q for q in eligible if models[a]['responses'][q].isdisjoint(models[b]['responses'][q])}
        rows.append((a,b,rem[a]+rem[b]+1,clash))
    return rows


def overlap_witness(models, rem, eligible, a,b):
    # Exact collision under the product-response model when clashes <= budgets.
    r={}; k=rem[a]
    for q in eligible:
        A=models[a]['responses'][q];B=models[b]['responses'][q]
        if A&B:r[q]=min(A&B)
        elif k>0:r[q]=min(B);k-=1
        else:r[q]=min(A)
    assert all(sum(o not in models[h]['responses'][q] for q,o in r.items())<=rem[h] for h in (a,b))
    return {'pair':[a,b],'responses':r}


def transfer(items, models, rem, eligible, max_subsets):
    pairs=pair_rows(models,rem,eligible)
    summary=[{'pair':[a,b],'needed':n,'offered_disjoint':sorted(ds)} for a,b,n,ds in pairs]
    if not pairs:return {'status':'TARGET_ALREADY_FIXED','items':[],'pair_requirements':summary}
    for a,b,n,ds in pairs:
        if len(ds)<n:
            return {'status':'INSUFFICIENT_OFFERED_ITEMS','pair_requirements':summary,
                    'witness':overlap_witness(models,rem,eligible,a,b)}
    checked=0
    # At most one item per answer-equivalent family, even if supplied fresh.
    for size in range(1,len(eligible)+1):
        for qs in combinations(eligible,size):
            if checked>=max_subsets:return {'status':'SEARCH_LIMIT','checked':checked,'pair_requirements':summary}
            checked+=1
            if len({items[q]['family'] for q in qs})<size:continue
            s=set(qs)
            if all(len(s&ds)>=n for a,b,n,ds in pairs):
                return {'status':'MINIMUM_FOUND','items':list(qs),'checked':checked,'pair_requirements':summary}
    return {'status':'NO_ADMISSIBLE_SUITE','checked':checked,'pair_requirements':summary}


def solve(m,mode,max_subsets=100000):
    require(mode in ('probe','transfer'),'invalid mode')
    require(type(max_subsets) is int and max_subsets>=0,'invalid subset limit')
    actions,items,models,rem,eligible=prepare(m,mode)
    common={'phase':m['phase'],'remaining':rem,'eligible':eligible,'scope':'fixed-phase finite product-response model; not empirical learner diagnosis'}
    if not rem:return {**common,'status':'MODEL_CONFLICT'}
    result=probe(actions,items,models,rem,eligible) if mode=='probe' else transfer(items,models,rem,eligible,max_subsets)
    return {**common,**result}


def unique_pairs(pairs):
    d={}
    for k,v in pairs:
        require(k not in d, f'duplicate JSON key: {k}')
        d[k]=v
    return d


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('mode',choices=('probe','transfer'));p.add_argument('input')
    p.add_argument('--max-subsets',type=int,default=100000);args=p.parse_args()
    try:
        if args.input=='-':m=json.load(sys.stdin,object_pairs_hook=unique_pairs)
        else:
            with open(args.input,encoding='utf-8') as f:m=json.load(f,object_pairs_hook=unique_pairs)
        result=solve(m,args.mode,args.max_subsets)
        print(json.dumps(result,indent=2,ensure_ascii=False))
    except (InputError,ValueError,TypeError,KeyError,OSError) as e:
        print(f'Invalid input: {e}',file=sys.stderr);return 2
    return 0

if __name__=='__main__':raise SystemExit(main())
