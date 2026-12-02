"""Exact finite, single-unit bilateral rule feasibility (no-trade transfers zero)."""
from collections import deque
from exact_common import Q,seq,mapping,cli

def _types(x,name):
    a=[Q(v) for v in seq(x,name)]
    if len(a)>30 or min(a)<0 or any(a[i]>=a[i+1] for i in range(len(a)-1)):
        raise ValueError(name+': nonnegative strictly increasing types, at most 30')
    return a

def _matrix(x,n,m,name,conv):
    rows=seq(x,name)
    if len(rows)!=n or any(not isinstance(r,list) or len(r)!=m for r in rows): raise ValueError(name+': wrong matrix shape')
    return [[conv(v) for v in r] for r in rows]

def _bit(v):
    if type(v) is not int or v not in (0,1): raise ValueError('trade entries must be 0 or 1')
    return v

def _cost(v):
    x=Q(v)
    if x<0: raise ValueError('operator cost must be nonnegative')
    return x

def matrices(q,b,s):
    n,m=len(q),len(q[0]); z=Q(0)
    return ([[b[j] if q[i][j] else z for j in range(m)] for i in range(n)],[[s[i] if q[i][j] else z for j in range(m)] for i in range(n)])

def analyze(d):
    mapping(d,'input'); v=_types(d['values'],'values'); c=_types(d['costs'],'costs'); n,m=len(v),len(c)
    q=_matrix(d['trade'],n,m,'trade',_bit); h=d.get('operator_cost',0)
    h=_matrix(h,n,m,'operator_cost',_cost) if isinstance(h,list) else [[_cost(h) for _ in c] for _ in v]
    B={}; S={}; violations=[]
    for j in range(m):
        wins=[v[i] for i in range(n) if q[i][j]]; loses=[v[i] for i in range(n) if not q[i][j]]
        if wins:
            a,b=max(loses,default=Q(0)),min(wins); B[j]=(a,b)
            if a>b: violations.append({'side':'buyer','seller_index':j,'lower':a,'upper':b})
    for i in range(n):
        wins=[c[j] for j in range(m) if q[i][j]]; loses=[c[j] for j in range(m) if not q[i][j]]
        if wins:
            a,b=max(wins),min(loses) if loses else None; S[i]=(a,b)
            if b is not None and a>b: violations.append({'side':'seller','buyer_index':i,'lower':a,'upper':b})
    out={'scope':'declared finite types, deterministic binary allocation, quasilinear, one shot, enforceable, zero transfers when no trade; operator cost only on trade','buyer_threshold_intervals':{str(j):a for j,a in B.items()},'seller_threshold_intervals':{str(i):a for i,a in S.items()}}
    if violations:
        return {**out,'status':'DSIC_IR_INFEASIBLE','violations':violations}
    bv={j:u for j,(l,u) in B.items()}; sv={i:l for i,(l,u) in S.items()}; bp,sp=matrices(q,bv,sv)
    margins=[[bp[i][j]-sp[i][j]-h[i][j] if q[i][j] else Q(0) for j in range(m)] for i in range(n)]
    worst=max(Q(0),-min(x for row in margins for x in row))
    out.update(status='DSIC_IR_FEASIBLE', minimum_worst_subsidy=worst,weak_no_deficit_feasible=worst==0,minimum_deficit_witness={'buyer_payments':bp,'seller_receipts':sp,'operator_net':margins})
    # For exact cost recovery, potentials satisfy B_j-S_i=h_ij. Each graph component
    # has one free additive scalar; inconsistent cycles or disjoint translated intervals obstruct it.
    adj={('B',j):[] for j in B};adj.update({('S',i):[] for i in S});bounds={('B',j):t for j,t in B.items()};bounds.update({('S',i):t for i,t in S.items()})
    for i in range(n):
        for j in range(m):
            if q[i][j]:
                a,b=('B',j),('S',i);adj[a].append((b,-h[i][j]));adj[b].append((a,h[i][j]))
    offsets={}; parents={}; roots={}; components=[]; obstruction=None
    def name(a):return f'{a[0]}{a[1]}'
    for root in adj:
        if root in offsets: continue
        offsets[root]=Q(0);parents[root]=None;queue=deque([root]);component=[]
        while queue:
            a=queue.popleft();component.append(a)
            for b,delta in adj[a]:
                if b in offsets:
                    if offsets[b]!=offsets[a]+delta and obstruction is None:
                        def ancestry(x):
                            chain=[]
                            while x is not None:chain.append(x);x=parents[x]
                            return chain
                        aa,bb=ancestry(a),ancestry(b); common=next(x for x in aa if x in bb)
                        path=aa[:aa.index(common)+1]+list(reversed(bb[:bb.index(common)]))
                        obstruction={'kind':'CYCLE_INCONSISTENCY','edge':[name(a),name(b)],'tree_path':[name(x) for x in path],'tree_path_sum':offsets[b]-offsets[a],'required_offset_difference':delta,'offsets':{name(k):v for k,v in offsets.items()}}
                else: offsets[b]=offsets[a]+delta;parents[b]=a;queue.append(b)
        lo=max(bounds[a][0]-offsets[a] for a in component); uppers=[bounds[a][1]-offsets[a] for a in component if bounds[a][1] is not None];hi=min(uppers) if uppers else None
        components.append({'nodes':[name(a) for a in component],'offsets':{name(a):offsets[a] for a in component},'root_interval':[lo,hi],'lower_nodes':[name(a) for a in component if bounds[a][0]-offsets[a]==lo],'upper_nodes':[name(a) for a in component if bounds[a][1] is not None and bounds[a][1]-offsets[a]==hi]})
        if hi is not None and lo>hi and obstruction is None: obstruction={'kind':'INTERVAL_EMPTY','component':components[-1]}
        for a in component: roots[a]=lo+offsets[a]
    if obstruction:
        out['exact_balance']={'feasible':False,'obstruction':obstruction,'components':components}
    else:
        bp,sp=matrices(q,{j:roots['B',j] for j in B},{i:roots['S',i] for i in S})
        out['exact_balance']={'feasible':True,'buyer_payments':bp,'seller_receipts':sp,'components':components}
    return out

if __name__=='__main__': cli(analyze)
