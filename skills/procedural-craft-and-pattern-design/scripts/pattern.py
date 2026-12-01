"""Finite two-port square tile grammar; no physical fabrication certification."""
from wave019_io import *
from collections import Counter
from itertools import combinations
N,E,S,W=1,2,4,8
TILES={0:'blank',N|S:'straight',E|W:'straight',N|E:'turn',E|S:'turn',S|W:'turn',W|N:'turn'}
DIR=[(-1,0,N,S),(0,1,E,W),(1,0,S,N),(0,-1,W,E)]

def inspect(grid):
    h=len(grid);w=len(grid[0]);need(all(len(r)==w for r in grid),'nonrectangular grid')
    graph={};edges=0
    for r,row in enumerate(grid):
        for c,m in enumerate(row):
            need(type(m) is int and m in TILES,'invalid tile'); links=[]
            for dr,dc,a,b in DIR:
                rr,cc=r+dr,c+dc;other=grid[rr][cc] if 0<=rr<h and 0<=cc<w else 0
                need(bool(m&a)==bool(other&b),'seam or boundary mismatch')
                if m&a:links.append((rr,cc))
            if links:graph[(r,c)]=links;edges+=len(links)
    unseen=set(graph);cycles=[]
    while unseen:
        start=min(unseen);prev=None;cur=start;path=[]
        while cur not in path:
            path.append(cur);nxt=next(v for v in graph[cur] if v!=prev);prev,cur=cur,nxt
        need(cur==start and len(path)>=4,'not a closed component');unseen.difference_update(path);cycles.append(path)
    return {'inventory':dict(Counter(TILES[m] for r in grid for m in r)), 'loops':len(cycles), 'cycle_lengths':sorted(map(len,cycles)), 'cycle_cells':cycles,'seams':edges//2}

def solve(d):
    h,w=[integer(v,2,8) for v in items(d['size'],2,2)];need(h*w<=36,'at most 36 cells')
    inv=mapping(d['inventory']);need(set(inv)=={'turn','straight','blank'},'inventory keys')
    remaining={k:integer(v,0,h*w) for k,v in inv.items()};need(sum(remaining.values())==h*w,'inventory total')
    goals=[integer(v,0,h*w//4) for v in items(d['loop_counts'],1,8)];need(len(set(goals))==len(goals),'duplicate loop counts')
    limit=integer(d.get('search_limit',200000),1,1000000)
    fixed={}
    for f in items(d.get('fixed',[]),0,h*w):
        r,c=integer(f['row'],0,h-1),integer(f['col'],0,w-1);m=integer(f['mask'],0,15)
        need(m in TILES and (r,c) not in fixed,'invalid fixed tile');fixed[r,c]=m
    grid=[[0]*w for _ in range(h)];found={};visited=0;limited=False
    def rec(i):
        nonlocal visited,limited
        if len(found)==len(goals):return
        if visited>=limit:limited=True;return
        visited+=1
        if i==h*w:
            info=inspect(grid);k=info['loops']
            if k in goals and k not in found:found[k]={'grid':[r[:] for r in grid],**info}
            return
        r,c=divmod(i,w); north=bool(grid[r-1][c]&S) if r else False;west=bool(grid[r][c-1]&E) if c else False
        choices=[fixed[r,c]] if (r,c) in fixed else TILES
        for m in choices:
            k=TILES[m]
            if not remaining[k] or bool(m&N)!=north or bool(m&W)!=west or (r==h-1 and m&S) or (c==w-1 and m&E):continue
            grid[r][c]=m;remaining[k]-=1;rec(i+1);remaining[k]+=1;grid[r][c]=0
            if limited or len(found)==len(goals):break
    rec(0)
    return {'status':'ALL_REQUESTED_WITNESSES' if len(found)==len(goals) else ('SEARCH_LIMIT' if limited else 'EXHAUSTED_OFFERED_GRAMMAR'),'visited':visited,'variants':{str(k):found[k] for k in sorted(found)},'missing_loop_counts':[k for k in goals if k not in found], 'scope':'Exact closed two-port tile grammar; artwork and ideal seam continuity, not material fit or aesthetic validation.'}

def svg(grid,tile_mm=40):
    info=inspect(grid);need(type(tile_mm) is int and 10<=tile_mm<=150,'tile scale');h=len(grid);w=len(grid[0]);s=tile_mm
    # Original design vocabulary: continuous ink ribbon on contrasting pale tile cells.
    out=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{w*s}mm" height="{h*s}mm" viewBox="0 0 {w*s} {h*s}">',f'<title>Closed ribbon pattern: {info["loops"]} loops</title>',f'<rect width="{w*s}" height="{h*s}" fill="#f1ede3"/>']
    positions={N:(s/2,0),E:(s,s/2),S:(s/2,s),W:(0,s/2)}
    for r,row in enumerate(grid):
        for c,m in enumerate(row):
            out.append(f'<g id="tile-{r}-{c}" transform="translate({c*s} {r*s})">')
            out.append(f'<rect width="{s}" height="{s}" fill="none" stroke="#aa9d8a" stroke-width="0.35" stroke-dasharray="1 1"/>')
            if m:
                (x,y),(u,v)=[positions[a] for a in (N,E,S,W) if m&a]
                path=f'M{x:g},{y:g} Q{s/2:g},{s/2:g} {u:g},{v:g}' if TILES[m]=='turn' else f'M{x:g},{y:g} L{u:g},{v:g}'
                out.append(f'<path d="{path}" stroke="#1c605d" stroke-width="{s/5:g}" fill="none"/>')
                out.append(f'<path d="{path}" stroke="#d7b976" stroke-width="{s/20:g}" fill="none"/>')
            out.append('</g>')
    out.append('</svg>');return '\n'.join(out)+'\n'

if __name__=='__main__':cli(solve)
