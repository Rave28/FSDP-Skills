"""Scenario-robust private recommendation distributions; exact finite LP vertices."""
from fractions import Fraction as F
import json,sys
from games import game, rat, require, vertices, probability_ineq, ce_inequalities, ce_audit, dot, encode, obj

def run(d):
    require(d,['worlds','weights']);worlds=d['worlds'];weights=d['weights']
    if not isinstance(worlds,dict) or not 1<=len(worlds)<=4 or not isinstance(weights,list) or len(weights)!=2:raise ValueError('1..4 worlds and two weights')
    w=list(map(rat,weights))
    if min(w)<0 or not any(w):raise ValueError('nonnegative weights, at least one positive')
    gs={}
    for label,g in worlds.items():
        if not isinstance(label,str) or not label:raise ValueError('invalid world')
        require(g,['row','column']);gs[label]=game(g)
    shapes={(len(a),len(a[0])) for a,b in gs.values()}
    if len(shapes)!=1:raise ValueError('common action shape required')
    n,m=shapes.pop();N=n*m
    if n>2 or m>2:raise ValueError('at most 2x2')
    eq=[((F(1),)*N+(F(0),),F(1))];prob=[(r+(F(0),),b) for r,b in probability_ineq(N)]
    rows=sorted(set(r for a,b in gs.values() for r,_ in ce_inequalities(a,b)))
    # Minimize max nonnegative unconditional deviation gain, in a bounded LP.
    hi=max([F(0)]+[v for row in rows for v in row]);bounds=lambda lo,hi:[((F(0),)*N+(F(-1),),-lo),((F(0),)*N+(F(1),),hi)]
    ineq=prob+[(r+(F(-1),),F(0)) for r in rows]+bounds(F(0),hi)
    vv=vertices(eq,ineq,N+1);best=min(v[-1] for v in vv);x=next(v[:N] for v in vv if v[-1]==best)
    def audit(x):return {k:ce_audit(a,b,x) for k,(a,b) in gs.items()}
    def dist(x):return [list(map(str,x[i*m:(i+1)*m])) for i in range(n)]
    av=audit(x);maxgain=max([F(0)]+[-s for v in av.values() for s in v['recommendation_deviation_slacks']]);assert maxgain==best
    out={'minimum_unconditional_regret':str(best),'regret_vertices_checked':len(vv),'scope':'Same private distribution in every declared complete-information payoff world; unconditional recommendation deviation gain, not conditional regret or Bayesian obedience. No implementation or equilibrium selection claim.'}
    if best>0:return {**out,'status':'NO_COMMON_CORRELATED_EQUILIBRIUM','distribution':dist(x),'audits':av}
    cs=[tuple(w[0]*a[i][j]+w[1]*b[i][j] for i in range(n) for j in range(m)) for a,b in gs.values()];lo=min(map(min,cs));hi=max(map(max,cs))
    ineq=prob+[(r+(F(0),),F(0)) for r in rows]+[(tuple(-v for v in c)+(F(1),),F(0)) for c in cs]+bounds(lo,hi)
    vv=vertices(eq,ineq,N+1);val=max(v[-1] for v in vv);x=next(v[:N] for v in vv if v[-1]==val);av=audit(x)
    assert all(v['is_correlated_equilibrium'] for v in av.values()) and min(dot(c,x) for c in cs)==val
    return {**out,'status':'COMMON_CORRELATED_OPTIMUM','worst_case_weighted_payoff':str(val),'welfare_vertices_checked':len(vv),'distribution':dist(x),'audits':av}

if __name__=='__main__':
    try:
        with open(sys.argv[1],encoding='utf-8') as f:d=json.load(f,object_pairs_hook=obj)
        print(json.dumps(run(d),default=encode,sort_keys=True,indent=2))
    except (ValueError,TypeError,KeyError,ZeroDivisionError,IndexError,OSError) as e:
        print(json.dumps({'status':'INVALID_INPUT','reason':str(e)}),file=sys.stderr);sys.exit(2)
