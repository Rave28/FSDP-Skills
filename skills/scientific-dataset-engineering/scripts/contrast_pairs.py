"""Exact small-menu acquisition design for lineage-disjoint matched contrasts."""
import json
import sys
from itertools import combinations

KINDS=('target_change','nuisance_change')


def analyze(d):
    rows=d['rows']; quotas=d['quotas']
    if len(rows)>12 or set(quotas)!=set(KINDS) or any(type(q) is not int or q<0 for q in quotas.values()):
        raise ValueError('at most 12 rows and nonnegative integer quotas for both contrast kinds required')
    ids=[r['id'] for r in rows]
    if any(not isinstance(x,str) or not x for x in ids) or len(ids)!=len(set(ids)):
        raise ValueError('unique row identifiers required')
    for r in rows:
        if r['kind'] not in ('existing','planned') or any(not isinstance(r[k],str) or not r[k] for k in ('target','nuisance')) or not isinstance(r['groups'],list) or not r['groups'] or any(not isinstance(g,str) or not g for g in r['groups']) or len(set(r['groups']))!=len(r['groups']):
            raise ValueError('categorical design coordinates, lineage groups and acquisition status required')
    pairs={i:[] for i in range(len(rows))};all_pairs=[]
    for i,j in combinations(range(len(rows)),2):
        a,b=rows[i],rows[j]
        k=0 if a['target']!=b['target'] and a['nuisance']==b['nuisance'] else 1 if a['target']==b['target'] and a['nuisance']!=b['nuisance'] else None
        if k is None: continue
        g=set(a['groups'])|set(b['groups'])
        # Other pairs may not reuse any primitive dependency of either endpoint.
        exclude=sum(1<<t for t,r in enumerate(rows) if g.intersection(r['groups']))
        p=(i,j,k,exclude);pairs[i].append(p);all_pairs.append({'rows':[ids[i],ids[j]],'kind':KINDS[k]})
    goals=tuple(quotas[k] for k in KINDS);profiles=set();best=None;nodes=0
    def search(mask,counts,chosen,planned):
        nonlocal nodes,best
        nodes+=1;profiles.add(counts)
        if all(c>=q for c,q in zip(counts,goals)):
            key=(len(planned),len(chosen),tuple(chosen))
            if best is None or key<best[0]:best=(key,tuple(planned))
        if not mask:return
        i=(mask&-mask).bit_length()-1
        search(mask&~(1<<i),counts,chosen,planned)
        for a,b,k,exclude in pairs[i]:
            if not mask&(1<<b):continue
            c=list(counts);c[k]+=1
            new=tuple(t for t in (a,b) if rows[t]['kind']=='planned')
            search(mask&~exclude,tuple(c),chosen+((a,b,k),),planned+new)
    search((1<<len(rows))-1,(0,0),(),())
    common={'coverage_profiles':sorted(map(list,profiles)),'enumerated_nodes':nodes,'candidate_pairs':all_pairs}
    if best is None:return dict(common,status='INFEASIBLE_IN_MODEL')
    key,planned=best
    return dict(common,status='OPTIMAL_IN_MODEL',planned_count=key[0],planned_rows=sorted(ids[i] for i in planned),selected_pairs=[{'rows':[ids[i],ids[j]],'kind':KINDS[k]} for i,j,k in key[2]])

def unique_object(pairs):
    result={}
    for k,v in pairs:
        if k in result:raise ValueError('duplicate JSON key: '+k)
        result[k]=v
    return result


def invalid_constant(value):
    raise ValueError('nonfinite JSON constant: '+value)


def read_model(path):
    with open(path,'rb') as f:data=f.read(4_000_001)
    if len(data)>4_000_000:raise ValueError('input exceeds 4 MB bound')
    return json.loads(data,object_pairs_hook=unique_object,parse_constant=invalid_constant)


if __name__=='__main__':
    try:
        r=analyze(read_model(sys.argv[1]))
        print(json.dumps(r,indent=2,sort_keys=True))
    except (ValueError,KeyError,TypeError,IndexError) as ex:
        print(f'Invalid input: {ex}',file=sys.stderr);sys.exit(2)
