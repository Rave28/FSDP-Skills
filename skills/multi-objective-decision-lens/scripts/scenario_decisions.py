"""Paired finite scenarios with explicit event cash ledger and probability-box sensitivity."""
from itertools import combinations
from exact_common import Q,seq,mapping,ident,cli

def reserve(flows):
    c=Q(0);need=c
    for x in flows: c+=Q(x);need=max(need,-c)
    return need

def extremum(values,lower,upper,maximize=False):
    v=[Q(x) for x in values]; l=[Q(x) for x in lower];u=[Q(x) for x in upper]
    if not v or len(v)!=len(l) or len(v)!=len(u) or any(not 0<=a<=b<=1 for a,b in zip(l,u)) or sum(l)>1 or sum(u)<1:
        raise ValueError('incompatible probability bounds')
    p=list(l); left=1-sum(p)
    for i in sorted(range(len(v)),key=lambda i:v[i],reverse=maximize):
        add=min(left,u[i]-p[i]);p[i]+=add;left-=add
    assert left==0
    return sum(a*b for a,b in zip(p,v)),p

def _unique_ids(x,name):
    a=[ident(z) for z in seq(x,name)]
    if len(a)!=len(set(a)): raise ValueError('duplicate '+name)
    return a

def _pointwise(ds):
    v=[z for a in ds.values() for z in a]
    if all(z==0 for z in v):return 'EQUAL'
    if min(v)>=0:return 'A_DOMINATES'
    if max(v)<=0:return 'B_DOMINATES'
    return 'INCOMPARABLE'

def _expect(ds,l,u):
    intervals={}; normalized=[Q(0)]*len(l)
    for k,a in ds.items():
        lo,pl=extremum(a,l,u);hi,ph=extremum(a,l,u,True)
        intervals[k]={'bounds':[lo,hi],'min_probability_witness':pl,'max_probability_witness':ph}
        scale=max(abs(x) for x in a)
        if scale: normalized=[x+y/scale for x,y in zip(normalized,a)]
    if all(x['bounds']==[0,0] for x in intervals.values()): status='EQUAL_FOR_EVERY_DISTRIBUTION'
    elif all(x['bounds'][0]>=0 for x in intervals.values()):
        lo,_=extremum(normalized,l,u);status='A_DOMINATES_FOR_EVERY_DISTRIBUTION' if lo>0 else 'A_WEAK_ALL_DISTRIBUTIONS_STRICT_SOME'
    elif all(x['bounds'][1]<=0 for x in intervals.values()):
        hi,_=extremum(normalized,l,u,True);status='B_DOMINATES_FOR_EVERY_DISTRIBUTION' if hi<0 else 'B_WEAK_ALL_DISTRIBUTIONS_STRICT_SOME'
    else: status='NO_UNIFORM_EXPECTED_DOMINANCE'
    return status,intervals

def evaluate(d):
    mapping(d,'input'); ids=_unique_ids(d['scenarios'],'scenarios'); obj=mapping(d['objectives'],'objectives')
    if not obj or any(ident(k)!=k or v not in ('min','max') for k,v in obj.items()):raise ValueError('nonempty objective directions min/max required')
    cap=Q(d['reserve_limit'])
    if cap<0: raise ValueError('negative reserve limit')
    bounds=mapping(d.get('metric_bounds',{}),'metric_bounds')
    for k,b in bounds.items():
        ident(k);mapping(b,'metric bound')
        if not b or set(b)-{'min','max'}:raise ValueError('invalid hard metric bound')
        if 'min' in b and 'max' in b and Q(b['min'])>Q(b['max']):raise ValueError('contradictory hard metric bounds')
        for x in b.values():Q(x)
    prob=None
    if 'probability_bounds' in d:
        pb=mapping(d['probability_bounds'],'probability_bounds')
        if set(pb)!=set(ids) or any(not isinstance(b,list) or len(b)!=2 for b in pb.values()):raise ValueError('probability bounds must cover exact scenario set')
        l,u=[Q(pb[i][0]) for i in ids],[Q(pb[i][1]) for i in ids];extremum([0]*len(ids),l,u);prob=(l,u)
    out={};raw={};horizon=None;steps=None
    for p in seq(d['policies'],'policies'):
        pid=ident(p['id'])
        if pid in out:raise ValueError('duplicate policy id')
        rows={}
        for r in seq(p['runs'],'runs'):
            s=ident(r['scenario'])
            if s in rows or s not in ids:raise ValueError('duplicate or unknown scenario')
            rows[s]=r
        if set(rows)!=set(ids):raise ValueError('policy missing scenario')
        seen={};viol=[];unk=[];metrics={};reserves={}
        for s in ids:
            r=rows[s];flows=[Q(x) for x in seq(r['flows'],'flows',False)];horizon=len(flows) if horizon is None else horizon
            if len(flows)!=horizon:raise ValueError('inconsistent ordered cash event grid')
            hist=seq(r['history'],'history',False);act=seq(r['actions'],'actions',False);steps=len(hist) if steps is None else steps
            if len(hist)!=len(act) or len(hist)!=steps:raise ValueError('inconsistent decision grid')
            prior=()
            for t,(h,a) in enumerate(zip(hist,act)):
                h=tuple(ident(z) for z in seq(h,'visible history',False));a=ident(a)
                if h[:len(prior)]!=prior:raise ValueError('history is not cumulative')
                prior=h;key=(t,h)
                if key in seen and seen[key][0]!=a:viol.append({'kind':'ANTICIPATION','stage':t,'scenarios':[seen[key][1],s],'actions':[seen[key][0],a],'declared_history':h})
                else:seen[key]=(a,s)
            m=mapping(r['metrics'],'metrics')
            if set(m)&{'net_cash','reserve_required'}:raise ValueError('reserved metric must be derived from flows')
            m={ident(k):Q(v) if v is not None else None for k,v in m.items()};rr=reserve(flows);m.update(reserve_required=rr,net_cash=sum(flows,Q(0)))
            reserves[s]=rr;metrics[s]=m
            if rr>cap:viol.append({'kind':'RESERVE','scenario':s,'required':rr,'available':cap})
            for k,b in bounds.items():
                val=m.get(k)
                if val is None:unk.append({'scenario':s,'metric':k});continue
                if ('min' in b and val<Q(b['min'])) or ('max' in b and val>Q(b['max'])):viol.append({'kind':'METRIC_BOUND','scenario':s,'metric':k,'value':val,'required':b})
        raw[pid]=metrics;status='INADMISSIBLE' if viol else 'UNRESOLVED' if unk else 'FEASIBLE_IN_DECLARED_LEDGER'
        ranges={};expected={}
        for k in obj:
            a=[metrics[s].get(k) for s in ids]
            ranges[k]=[min(a),max(a)] if None not in a else None
            if prob is not None and None not in a:
                l,u=prob;lo,pl=extremum(a,l,u);hi,ph=extremum(a,l,u,True);expected[k]={'bounds':[lo,hi],'min_probability_witness':pl,'max_probability_witness':ph}
        out[pid]={'status':status,'violations':viol,'unknown_hard_metrics':unk,'worst_initial_reserve':max(reserves.values()),'scenario_metrics':metrics,'objective_ranges':ranges,'expected_ranges':expected}
    eligible=[p for p,x in out.items() if x['status']=='FEASIBLE_IN_DECLARED_LEDGER'];comp=[];dominated=set()
    for a,b in combinations(eligible,2):
        if any(raw[p][s].get(k) is None for p in (a,b) for s in ids for k in obj):
            comp.append({'A':a,'B':b,'pointwise':'UNRESOLVED','expected':'UNRESOLVED' if prob is not None else 'NO_PROBABILITY_MODEL'});continue
        ds={k:[(raw[a][s][k]-raw[b][s][k])*(1 if dr=='max' else -1) for s in ids] for k,dr in obj.items()};state=_pointwise(ds)
        if state=='A_DOMINATES':dominated.add(b)
        if state=='B_DOMINATES':dominated.add(a)
        rec={'A':a,'B':b,'pointwise':state,'paired_differences_oriented_larger_better':ds,'expected':'NO_PROBABILITY_MODEL'}
        if prob is not None:rec['expected'],rec['expected_difference_bounds']=_expect(ds,*prob)
        comp.append(rec)
    return {'scope':'declared finite evaluated ledgers only; histories, scenario pairing, outcome model and resource feasibility require external justification; no causal or market validation','scenario_order':ids,'policies':out,'feasible_set':eligible,'not_proven_pointwise_dominated':[p for p in eligible if p not in dominated],'comparisons':comp}

if __name__=='__main__':cli(evaluate)
