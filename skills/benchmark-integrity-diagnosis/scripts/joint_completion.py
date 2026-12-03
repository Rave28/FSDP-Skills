"""Sharp finite-completion bounds for a fixed weighted benchmark contrast."""
from fractions import Fraction
import json
import sys
from collections import defaultdict


def q(x):
    if type(x) not in (int,str):raise ValueError('use exact integers or rational/decimal strings')
    try:return Fraction(x)
    except (ValueError,ZeroDivisionError) as e:raise ValueError('invalid rational') from e


def analyze(d):
    tasks=d['tasks'];worlds=d['worlds'];offers=d['offered_reads']
    if not 1<=len(tasks)<=64 or not 1<=len(worlds)<=200:raise ValueError('bounded finite table required')
    ids=[t['id'] for t in tasks];wids=[w['id'] for w in worlds]
    if any(not isinstance(x,str) or not x for x in ids+wids) or len(set(ids))!=len(ids) or len(set(wids))!=len(wids):raise ValueError('distinct task/world identifiers required')
    weights={t['id']:q(t['weight']) for t in tasks}
    if any(w<=0 for w in weights.values()):raise ValueError('positive fixed weights required')
    den=sum(weights.values());obs={};missing=set()
    for t in tasks:
        if set(t['observed'])!={'A','B'}:raise ValueError('explicit observed or null per arm required')
        for arm,v in t['observed'].items():
            key=(t['id'],arm)
            if v is None:missing.add(key)
            else:obs[key]=q(v)
    if any(not isinstance(p,list) or len(p)!=2 or tuple(p) not in missing for p in offers) or len(set(map(tuple,offers)))!=len(offers):raise ValueError('offered reads must name distinct missing records')
    vals={};scores={}
    for w in worlds:
        if set(w['outcomes'])!=set(ids):raise ValueError('complete fixed task population required')
        v={}
        for t,ab in w['outcomes'].items():
            if set(ab)!={'A','B'}:raise ValueError('complete arm scores required')
            for arm,x in ab.items():v[(t,arm)]=q(x)
        if any(v[k]!=x for k,x in obs.items()):continue
        vals[w['id']]=v;scores[w['id']]=sum(weights[t]*(v[(t,'B')]-v[(t,'A')]) for t in ids)/den
    if not scores:return {'status':'INCONSISTENT_OBSERVATIONS','compatible_worlds':[]}
    lo=min(scores,key=scores.get);hi=max(scores,key=scores.get);l,h=scores[lo],scores[hi]
    # Independent *task differences*, not independent arms: discard only inter-task coupling.
    ds={t:[v[(t,'B')]-v[(t,'A')] for v in vals.values()] for t in ids}
    cl=sum(weights[t]*min(ds[t]) for t in ids)/den;ch=sum(weights[t]*max(ds[t]) for t in ids)/den
    ranking='B_STRICTLY_BETTER' if l>0 else 'A_STRICTLY_BETTER' if h<0 else 'TIE_IN_ALL_WORLDS' if l==h==0 else 'B_NEVER_WORSE' if l==0 else 'A_NEVER_WORSE' if h==0 else 'RANK_REVERSAL_POSSIBLE'
    reads=[];best=None
    for p in offers:
        buckets=defaultdict(list)
        for w,v in vals.items():buckets[v[tuple(p)]].append(scores[w])
        width=max(max(v)-min(v) for v in buckets.values())
        reads.append({'read':p,'worst_width':str(width),'conditional_bounds':{str(k):[str(min(v)),str(max(v))] for k,v in sorted(buckets.items())}})
        if width<h-l and (best is None or width<best[0]):best=(width,p)
    return {'status':'EXACT_FINITE_COMPLETION_BOUNDS','compatible_worlds':list(vals),'joint_bounds':[str(l),str(h)],'extrema_worlds':[lo,hi],'cartesian_bounds':[str(cl),str(ch)],'ranking':ranking,'reads':reads,'recommended_read':best[1] if best else None}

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
