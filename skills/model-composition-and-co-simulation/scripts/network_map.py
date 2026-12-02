"""Export the exact linear stock update of a supported fixed coupling step."""
import json, sys
from fractions import Fraction as F
import compose as base

def solve(d):
    base.require(type(d) is dict and d.get('mode')=='network','network mode required')
    base.require(d.get('method') in ('explicit','implicit','edge-split'),'state-dependent or unsupported update is not a fixed linear map')
    reference=base.network(d);n=len(d['stocks']);cols=[]
    for j in range(n):
        col=base.network(dict(d,stocks=[int(i==j) for i in range(n)]))['stocks_after'];cols.append(list(map(F,col)))
    M=list(map(list,zip(*cols)));sums=[sum(c) for c in cols];x=list(map(base.number,d['stocks']))
    assert sums==[1]*n and [sum(a*b for a,b in zip(row,x)) for row in M]==list(map(F,reference['stocks_after']))
    return {'status':'EXACT_LINEAR_DISCRETE_UPDATE','method':d['method'],'matrix':[[str(v) for v in row] for row in M],'column_sums':[str(v) for v in sums],'column_stochastic':all(v>=0 for row in M for v in row),'stocks_after':reference['stocks_after'],'scope':'Fixed capacities, ordered edges, conductances and step, exact discrete numerical map; not the continuous propagator, a nonlinear limiter, or field law.'}

if __name__=='__main__':
    try:
        if len(sys.argv)!=2:raise ValueError('one JSON path required')
        with open(sys.argv[1],'rb') as f:raw=f.read(base.MAX_BYTES+1)
        base.require(len(raw)<=base.MAX_BYTES,'input too large')
        print(json.dumps(solve(json.loads(raw,object_pairs_hook=base.unique)),indent=2))
    except (ValueError,TypeError,KeyError,OSError,ArithmeticError) as e:sys.exit(str(e))
