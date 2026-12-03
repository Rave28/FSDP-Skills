"""Exact two-stage maximin over offered designs, observation cells, and actions."""
from w15_io import cli,keys,arr,obj,q

def label(x):
    if type(x) is not str or not x or len(x)>100: raise ValueError('invalid label')
    return x

def solve(d):
    keys(d,['worlds','designs'])
    w=[label(x) for x in arr(d['worlds'])]
    if not 1<=len(w)<=64 or len(set(w))!=len(w): raise ValueError('world list')
    designs=obj(d['designs'])
    if not 1<=len(designs)<=64: raise ValueError('design count')
    results={}
    for name,rows in sorted(designs.items()):
        label(name);keys(rows,w);cells={};v={}
        for s in w:
            row=keys(rows[s],['observation','payoffs']);o=label(row['observation']);cells.setdefault(o,[]).append(s)
            opts=obj(row['payoffs'])
            if len(opts)>64:raise ValueError('action cap')
            v[s]={label(a):q(z) for a,z in opts.items()}
        def evaluate(groups):
            branches=[];payoffs={};blocked=[]
            for o,ss in sorted(groups.items()):
                common=set.intersection(*(set(v[s]) for s in ss))
                if not common:
                    blocked.append({'observation':o,'worlds':ss,'menus':{s:sorted(v[s]) for s in ss}});continue
                z,a=max((min(v[s][a] for s in ss),a) for a in common)
                branches.append({'observation':o,'worlds':ss,'action':a,'worst_payoff':z,'common_actions':sorted(common)})
                payoffs.update({s:v[s][a] for s in ss})
            if blocked:return {'status':'INFEASIBLE','blocked_cells':blocked}
            z=min(payoffs.values());return {'status':'FEASIBLE','value':z,'branches':branches,'payoffs':payoffs,'worst_worlds':[s for s in w if payoffs[s]==z]}
        results[name]={'adaptive':evaluate(cells),'blind':evaluate({'all':w}),'perfect_second_stage':evaluate({s:[s] for s in w})}
    def best(mode):
        feasible=[(r[mode]['value'],n) for n,r in results.items() if r[mode]['status']=='FEASIBLE']
        if not feasible:return None
        value,name=max(feasible);return {'design':name,**results[name][mode]}
    return {'status':'OPTIMAL_IN_DECLARED_CLASS' if best('adaptive') is not None else 'INFEASIBLE_IN_DECLARED_CLASS','adaptive':best('adaptive'),'blind':best('blind'),'perfect_second_stage':best('perfect_second_stage'),'designs':results,'scope':'finite two-stage offered deterministic designs; one action per actual observation; omitted action infeasible; total payoff; all worlds possible; no probabilities'}

if __name__=='__main__':cli(solve)
