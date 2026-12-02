"""Finite correlated scenario-tree inventory DP with predecision signals and causal histories."""
from fractions import Fraction as F
from itertools import product
from functools import lru_cache
from practical_exact import keys,require,integer,q,name,rows,cli
class Limit(Exception):pass

def prepare(d):
    keys(d,('items','initial','lead_time','shared_capacity','scenarios'),('max_evaluations',));items=rows(d['items'],1,3);n=len(items);names=[];caps=[];order=[];hold=[];lost=[];terminal=[]
    for it in items:
        keys(it,('id','capacity','order_cost','holding_cost','shortage_cost','terminal_cost'));names.append(name(it['id']));caps.append(integer(it['capacity'],0,10));order.append(q(it['order_cost']));hold.append(q(it['holding_cost']));lost.append(q(it['shortage_cost']));terminal.append(q(it['terminal_cost']))
    require(len(set(names))==n and min(order+hold+lost)>=0,'duplicate item or negative running cost')
    def vec(x,b):
        require(type(x) is list and len(x)==n,'vector length');return tuple(integer(v,0,m) for v,m in zip(x,b))
    start=vec(d['initial'],caps);lead=integer(d['lead_time'],0,1);C=tuple(integer(x,0,12) for x in rows(d['shared_capacity'],1,8));worlds=[];probs=[];ids=[]
    for w in rows(d['scenarios'],1,24):
        keys(w,('id','probability','periods'));ids.append(name(w['id']));p=q(w['probability']);require(p>0,'positive probability');probs.append(p);require(len(w['periods'])==len(C),'horizon mismatch');ps=[]
        for z in rows(w['periods'],len(C),len(C)):
            keys(z,('signal','demand','supply'));ps.append((name(z['signal']),vec(z['demand'],[100]*n),vec(z['supply'],[100]*n)))
        worlds.append(tuple(ps))
    require(len(set(ids))==len(ids) and sum(probs)==1,'world IDs and normalized probability required');limit=integer(d.get('max_evaluations',250000),1,1000000)
    return names,tuple(caps),start,lead,C,ids,tuple(probs),worlds,order,hold,lost,terminal,limit

def solve(d):
    names,caps,start,lead,C,ids,probs,worlds,order,hold,lost,terminal,limit=prepare(d);H=len(C);n=len(caps);count=0;policy={}
    dot=lambda a,b:sum((x*y for x,y in zip(a,b)),F(0))
    weight=lambda G:sum(probs[i] for i in G)
    def groups(G,fn):
        z={}
        for i in G:z.setdefault(fn(i),[]).append(i)
        return [(k,tuple(v)) for k,v in sorted(z.items())]
    def trans(s,a,dem,sup):
        rec=tuple(min(x,y) for x,y in zip(a,sup));av=tuple(x+(0 if lead else y) for x,y in zip(s,rec));rem=tuple(max(x-y,0) for x,y in zip(av,dem));short=tuple(max(y-x,0) for x,y in zip(av,dem));nxt=tuple(x+(y if lead else 0) for x,y in zip(rem,rec))
        if any(x>c for x,c in zip(av,caps)) or any(x>c for x,c in zip(nxt,caps)):return None
        return rec,rem,short,nxt,dot(hold,rem)+dot(lost,short)
    @lru_cache(None)
    def dp(t,s,G):
        nonlocal count
        if t==H:return dot(terminal,s)
        # G has the same complete observed history and current signal. Do not condition on unobserved leaf IDs.
        outgroups=groups(G,lambda i:worlds[i][t][1:]);best=None;best_a=None
        for a in product(*(range(min(c,C[t])+1) for c in caps)):
            if sum(a)>C[t]:continue
            if count>=limit:raise Limit
            count+=1;branches=[]
            for (dem,sup),g in outgroups:
                tr=trans(s,a,dem,sup)
                if tr is None:break
                branches.append((g,tr))
            if len(branches)!=len(outgroups):continue
            v=dot(order,a);den=weight(G)
            for g,(_,_,_,nxt,stage) in branches:
                future=dot(terminal,nxt) if t+1==H else sum(weight(h)*dp(t+1,nxt,h) for _,h in groups(g,lambda i:worlds[i][t+1][0]))/weight(g)
                v+=weight(g)/den*(stage+future)
            if best is None or v<best:best,best_a=v,a
        assert best is not None
        policy[t,s,G]=(best,best_a);return best
    roots=groups(tuple(range(len(ids))),lambda i:worlds[i][0][0])
    try:optimum=sum(weight(g)*dp(0,start,g) for _,g in roots)
    except Limit:return {'status':'SEARCH_LIMIT','evaluated_actions':count,'scope':'Unresolved, not infeasibility.'}
    # Replay every original world with only successive revealed partitions; compare objective.
    reached={};total=F(0);lost_units=F(0);demand_units=F(0);requested=F(0);received=F(0);terminal_dist={}
    for i,p in enumerate(probs):
        s=start;G=next(g for _,g in roots if i in g);wc=F(0)
        for t in range(H):
            val,a=policy[t,s,G];reached[t,s,G]=(val,a);dem,sup=worlds[i][t][1:];tr=trans(s,a,dem,sup);assert tr is not None
            rec,rem,short,nxt,stage=tr;wc+=dot(order,a)+stage;lost_units+=p*sum(short);demand_units+=p*sum(dem);requested+=p*sum(a);received+=p*sum(rec)
            G=tuple(j for j in G if worlds[j][t][1:]==(dem,sup) and (t+1==H or worlds[j][t+1][0]==worlds[i][t+1][0]));assert i in G;s=nxt
        total+=p*(wc+dot(terminal,s));terminal_dist[s]=terminal_dist.get(s,F(0))+p
    assert total==optimum and sum(terminal_dist.values())==1
    return {'status':'OPTIMAL_IN_DECLARED_SCENARIO_TREE','minimum_expected_cost':optimum,'replayed_expected_cost':total,'expected_lost_units':lost_units,'expected_demand_units':demand_units,'expected_requested_units':requested,'expected_received_units':received,'unit_fill_ratio':1-lost_units/demand_units if demand_units else None,'policy':[{'period':t,'stock':s,'compatible_worlds':[ids[i] for i in G],'observed_history':[{'signal':worlds[G[0]][k][0],'demand':worlds[G[0]][k][1],'offered_supply':worlds[G[0]][k][2]} for k in range(t)],'current_signal':worlds[G[0]][t][0],'reach_probability':weight(G),'order':a,'optimal_remaining_value':v} for (t,s,G),(v,a) in sorted(reached.items())],'terminal_distribution':[{'stock':s,'probability':p} for s,p in sorted(terminal_dist.items())],'evaluated_actions':count,'scope':'Finite joint scenario paths; current signal observed before order, realized demand and offered supply fully observed afterward, no future signal access, integer lost-sales stock, lead 0/1; exact conditional expected objective only.'}

if __name__=='__main__':cli(solve)
