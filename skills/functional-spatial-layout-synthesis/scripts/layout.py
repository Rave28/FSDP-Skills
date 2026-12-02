"""Finite offered rectangular layouts with explicit ports and square-footprint paths."""
from collections import deque
from math import prod
from exact_io import arr,keys,integer,obj,q,cli

def run(d):
    keys(d,['size','obstacles','fixed_ports','objects','routes'],['footprint'])
    W,H=[integer(x,1,16) for x in arr(d['size'],2)];k=integer(d.get('footprint',1),1,min(W,H))
    def pt(x):return tuple(integer(v,-16,32) for v in arr(x,2))
    grid={(x,y) for x in range(W) for y in range(H)};obs=[pt(t) for t in arr(d['obstacles'])]
    if len(set(obs))!=len(obs) or not set(obs)<=grid:raise ValueError('invalid obstacle cells')
    obs=set(obs)
    def footprint(p):return {(p[0]+a,p[1]+b) for a in range(k) for b in range(k)}
    fixed={a:pt(b) for a,b in obj(d['fixed_ports']).items()}
    if any(not a or len(a)>80 or not footprint(b)<=grid-obs for a,b in fixed.items()):raise ValueError('invalid fixed port')
    items=arr(d['objects']);integer(len(items),0,8);names=set(fixed);groups=[];itemnames=[]
    for item in items:
        keys(item,['name','placements']);n=item['name']
        if type(n)!=str or not n or len(n)>80 or n in names:raise ValueError('invalid or repeated object name')
        names.add(n);itemnames.append(n);group=[];seen=set()
        for p in arr(item['placements']):
            keys(p,['origin','size','port']);x,y=pt(p['origin']);w,h=[integer(v,1,16) for v in arr(p['size'],2)];port=pt(p['port']);sig=(x,y,w,h,port)
            if sig in seen:raise ValueError('duplicate offered placement')
            seen.add(sig)
            cells={(x+i,y+j) for i in range(w) for j in range(h)};fp=footprint(port)
            if not cells<=grid or not fp<=grid or cells&fp or not any((u+dx,v+dy) in cells for u,v in fp for dx,dy in [(1,0),(-1,0),(0,1),(0,-1)]):raise ValueError('placement/port outside grid, overlapping, or not edge-adjacent')
            group.append((p,cells,port))
        integer(len(group),1,256);groups.append(group)
    if prod(map(len,groups))>20000:raise ValueError('offered placement product exceeds cap')
    routes=[]
    for row in arr(d['routes']):
        a,b,w=arr(row,3);w=q(w)
        if a not in names or b not in names or w<0:raise ValueError('invalid route')
        routes.append((a,b,w))
    integer(len(routes),1,32)
    # All specified routes are hard reachability obligations even at weight zero.
    best=None;feasible=0;nonoverlap=0;complete=0;pruned=0
    def evaluate(occupied,ports,selected):
        nonlocal best,feasible,nonoverlap,complete
        complete+=1;nonoverlap+=1
        free=grid-occupied; allowed={p for p in free if footprint(p)<=free}
        if any(p not in allowed for p in ports.values()):return
        score=0;paths=[];cache={}
        for a,b,w in routes:
            s,t=ports[a],ports[b]
            if s not in cache:
                pred={s:None};queue=deque([s])
                while queue:
                    x,y=queue.popleft()
                    for v in [(x+1,y),(x-1,y),(x,y+1),(x,y-1)]:
                        if v in allowed and v not in pred:pred[v]=(x,y);queue.append(v)
                cache[s]=pred
            pred=cache[s]
            if t not in pred:return
            path=[t]
            while pred[path[-1]] is not None:path.append(pred[path[-1]])
            path.reverse();dist=len(path)-1;score+=dist*w;paths.append({'from':a,'to':b,'weight':w,'distance':dist,'anchors':path})
        feasible+=1
        if best is None or score<best[0]:best=(score,selected[:],paths,dict(ports))
    def search(i,occupied,ports,selected):
        nonlocal pruned
        if i==len(groups):evaluate(occupied,ports,selected);return
        name=itemnames[i];old_fp=set().union(*(footprint(p) for p in ports.values()))
        for p,cells,port in groups[i]:
            if cells&(occupied|old_fp) or footprint(port)&occupied:pruned+=1;continue
            ports[name]=port;search(i+1,occupied|cells,ports,selected+[p]);del ports[name]
    search(0,obs,dict(fixed),[])
    r={'status':'OPTIMAL_OFFERED_LAYOUT' if best else 'NO_FEASIBLE_OFFERED_LAYOUT','offered_combinations':prod(map(len,groups)),'nonoverlap_port_compatible_layouts':nonoverlap,'feasible_layouts':feasible,'pruned_partial_branches':pruned,'footprint':k,'scope':'finite offered axis-aligned grid placements; square translating footprint, no rotations in passage, congestion, building-code or accessibility certification'}
    if best:r.update(objective=best[0],placements=dict(zip(itemnames,best[1])),routes=best[2],ports=best[3])
    return r
if __name__=='__main__':cli(run)
