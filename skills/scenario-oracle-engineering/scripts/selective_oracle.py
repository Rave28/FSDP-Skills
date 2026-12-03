"""Optimal selective decision oracle over a complete finite joint-outcome table."""
import itertools
import json
import sys
from collections import defaultdict


def analyze(d):
    checks=d['checks'];worlds=d['worlds'];quotas=d['quotas']
    if not 0<=len(checks)<=14 or not 1<=len(worlds)<=128 or any(not isinstance(c,str) or not c for c in checks) or len(set(checks))!=len(checks):
        raise ValueError('at most 14 distinct named checks and 1..128 worlds')
    ids=[w['id'] for w in worlds];labels={w['label'] for w in worlds}
    if any(not isinstance(x,str) or not x for x in ids) or len(set(ids))!=len(ids) or any(not isinstance(x,str) or not x for x in labels):
        raise ValueError('unique worlds and nonempty target labels required')
    if set(quotas)!=labels or any(type(q) is not int or q<0 for q in quotas.values()):
        raise ValueError('nonnegative integer quota for each target label required')
    for w in worlds:
        if type(w['weight']) is not int or w['weight']<=0 or set(w['outcomes'])!=set(checks) or any(not isinstance(o,str) for o in w['outcomes'].values()):
            raise ValueError('positive finite-cohort weight and complete categorical outcomes required')
    def assess(sel):
        buckets=defaultdict(list)
        for w in worlds:buckets[tuple(w['outcomes'][c] for c in sel)].append(w)
        count=dict.fromkeys(sorted(labels),0);dec=[];amb=[]
        for pattern,ws in sorted(buckets.items()):
            a=ws[0];b=next((w for w in ws if w['label']!=a['label']),None)
            if b is None:
                count[a['label']]+=sum(w['weight'] for w in ws);dec.append({'pattern':list(pattern),'label':a['label']})
            else:amb.append({'pattern':list(pattern),'worlds':[a['id'],b['id']],'labels':[a['label'],b['label']]})
        return {'selected':list(sel),'certified_weight':count,'decoder':dec,'ambiguities':amb,'unlisted_pattern_action':'ABSTAIN'}
    full=assess(checks)
    def meets(r):return all(r['certified_weight'][k]>=q for k,q in quotas.items())
    if not meets(full):return dict(full,status='UNATTAINABLE_QUOTAS',checked_subsets=1)
    tested=0
    for k in range(len(checks)+1):
        for sel in itertools.combinations(checks,k):
            tested+=1;r=assess(sel)
            if meets(r):return dict(r,status='OPTIMAL_IN_MODEL',checked_subsets=tested)
    raise AssertionError('full menu meets quotas')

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
