"""Exact finite isothermal utility menus: feasibility and lexicographic heat/entropy certificates."""
from collections import deque
import re
from dataclasses import dataclass
from exact import F, q, need, arr, obj, main

ZERO = (F(0), F(0))

def add(a, b):
    return a[0]+b[0], a[1]+b[1]

def neg(a):
    return -a[0], -a[1]

@dataclass(frozen=True)
class Edge:
    u: int
    v: int
    cap: F
    cost: tuple
    label: tuple


def duties(x, label, lower):
    out = [(q(t), q(h)) for t, h in (arr(v, 2, 2, label+' duty') for v in arr(x, lower, 16, label))]
    need(all(t>0 and h>=0 for t,h in out), 'positive absolute temperature and nonnegative duty required')
    return out


def network(d):
    required = {'hot','cold','heaters','coolers','ambient','minimum_approach'}
    need(required <= set(d) <= required | {'internal_caps','certificate'}, 'unknown or missing model fields')
    hot,cold,heaters,coolers = (duties(d[k], k, 1 if k in ('hot','cold') else 0) for k in ('hot','cold','heaters','coolers'))
    T0,delta=q(d['ambient']),q(d['minimum_approach'])
    need(T0>0 and delta>=0, 'invalid ambient or approach')
    n,m,a,b=map(len,(hot,cold,heaters,coolers))
    caps=None
    if 'internal_caps' in d:
        caps=[[None if x is None else q(x) for x in arr(row,m,m,'cap row')] for row in arr(d['internal_caps'],n,n,'internal_caps')]
        need(all(x is None or x>=0 for row in caps for x in row),'negative internal cap')
    H,C,A,B=(sum((h for _,h in z),F(0)) for z in (hot,cold,heaters,coolers))
    total=H+C+A+B
    names=['source']+[f'hot:{i}' for i in range(n)]+[f'heater:{i}' for i in range(a)]+['dummy_row']+[f'cold:{j}' for j in range(m)]+[f'cooler:{j}' for j in range(b)]+['dummy_column','sink']
    row0=1; ar=row0+n; dummy_row=ar+a; col0=dummy_row+1; bc=col0+m; dummy_col=bc+b; sink=dummy_col+1
    edges=[]
    def edge(u,v,cap,cost=ZERO,label=()):
        edges.append(Edge(u,v,cap,cost,label))
    def physical(u,v,h,c,cap,external,label):
        if h>=c+delta:
            edge(u,v,cap,(F(external),1/c-1/h),label)
    # Balanced auxiliary transport. Dummy arcs have no physical heat or entropy.
    for i,(_,Q) in enumerate(hot):edge(0,row0+i,Q)
    for i,(_,Q) in enumerate(heaters):edge(0,ar+i,Q)
    edge(0,dummy_row,B+C)
    for j,(_,Q) in enumerate(cold):edge(col0+j,sink,Q)
    for j,(_,Q) in enumerate(coolers):edge(bc+j,sink,Q)
    edge(dummy_col,sink,A+H)
    for i,(T,Q) in enumerate(hot):
        for j,(U,R) in enumerate(cold):
            cap=min(Q,R); limit=None if caps is None else caps[i][j]
            if limit is not None:cap=min(cap,limit)
            physical(row0+i,col0+j,T,U,cap,0,('internal',i,j))
        for j,(U,R) in enumerate(coolers):physical(row0+i,bc+j,T,U,min(Q,R),0,('cooling',i,j))
    for i,(T,Q) in enumerate(heaters):
        for j,(U,R) in enumerate(cold):physical(ar+i,col0+j,T,U,min(Q,R),1,('heating',i,j))
        edge(ar+i,dummy_col,Q)
    for j,(_,Q) in enumerate(coolers):edge(dummy_row,bc+j,Q)
    edge(dummy_row,dummy_col,total)
    return names,edges,total,(hot,cold,heaters,coolers),T0


def residual(edges, flow):
    for i,(e,f) in enumerate(zip(edges,flow)):
        if f<e.cap:yield e.u,e.v,e.cap-f,e.cost,i,1
        if f>0:yield e.v,e.u,f,neg(e.cost),i,-1


def distances(n, arcs, source):
    # Bellman-Ford over lexicographically ordered rational pairs; source=None
    # corresponds to a zero-cost super-source joined to every vertex.
    dist=[ZERO if source is None or i==source else None for i in range(n)]
    for _ in range(n-1):
        change=False
        for u,v,_,c,_,_ in arcs:
            if dist[u] is None:continue
            z=add(dist[u],c)
            if dist[v] is None or z<dist[v]:dist[v]=z;change=True
        if not change:break
    need(all(dist[u] is None or (dist[v] is not None and dist[v]<=add(dist[u],c)) for u,v,_,c,_,_ in arcs),'negative residual cycle or shortest-path failure')
    return dist


def reachable(n, arcs, source, dist=None):
    adj=[[] for _ in range(n)]
    for a in arcs:
        u,v,_,c,_,_=a
        if dist is None or (dist[u] is not None and dist[v]==add(dist[u],c)):adj[u].append(a)
    prev={source:None};todo=deque([source])
    while todo:
        u=todo.popleft()
        for a in adj[u]:
            v=a[1]
            if v not in prev:prev[v]=a;todo.append(v)
    return prev


def construct(names,edges,total):
    n=len(names);sink=n-1;flow=[F(0) for e in edges];sent=F(0)
    for _ in range(10000):
        arcs=list(residual(edges,flow))
        if sent==total:
            p=distances(n,arcs,None)
            return {'flow':[str(x) for x in flow],'potentials':[[str(x) for x in z] for z in p]}
        dist=distances(n,arcs,0)
        if dist[sink] is None:
            return {'flow':[str(x) for x in flow],'reachable':sorted(reachable(n,arcs,0))}
        prev=reachable(n,arcs,0,dist);need(sink in prev,'no tight path')
        path=[];v=sink
        while v:
            arc=prev[v];path.append(arc);v=arc[0]
        delta=min([total-sent]+[a[2] for a in path])
        need(delta>0,'nonpositive augmentation')
        for _,_,_,_,i,sign in path:flow[i]+=sign*delta
        sent+=delta
    raise ValueError('augmentation limit reached; no feasibility or optimality conclusion')


def certificate_q(x):
    # Derived rational sums can have more digits than an input duty.
    # Bound each component before conversion; oversized results fail closed.
    if type(x) is str and re.fullmatch(r"[+-]?[0-9]{1,4000}(?:/[0-9]{1,4000})?",x):
        return F(x)
    return q(x)


def certify(names,edges,total,groups,T0,certificate):
    """Verify supplied primal flow plus cut or residual dual, without optimizing."""
    cert=obj(certificate);need(set(cert) in ({'flow','reachable'},{'flow','potentials'}),'invalid certificate fields')
    n=len(names);flow=[certificate_q(x) for x in arr(cert['flow'],len(edges),len(edges),'flow')]
    bal=[F(0) for _ in names];objective=ZERO
    for e,f in zip(edges,flow):
        need(0<=f<=e.cap,'certificate violates edge capacity');bal[e.u]-=f;bal[e.v]+=f
        objective=add(objective,(f*e.cost[0],f*e.cost[1]))
    sent=bal[-1];need(0<=sent<=total and bal[0]==-sent and not any(bal[1:-1]),'certificate violates flow conservation')
    arcs=list(residual(edges,flow));normalized={'flow':[str(x) for x in flow]}
    if 'reachable' in cert:
        R=arr(cert['reachable'],1,n,'reachable');need(all(type(x) is int and 0<=x<n for x in R) and len(set(R))==len(R),'invalid cut indices')
        R=set(R);need(0 in R and n-1 not in R,'cut must separate source and sink')
        cap=sum((e.cap for e in edges if e.u in R and e.v not in R),F(0))
        need(cap==sent<total,'cut does not certify strict infeasibility')
        normalized['reachable']=sorted(R)
        return {'status':'INFEASIBLE_UTILITY_MENU','required_auxiliary_flow':total,'cut_capacity':cap,'cut_deficit':total-cap,'cut_nodes':[names[i] for i in sorted(R)],'certificate':normalized,'scope':'Exact declared menu infeasibility; auxiliary deficit is not automatically a specific physical heating shortfall.'}
    need(sent==total,'complete auxiliary flow required for optimal plan')
    pot=[tuple(certificate_q(x) for x in arr(z,2,2,'potential')) for z in arr(cert['potentials'],n,n,'potentials')]
    need(all(add(c,add(pot[u],neg(pot[v])))>=ZERO for u,v,_,c,_,_ in arcs),'negative residual reduced cost')
    normalized['potentials']=[[str(x) for x in z] for z in pot]
    hot,cold,heaters,coolers=groups
    X=[[F(0) for _ in cold] for _ in hot];U=[[F(0) for _ in cold] for _ in heaters];V=[[F(0) for _ in coolers] for _ in hot]
    plans={'internal':X,'heating':U,'cooling':V}
    for e,f in zip(edges,flow):
        if e.label:
            k,i,j=e.label;plans[k][i][j]=f
    used_h=[sum(row,F(0)) for row in U];used_c=[sum((row[j] for row in V),F(0)) for j in range(len(coolers))]
    recovered=sum((sum(row,F(0)) for row in X),F(0));Qh=sum(used_h,F(0));Qc=sum(used_c,F(0))
    need(all(sum(X[i],F(0))+sum(V[i],F(0))==Q for i,(_,Q) in enumerate(hot)),'hot duty balance failed')
    need(all(sum((r[j] for r in X+U),F(0))==Q for j,(_,Q) in enumerate(cold)),'cold duty balance failed')
    need(all(0<=x<=Q for x,(_,Q) in zip(used_h,heaters)) and all(0<=x<=Q for x,(_,Q) in zip(used_c,coolers)),'utility capacity failed')
    E=sum(((1-T0/t)*Q for t,Q in hot),F(0))-sum(((1-T0/t)*Q for t,Q in cold),F(0))+sum(((1-T0/t)*x for x,(t,_) in zip(used_h,heaters)),F(0))-sum(((1-T0/t)*x for x,(t,_) in zip(used_c,coolers)),F(0))
    need(objective[0]==Qh and objective[1]>=0 and E==T0*objective[1],'energy/exergy ledger mismatch')
    return {'status':'OPTIMAL_DIRECT_UTILITY_PLAN','internal_plan':X,'heating_plan':U,'cooling_plan':V,'recovered_heat':recovered,'external_heating_required':Qh,'external_cooling_required':Qc,'heater_used':used_h,'cooler_used':used_c,'transfer_entropy_generation':objective[1],'transfer_exergy_destruction':E,'lexicographic_objective':objective,'certificate':normalized,'scope':'Exact divisible isothermal menu, min heating then min transfer entropy; not utility production energy, finite-rate heat exchanger design or hardware validation.'}


def solve(d):
    names,edges,total,groups,T0=network(obj(d))
    c=d['certificate'] if 'certificate' in d else construct(names,edges,total)
    return certify(names,edges,total,groups,T0,c)

if __name__=='__main__':main(solve)
