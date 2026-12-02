"""Exact convex-hull geometry and continuous translation collision certificates."""
from exact import F,q,need,arr,main

def point(x): return tuple(q(v) for v in arr(x,2,2,'point'))
def sub(a,b): return (a[0]-b[0],a[1]-b[1])
def add(a,b): return (a[0]+b[0],a[1]+b[1])
def mul(t,a): return (t*a[0],t*a[1])
def cross(a,b): return a[0]*b[1]-a[1]*b[0]
def dot(a,b): return a[0]*b[0]+a[1]*b[1]
def orient(a,b,c): return cross(sub(b,a),sub(c,a))
def edges(p): return list(zip(p,p[1:]+p[:1]))
def hull(pts):
    pts=sorted(set(pts))
    if len(pts)<=1: return pts
    def half(seq):
        h=[]
        for p in seq:
            while len(h)>=2 and orient(h[-2],h[-1],p)<=0: h.pop()
            h.append(p)
        return h
    return half(pts)[:-1]+half(reversed(pts))[:-1]
def polygon(x):
    p=hull([point(z) for z in arr(x,3,40,'convex vertices')]); need(len(p)>=3,'degenerate convex body'); return p

def inside(p,x): return all(orient(a,b,x)>=0 for a,b in edges(p))
def intersection(a,b,c,d):
    r,s=sub(b,a),sub(d,c); k=cross(r,s)
    if k==0: return None # coincident-edge endpoint contacts handled by containment
    t=cross(sub(c,a),s)/k; u=cross(sub(c,a),r)/k
    return add(a,mul(t,r)) if 0<=t<=1 and 0<=u<=1 else None

def overlap(p,r):
    pts=[x for x in p if inside(r,x)]+[x for x in r if inside(p,x)]
    for a,b in edges(p):
        for c,d in edges(r):
            z=intersection(a,b,c,d)
            if z is not None: pts.append(z)
    h=hull(pts)
    area=sum((cross(a,b) for a,b in edges(h)),F(0))/2 if len(h)>=3 else F(0)
    sep=None
    if not h:
        for a,b in edges(p)+edges(r):
            dx,dy=sub(b,a); n=(-dy,dx); pp=[dot(n,x) for x in p]; rr=[dot(n,x) for x in r]
            if max(pp)<min(rr): sep={'normal':n,'left_max':max(pp),'right_min':min(rr)}; break
            if max(rr)<min(pp): sep={'normal':mul(-1,n),'left_max':-min(pp),'right_min':-max(rr)}; break
        assert sep is not None
    return {'contact_dimension':min(len(h)-1,2),'area':area,'vertices':h,'separation':sep}

def translate(body,obstacle,start,end):
    # C-obstacle is convex hull of all obstacle vertex minus body vertex sums.
    c=hull([sub(o,b) for o in obstacle for b in body]); v=sub(end,start)
    lo,hi=F(0),F(1)
    for a,b in edges(c):
        k=orient(a,b,start); m=cross(sub(b,a),v)
        if m==0:
            if k<0: return {'collision_interval':None,'configuration_obstacle':c,'separating_halfspace':{'edge':[a,b],'value':k}}
        elif m>0: lo=max(lo,-k/m)
        else: hi=min(hi,-k/m)
    if lo>hi:return {'collision_interval':None,'configuration_obstacle':c,'incompatible_time_bounds':[lo,hi]}
    p=add(start,mul(lo,v)); moved=[add(x,p) for x in body]; hit=overlap(moved,obstacle)
    assert hit['vertices']
    return {'collision_interval':[lo,hi],'configuration_obstacle':c,'first_anchor':p,'first_contact':hit,'endpoints_clear':[not inside(c,start),not inside(c,end)]}

def solve(d):
    mode=d['mode']
    if mode=='intersection': return overlap(polygon(d['a']),polygon(d['b']))
    if mode=='translation': return translate(polygon(d['body']),polygon(d['obstacle']),point(d['start']),point(d['end']))
    raise ValueError('unknown mode')
if __name__=='__main__': main(solve)
