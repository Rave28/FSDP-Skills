"""Exact two-actor finite joint circulation with continuous step collision checks."""
from collections import deque
from itertools import product
from fractions import Fraction as F
from exact_io import arr, keys, integer, cli


def safe_step(p,q,sizes):
    """Interior overlap at common time iff both strict relative-axis bands hold."""
    lo,hi=F(0),F(1)
    for j in range(2):
        a=p[0][j]-p[1][j]
        b=q[0][j]-q[1][j]-a
        if b==0:
            if not -sizes[0]<a<sizes[1]: return True
        else:
            u,v=sorted((F(-sizes[0]-a,b),F(sizes[1]-a,b)))
            lo=max(lo,u);hi=min(hi,v)
            if lo>=hi:return True
    return False


def solve(d):
    keys(d,['size','obstacles','actors'],['horizon','state_limit'])
    W,H=[integer(x,1,12) for x in arr(d['size'],2)]
    def point(p):return tuple(integer(x,0,11) for x in arr(p,2))
    grid=set(product(range(W),range(H)))
    obs=list(map(point,arr(d['obstacles'])))
    if len(set(obs))!=len(obs) or not set(obs)<=grid:raise ValueError('invalid obstacles')
    free=grid-set(obs); names=[]; sizes=[]; starts=[]; goals=[]; allowed=[]
    for a in arr(d['actors'],2):
        keys(a,['id','size','start','goal']);name=a['id']
        if type(name) is not str or not name or len(name)>80 or name in names:raise ValueError('invalid actor id')
        k=integer(a['size'],1,min(W,H));s,g=point(a['start']),point(a['goal'])
        valid={p for p in free if {(p[0]+i,p[1]+j) for i in range(k) for j in range(k)}<=free}
        if s not in valid or g not in valid:raise ValueError('invalid actor endpoint')
        names.append(name);sizes.append(k);starts.append(s);goals.append(g);allowed.append(valid)
    starts,goals=tuple(starts),tuple(goals);sizes=tuple(sizes)
    if not safe_step(starts,starts,sizes) or not safe_step(goals,goals,sizes):raise ValueError('overlapping joint endpoints')
    horizon=integer(d['horizon'],0,1000) if 'horizon' in d else None
    limit=integer(d.get('state_limit',50000),1,50000)
    def neighbors(p,valid):
        x,y=p
        return [z for z in [(x,y),(x-1,y),(x+1,y),(x,y-1),(x,y+1)] if z in valid]
    def distance(s,g,valid):
        dist={s:0};queue=deque([s])
        while queue:
            p=queue.popleft()
            if p==g:return dist[p]
            for v in neighbors(p,valid):
                if v not in dist:dist[v]=dist[p]+1;queue.append(v)
        return None
    D={name:distance(s,g,v) for name,s,g,v in zip(names,starts,goals,allowed)}
    result={'actors':names,'individual_distances':D,'scope':'Two axis-aligned translating square footprints; synchronous unit moves or wait; contact allowed, positive-area overlap forbidden.'}
    if any(v is None for v in D.values()):return dict(result,status='NO_JOINT_PATH',reason='INDIVIDUAL_PATH_ABSENT',layer_sizes=[1])
    pred={starts:None};front=[starts]; layers=[1];depth=0
    while front:
        if goals in front:
            path=[goals]
            while pred[path[-1]] is not None:path.append(pred[path[-1]])
            return dict(result,status='MINIMUM_MAKESPAN',makespan=depth,schedule=path[::-1],layer_sizes=layers,visited=len(pred))
        if horizon is not None and depth>=horizon:
            return dict(result,status='HORIZON_EXHAUSTED',layer_sizes=layers,visited=len(pred))
        nxt=[]
        for p in front:
            for q in product(*(neighbors(u,v) for u,v in zip(p,allowed))):
                if q in pred or not safe_step(p,q,sizes):continue
                if len(pred)>=limit:
                    return dict(result,status='SEARCH_LIMIT',layer_sizes=layers,visited=len(pred))
                pred[q]=p;nxt.append(q)
        front=nxt;depth+=1
        if front:layers.append(len(front))
    return dict(result,status='NO_JOINT_PATH',reason='REACHABLE_COMPONENT_EXHAUSTED',layer_sizes=layers,visited=len(pred))


if __name__=='__main__':cli(solve)
