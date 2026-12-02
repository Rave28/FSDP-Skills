"""Sound rational interval subdivision for shared polynomial calibration constraints."""
from collections import deque
from fractions import Fraction as F
from itertools import product
from w15_io import cli,keys,arr,obj,q,integer

def mul(a,b):
    p=[x*y for x in a for y in b];return min(p),max(p)
def power(a,k):
    l,u=a
    if k==0:return F(1),F(1)
    v=[l**k,u**k]
    if k%2==0 and l<=0<=u:v.append(F(0))
    return min(v),max(v)
def interval(poly,box):
    l=u=F(0)
    for c,e in poly:
        a=(c,c)
        for v,k in zip(box,e):a=mul(a,power(v,k))
        l+=a[0];u+=a[1]
    return l,u

def solve(d):
    keys(d,['variables','box','observations','target','max_depth'],['max_boxes'])
    names=arr(d['variables']);n=len(names)
    if not 1<=n<=5 or any(type(x) is not str or not x for x in names) or len(set(names))!=n:raise ValueError('variables')
    def bounds(x):
        l,u=map(q,arr(x,2))
        if l>u:raise ValueError('reversed bounds')
        return l,u
    def poly(x):
        terms=arr(x)
        if len(terms)>64:raise ValueError('term cap')
        out={}
        for c,e in (arr(t,2) for t in terms):
            e=tuple(integer(k,0,12) for k in arr(e,n))
            if sum(e)>16:raise ValueError('degree cap')
            out[e]=out.get(e,F(0))+q(c)
        return [(c,e) for e,c in sorted(out.items()) if c]
    box=tuple(bounds(b) for b in arr(d['box'],n));obs=arr(d['observations']);target=poly(d['target']);depth=integer(d['max_depth'],0,24);cap=integer(d.get('max_boxes',10000),1,20000)
    if not 1<=len(obs)<=24:raise ValueError('observation count')
    cs=[]
    for o in obs:
        keys(o,['poly','range']);cs.append((poly(o['poly']),bounds(o['range'])))
    queue=deque([(box,0)]);keep=[];witness={};rejected=0;checked=0
    def sample(b,include_corners=False):
        mid=tuple((l+u)/2 for l,u in b)
        cand=[mid]
        if include_corners:cand+=list(product(*[sorted(set(v)) for v in b]))
        for p in cand:
            pb=[(x,x) for x in p]
            if all(l<=interval(f,pb)[0]<=u for f,(l,u) in cs):
                t=interval(target,pb)[0]
                if 'min' not in witness or t<witness['min'][0]:witness['min']=(t,p)
                if 'max' not in witness or t>witness['max'][0]:witness['max']=(t,p)
    widths=[u-l for l,u in box]
    while queue and checked<cap:
        b,k=queue.popleft();checked+=1
        v=[(interval(f,b),limits) for f,limits in cs]
        if any(a[1]<c[0] or a[0]>c[1] for a,c in v):rejected+=1;continue
        inside=all(c[0]<=a[0]<=a[1]<=c[1] for a,c in v)
        sample(b,inside or k==depth or k==0)
        if inside or k==depth or all(l==u for l,u in b):keep.append((b,'INNER' if inside else 'OUTER'));continue
        i=max(range(n),key=lambda i:(b[i][1]-b[i][0])/widths[i] if widths[i] else F(0));l,u=b[i];m=(l+u)/2
        for pair in [(l,m),(m,u)]:queue.append((b[:i]+(pair,)+b[i+1:],k+1))
    # Unprocessed boxes are kept as outer covers; no inference of feasibility.
    pending=len(queue);keep.extend((b,'UNPROCESSED_OUTER') for b,_ in queue)
    ranges=sorted(interval(target,b) for b,_ in keep);merged=[]
    for l,u in ranges:
        if merged and l<=merged[-1][1]:merged[-1]=(merged[-1][0],max(u,merged[-1][1]))
        else:merged.append((l,u))
    return {'status': 'INFEASIBLE_PROVED' if not keep else 'NONEMPTY_WITNESSED' if witness else 'NONEMPTINESS_UNRESOLVED','target_outer_union':merged,'witnesses':{k:{'value':v,'point':dict(zip(names,p))} for k,(v,p) in witness.items()},'retained':[{'box':b,'kind':kind,'target_outer':interval(target,b)} for b,kind in keep],'checked':checked,'rejected':rejected,'unprocessed':pending,'scope':'exact rational polynomial interval enclosure, shared parameters, inclusive hard bands; outer union not necessarily sharp, no statistical coverage'}

if __name__=='__main__':cli(solve)
