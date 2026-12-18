"""Exact finite bounds on joint binary need/eligibility profile counts.

Unknown intersections are not independent marginals. Enumerate compatible
integer count tables, not persons, using declared hard count intervals.
The input is a complete chosen model of constraints, not a market survey.
"""
from itertools import product


def overlap_bounds(spec,max_nodes=250000):
    if not isinstance(spec,dict) or set(spec)!={'features','total','constraints','target'}:
        raise ValueError('features, total, constraints and target required')
    features,n=spec['features'],spec['total']
    if not isinstance(features,list) or not 1<=len(features)<=5 or not all(isinstance(x,str) and x.strip() for x in features) or len(set(features))!=len(features):
        raise ValueError('one to five distinct feature ids required')
    if type(n) is not int or not 0<=n<=100 or type(max_nodes) is not int or max_nodes<1:raise ValueError('explicit integer total (0..100) and positive search cap required')
    def pattern(p):
        if not isinstance(p,dict) or not set(p)<=set(features) or any(type(b) is not int or b not in (0,1) for b in p.values()):raise ValueError('pattern is a declared feature-to-binary map')
        return tuple((features.index(k),v) for k,v in p.items())
    rows=spec['constraints'];target=pattern(spec['target'])
    if not isinstance(rows,list) or len(rows)>64:raise ValueError('at most 64 count constraints')
    constraints=[]
    for c in rows:
        if not isinstance(c,dict) or set(c)!={'pattern','min','max'} or any(type(c[k]) is not int for k in ('min','max')) or not 0<=c['min']<=c['max']<=n:raise ValueError('explicit valid integer count interval required')
        constraints.append((pattern(c['pattern']),c['min'],c['max']))
    profiles=list(product((0,1),repeat=len(features)));k=len(profiles)
    matches=lambda p,b:all(b[i]==v for i,v in p)
    bits=[[int(matches(p,b)) for b in profiles] for p,_,_ in constraints]
    target_bits=[int(matches(target,b)) for b in profiles]
    # At any recursion node, bounds on the residual count of each constraint
    # follow from the remaining profiles' membership, without an independence assumption.
    suffix_any=[[any(a[i:]) for i in range(k+1)] for a in bits]
    suffix_all=[[all(a[i:]) and i<k for i in range(k+1)] for a in bits]
    seen=0;count=0;low=high=None;lw=hw=None;limited=False
    labels=[''.join(map(str,b)) for b in profiles]
    def visit(i,remaining,sums,z,alloc):
        nonlocal seen,count,low,high,lw,hw,limited
        if limited:return
        seen+=1
        if seen>max_nodes:limited=True;return
        for j,(_,lo,hi) in enumerate(constraints):
            min_future=remaining if suffix_all[j][i] else 0
            max_future=remaining if suffix_any[j][i] else 0
            if sums[j]+min_future>hi or sums[j]+max_future<lo:return
        if i==k:
            if remaining:return
            count+=1
            if low is None or z<low:low=z;lw={s:v for s,v in zip(labels,alloc) if v}
            if high is None or z>high:high=z;hw={s:v for s,v in zip(labels,alloc) if v}
            return
        for x in ([remaining] if i==k-1 else range(remaining+1)):
            visit(i+1,remaining-x,tuple(v+x*bits[j][i] for j,v in enumerate(sums)),z+x*target_bits[i],alloc+[x])
            if limited:return
    visit(0,n,tuple(0 for _ in constraints),0,[])
    if limited:return {'status':'LIMIT_EXCEEDED','minimum':None,'maximum':None,'compatible_tables':None,'nodes':seen}
    return {'status':'EXACT_DECLARED_COUNTS' if count else 'INFEASIBLE_DECLARED_COUNTS',
            'minimum':low,'maximum':high,'min_witness':lw,'max_witness':hw,'compatible_tables':count,'nodes':seen,
            'feature_order':features,'scope':'integer profile tables under declared count constraints; not population probabilities or commercial demand'}
