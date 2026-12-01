"""Exact singleton/k-level antichain profile and intersecting edge classification."""
from itertools import combinations
from math import comb

def profile(n,a,k):
    if any(type(t) is not int for t in (n,a,k)) or not (2<=k<=n and 0<=a<=n): raise ValueError('require 2<=k<=n and 0<=a<=n')
    if n>30 or (n-a>=k and comb(n-a,k)>100000): raise ValueError('explicit witness too large; use analytical formula')
    return {'bound':comb(n-a,k),'singletons':list(range(a)),'k_sets':list(combinations(range(a,n),k))}

def intersecting_edges(n,family):
    if type(n) is not int or n<2: raise ValueError('n>=2')
    fs=[]
    for e in family:
        if len(e)!=2 or len(set(e))!=2 or any(type(v) is not int or not 0<=v<n for v in e): raise ValueError('distinct vertices in range')
        fs.append(frozenset(e))
    if len(set(fs))!=len(fs): raise ValueError('duplicate edge')
    B=max(n-1,3) if n>=3 else 1
    for e,f in combinations(fs,2):
        if not e&f: return {'status':'DISJOINT_WITNESS','witness':[sorted(e),sorted(f)]}
    common=set.intersection(set(range(n)),*(set(e) for e in fs))
    if common: return {'status':'STAR_SUBFAMILY','center':min(common),'global_bound':B}
    assert len(fs)==3 and len(set.union(*(set(e) for e in fs)))==3
    return {'status':'TRIANGLE','global_bound':B}

if __name__=='__main__':
    import json
    print(json.dumps({'profile_4_3_3':profile(4,3,3),'profile_8_2_3':profile(8,2,3),'triangle':intersecting_edges(3,[(0,1),(1,2),(0,2)])},indent=2))
