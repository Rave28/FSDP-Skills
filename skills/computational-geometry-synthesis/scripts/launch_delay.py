"""Project exact two-body continuous collisions onto a bounded launch delay."""
from exact import F, q, arr, need, main
from geometry import polygon, point, add, sub, mul, hull, edges, cross


def clip(vertices, c, d, t):
    """Intersect a convex (possibly zero-dimensional) hull with c+d*x+t*y>=0."""
    if not vertices:
        return []
    def value(p):
        return c+d*p[0]+t*p[1]
    out=[p for p in vertices if value(p)>=0]
    for a,b in edges(vertices):
        u,v=value(a),value(b)
        if u*v<0:
            out.append(add(a,mul(u/(u-v),sub(b,a))))
    return hull(out)


def parse_path(raw):
    path=[]
    for node in arr(raw,2,7,'path knots'):
        t,p=arr(node,2,2,'knot')
        path.append((q(t),point(p)))
    need(path[0][0]==0 and all(a[0]<b[0] for a,b in zip(path,path[1:])),
         'path must begin at zero with strictly increasing times')
    return path


def phases(path, delayed):
    # Position = intercept + velocity*(t-delay) for delayed body.
    # The phase interval is local path time; None denotes an unbounded end.
    zero=(F(0),F(0))
    out=[]
    if delayed:
        out.append((None,F(0),path[0][1],zero))
    for (a,p),(b,r) in zip(path,path[1:]):
        v=mul(1/(b-a),sub(r,p))
        out.append((a,b,sub(p,mul(a,v)),v))
    out.append((path[-1][0],None,path[-1][1],zero))
    return out


def phase_clip(poly, phase, delayed):
    lo,hi,_,_=phase
    shift=int(delayed)
    if lo is not None:
        poly=clip(poly,-lo,-shift,1)
    if hi is not None:
        poly=clip(poly,hi,shift,-1)
    return poly


def solve(data):
    need(type(data) is dict and set(data)=={'body_a','body_b','path_a','path_b','delay'},
         'expected body_a, body_b, path_a, path_b, delay only')
    a,b=polygon(data['body_a']),polygon(data['body_b'])
    pa,pb=parse_path(data['path_a']),parse_path(data['path_b'])
    lo,hi=map(q,arr(data['delay'],2,2,'delay bounds'))
    need(0<=lo<=hi,'require nonnegative ordered delay bounds')
    T=max(pa[-1][0],hi+pb[-1][0])
    box=hull([(lo,F(0)),(hi,F(0)),(hi,T),(lo,T)])
    cspace=hull([sub(y,x) for x in a for y in b])
    projections=[]
    for i,A in enumerate(phases(pa,False)):
        for j,B in enumerate(phases(pb,True)):
            p=phase_clip(phase_clip(box,A,False),B,True)
            rel=sub(A[2],B[2]); velocity=sub(A[3],B[3]); delay_velocity=B[3]
            for u,v in edges(cspace):
                e=sub(v,u)
                p=clip(p,cross(e,sub(rel,u)),cross(e,delay_velocity),cross(e,velocity))
                if not p: break
            if p:
                low=min(p); high=max(p)
                projections.append({'phases':[i,j],'interval':[low[0],high[0]],
                    'endpoint_witnesses':[{'delay':z[0],'time':z[1]} for z in (low,high)]})
    forbidden=[]
    for u,v in sorted(z['interval'] for z in projections):
        if forbidden and u<=forbidden[-1][1]:
            forbidden[-1][1]=max(v,forbidden[-1][1])
        else: forbidden.append([u,v])
    safe=[]; cursor=lo; left_closed=True
    def add_gap(l,r,lc,rc):
        if l<r or (l==r and lc and rc):
            safe.append({'interval':[l,r],'closed':[lc,rc],'witness':(l+r)/2})
    for u,v in forbidden:
        add_gap(cursor,u,left_closed,False)
        cursor=v; left_closed=False
    add_gap(cursor,hi,left_closed,True)
    return {'status':'SAFE_DELAY_SET' if safe else 'NO_SAFE_DELAY','time_window':[F(0),T],
            'forbidden':forbidden,'safe':safe,'phase_projections':projections,
            'scope':'Closed contact forbidden; fixed convex hulls, piecewise-linear translations, occupied waiting endpoints.'}


if __name__=='__main__': main(solve)
