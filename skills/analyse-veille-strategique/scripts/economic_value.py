"""Exact declared unit-economics and same-world multi-objective comparisons.

Inputs are explicitly declared, not estimated demand or verified accounts.
Never substitute monetary advantage for protected quality or capability.
"""
from fractions import Fraction
from math import ceil
from decision_math import rational


def _id(x):return isinstance(x,str) and bool(x.strip())
def _nat(x):return type(x) is int and x>=0


def unit_economics(m):
    """One-period constant-unit model; all quantities and costs are explicit.

    Repeat orders are orders with no new-acquisition charge in this model,
    not assumed retention or buyers. Delivery cost includes the declared
    complete average delivery/rework burden. Fixed/acquisition/extra costs
    must not be included again. No working-capital, tax or accounting claim.
    """
    fields={'quantity','capacity','repeat_orders','net_per_order','delivery_cost_per_order','extra_cost_per_order','fixed_cost','acquisition_cost_per_new_order','target_margin'}
    optional={'source_id','revision','scope'}
    if not isinstance(m,dict) or not fields|{'evidence_class'}<=m.keys() or set(m)-fields-optional-{'evidence_class'}:raise ValueError('explicit unit model fields required')
    if m['evidence_class'] not in ('scenario','declared_observed'):raise ValueError('state evidence class')
    if m['evidence_class']=='declared_observed' and not all(_id(m.get(x)) for x in optional):raise ValueError('declared observed input needs source, revision and scope')
    missing=sorted(k for k in fields if m[k] is None)
    if missing:return {'status':'UNKNOWN_INPUTS','missing':missing,'evidence_class':m['evidence_class']}
    q,cap,repeat=(m[k] for k in ('quantity','capacity','repeat_orders'))
    if not all(_nat(x) for x in (q,cap,repeat)) or repeat>q:raise ValueError('invalid integer quantities or repeat count')
    money={k:rational(m[k]) for k in fields-{'quantity','capacity','repeat_orders'}}
    if any(v<0 for v in money.values()) or money['target_margin']>1:raise ValueError('nonnegative amounts and target_margin in [0,1] required')
    if q>cap:return {'status':'INFEASIBLE_DECLARED_CAPACITY','quantity':q,'capacity':cap,'evidence_class':m['evidence_class']}
    net,cost,extra,fixed,cac,target=(money[k] for k in ('net_per_order','delivery_cost_per_order','extra_cost_per_order','fixed_cost','acquisition_cost_per_new_order','target_margin'))
    margin_amount=net-cost-extra;result=q*margin_amount-fixed-cac*(q-repeat)
    if cac==0:minimum=0 if result>=0 else None
    else:
        need=max(0,ceil((fixed-q*(margin_amount-cac))/cac))
        minimum=need if need<=q else None
    return {'status':'DECLARED_MODEL_RESULT','evidence_class':m['evidence_class'],
            'quantity':q,'capacity':cap,'repeat_orders':repeat,'new_orders':q-repeat,
            'contribution_per_order':str(margin_amount),
            'delivery_margin':str(margin_amount/net) if q and net>0 else None,
            'result_after_declared_costs':str(result),
            'min_repeat_orders_for_nonnegative_result':minimum,
            'extra_cost_headroom_at_margin':str(net*(1-target)-cost-extra) if q and net>0 else None,
            'extra_cost_headroom_at_break_even_per_order':str(result/q) if q else None,
            'scope':'conditional exact arithmetic on declared constant-unit values, not cash-flow sufficiency, demand, audited profit or investment authorization'}


def paired_value(m):
    """Compare signed improvements over the same declared world rows.

    Keep objective units separate. A missing objective or protected quality
    blocks a global dominance claim. This does not infer individual causal
    effects, population demand or utility weights.
    """
    if not isinstance(m,dict) or set(m)!={'objectives','worlds'} or not isinstance(m['objectives'],dict) or not m['objectives'] or not isinstance(m['worlds'],list) or not m['worlds']:raise ValueError('explicit objectives and nonempty paired worlds required')
    obj=m['objectives'];worlds=m['worlds']
    if any(not _id(k) or not isinstance(v,dict) or set(v)!={'sense','unit'} or v['sense'] not in ('min','max') or not _id(v['unit']) for k,v in obj.items()):raise ValueError('objective sense and unit required')
    ranges={k:[] for k in obj};missing=[];unqualified=[];fail=[];seen=set()
    for w in worlds:
        if not isinstance(w,dict) or set(w)!={'id','comparable','baseline_quality','candidate_quality','baseline','candidate'} or not _id(w['id']) or w['id'] in seen or type(w['comparable']) is not bool:raise ValueError('invalid paired world')
        seen.add(w['id'])
        if any(w[x] not in ('PASS','FAIL','UNKNOWN') for x in ('baseline_quality','candidate_quality')):raise ValueError('explicit protected quality status required')
        for k in ('baseline','candidate'):
            if not isinstance(w[k],dict) or set(w[k])!=set(obj):raise ValueError('all objectives must be declared (null for unknown)')
        if w['candidate_quality']=='FAIL':fail.append(w['id'])
        if not w['comparable'] or w['baseline_quality']!='PASS' or w['candidate_quality']!='PASS':
            unqualified.append(w['id']);continue
        for k,o in obj.items():
            a,b=w['baseline'][k],w['candidate'][k]
            if a is None or b is None:missing.append([w['id'],k]);continue
            a,b=rational(a),rational(b);delta=b-a if o['sense']=='max' else a-b
            ranges[k].append((delta,w['id']))
    out={}
    for k,rows in ranges.items():
        if rows:
            low=min(rows);high=max(rows)
            out[k]={'unit':obj[k]['unit'],'min_improvement':str(low[0]),'max_improvement':str(high[0]),'min_world':low[1],'max_world':high[1],'paired_rows':len(rows),'declared_worlds':len(worlds)}
    status='PROTECTED_OUTCOME_NOT_MET' if fail else 'UNRESOLVED_COMPARABILITY' if unqualified else 'UNRESOLVED_MISSING' if missing else 'COMPLETE_DECLARED_PAIRS'
    complete=status=='COMPLETE_DECLARED_PAIRS'
    candidate=all(min(v)[0]>=0 for v in ranges.values()) if complete else None
    baseline=all(max(v)[0]<=0 for v in ranges.values()) if complete else None
    return {'status':status,'candidate_weakly_dominates':candidate,'baseline_weakly_dominates':baseline,
            'candidate_improves_somewhere':any(max(v)[0]>0 for v in ranges.values()) if complete else None,
            'ranges':out,'missing':missing,'unqualified_worlds':unqualified,'failed_protected_worlds':fail,
            'scope':'paired declared worlds and separate units; no weights, probability, demand or causal attribution'}
