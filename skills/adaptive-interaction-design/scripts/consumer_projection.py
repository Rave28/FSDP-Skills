"""Current-consumer view of admitted integer-scalar evidence.
Adapt the ESCD/XA shared-scalar operation to a narrow, dependency-free AID
view. Optional FEK/1 plans multi-query unresolved rows; no I/O or admission.
Bounds, full semantic row pins and contracts are reviewed by the domain owner.
"""
import copy
from cognitive_workspace import digest, need, pin, is_text


def _hold(status,**kw):return {'status':status,'external_effects':'NONE',**kw}

def _nat(x):return type(x) is int and x>=0

def _range_list(ranges,maximum):
    need(isinstance(ranges,list),'explicit integer ranges')
    pairs=[]
    for r in ranges:
        need(isinstance(r,list) and len(r)==2 and all(_nat(x) for x in r) and r[0]<=r[1]<=maximum,'target range')
        pairs.append(r)
    out=[]
    for a,b in sorted(pairs):
        if out and a<=out[-1][1]+1:out[-1][1]=max(b,out[-1][1])
        else:out.append([a,b])
    return out


def _validate(c,active,max_rows):
    need(isinstance(c,dict) and set(c)=={'schema','source','scalar','unit','maximum','rows','targets'} and type(c['schema']) is int and c['schema']==1,'case schema')
    need(isinstance(c['source'],dict) and set(c['source'])=={'family','revision'} and is_text(c['source']['family']) and pin(c['source']['revision']),'source identity')
    need(is_text(c['scalar']) and is_text(c['unit']) and _nat(c['maximum']),'scalar contract')
    need(isinstance(c['rows'],dict) and 0<len(c['rows'])<=4096 and all(map(is_text,c['rows'])),'complete finite offered row domain')
    for row in c['rows'].values():
        need(isinstance(row,dict) and set(row)=={'semantic_pin','bounds','support_pin'} and pin(row['semantic_pin']),'row identity')
        b=row['bounds']; s=row['support_pin']
        need((b is None and s is None) or (isinstance(b,list) and len(b)==2 and all(_nat(x) for x in b) and b[0]<=b[1]<=c['maximum'] and pin(s)),'admitted nonempty bounds or unknown')
    need(isinstance(c['targets'],dict) and isinstance(active,list) and 0<len(active)<=64 and all(map(is_text,active)) and len(set(active))==len(active) and set(active)<=set(c['targets']),'current targets')
    need(max_rows is None or _nat(max_rows),'row limit')
    selected={}
    for k in sorted(active):
        t=c['targets'][k];need(isinstance(t,dict) and set(t)=={'scalar','unit','ranges'},'target contract')
        if t['scalar']!=c['scalar'] or t['unit']!=c['unit']:return None
        selected[k]=_range_list(t['ranges'],c['maximum'])
    digest(c);return selected


def _row(c,k):
    r=c['rows'][k]
    # Includes proof identity: do not reuse an atom across a withdrawn support.
    return digest({'row':r,'scalar':c['scalar'],'unit':c['unit'],'maximum':c['maximum']})


def _tri(bounds,ranges):
    a,b=bounds
    if any(l<=a and b<=h for l,h in ranges):return 'PROVED_TRUE'
    if not any(a<=h and l<=b for l,h in ranges):return 'PROVED_FALSE'
    return 'UNKNOWN'


def project(c,active,*,use_fek=False,max_rows=None):
    """Return a three-valued view and exact union of unresolved record requests.
    Direct is the default. FEK is optional and only used for an unresolved
    multi-target batch. max_rows limits a plan, not authorization to read.
    """
    try:
        sel=_validate(c,active,max_rows)
        if sel is None:return _hold('HOLD_CONSUMER_CONTRACT',detail='new scalar/unit needs reviewed support')
        rows=sorted(c['rows']);results={};needs={}
        for k,ranges in sel.items():
            states={i:_tri(c['rows'][i]['bounds'] or [0,c['maximum']],ranges) for i in rows}
            results[k]={'states':states,'proved_true':sum(v=='PROVED_TRUE' for v in states.values()),'proved_false':sum(v=='PROVED_FALSE' for v in states.values()),'unknown':sum(v=='UNKNOWN' for v in states.values())}
            for i,s in states.items():
                if s=='UNKNOWN':needs.setdefault(i,[]).append(k)
        order=sorted(needs);planned=order if max_rows is None else order[:max_rows]
        mode='DIRECT_SUFFICIENT' if not needs else 'DIRECT_UNION_PLAN'
        if needs and use_fek and len(sel)>1:
            # The original FEK/PORT is reused, not a second kernel. Each atom
            # represents the whole range union on ONE scalar, preserving dependence.
            from evidence_kernel import Domain,Evidence,Bounds,atom,sha
            from fek_port import invoke,SCHEMA
            evaluator='scalar-range-v1:'+digest([c['scalar'],c['unit'],c['maximum']])
            dom=Domain(c['source']['family'],c['source']['revision'],tuple((k,_row(c,k)) for k in rows));e=Evidence(dom,evaluator)
            queries=[];ids={}
            for k,ranges in sel.items():
                a=digest([evaluator,ranges]);ids.setdefault(a,[]).append(k)
                s=results[k]['states'];lo=sum(1<<i for i,key in enumerate(rows) if s[key]=='PROVED_TRUE');hi=sum(1<<i for i,key in enumerate(rows) if s[key]!='PROVED_FALSE');e.admit(a,Bounds(lo,hi));queries.append({'id':k,'expression':atom(a)})
            packet=e.dump();p,_=invoke({'schema':SCHEMA,'operation':'plan','domain_pin':dom.pin,'evaluator':evaluator,'queries':queries,'max_rows':max_rows},domain=dom,evaluator=evaluator,packet=packet,expected_packet_sha=sha(packet))
            observed={r['id']:sorted({k for a in r['atoms'] for k in ids[a] if results[k]['states'][r['id']]=='UNKNOWN'}) for r in p['detail']['requests']}
            need(observed=={i:needs[i] for i in planned},'FEK/consumer plan mismatch')
            mode='FEK_PLAN'
        requests=[{'id':k,'semantic_pin':c['rows'][k]['semantic_pin'],'support_pin':c['rows'][k]['support_pin'],'row_binding':_row(c,k),'targets':needs[k]} for k in planned]
        body={'status':'CURRENT_CONSUMER_VIEW','source':copy.deepcopy(c['source']),'case_sha256':digest(c),'active':sorted(active),'max_rows':max_rows,'mode':mode,'results':results,'requests':requests,'unresolved_rows':len(order),'external_effects':'NONE'}
        return {**body,'view_sha256':digest(body)}
    except (ValueError,TypeError,KeyError,AttributeError,OverflowError) as e:return _hold('HOLD_INVALID_INPUT',detail=str(e))


def refine(c,expected,observations,active):
    """Admit already reviewed exact observations into a NEW local view only.
    expected must be independently retained; observations are not inferred reads.
    Require exact complete requested row set, current target and source; reject
    inconsistent bounds atomically. Preserve the input case and old receipt.
    """
    try:
        need(isinstance(expected,dict) and expected['status']=='CURRENT_CONSUMER_VIEW' and expected['view_sha256']==digest({k:v for k,v in expected.items() if k!='view_sha256'}),'expected view')
        fresh=project(c,active,use_fek=expected['mode']=='FEK_PLAN',max_rows=expected['max_rows'])
        if fresh!=expected:return _hold('HOLD_STALE_REQUEST')
        req={r['id']:r for r in expected['requests']}
        need(isinstance(observations,dict) and set(observations)==set(req),'complete requested row set')
        w=copy.deepcopy(c)
        for k,o in observations.items():
            need(isinstance(o,dict) and set(o)=={'semantic_pin','value','receipt_sha256'} and o['semantic_pin']==req[k]['semantic_pin'] and pin(o['receipt_sha256']) and _nat(o['value']),'observation binding')
            lo,hi=c['rows'][k]['bounds'] or [0,c['maximum']];need(lo<=o['value']<=hi,'observation contradicts admitted bound')
            w['rows'][k]['bounds']=[o['value'],o['value']];w['rows'][k]['support_pin']=o['receipt_sha256']
        view=project(w,active,use_fek=expected['mode']=='FEK_PLAN')
        need(view['status']=='CURRENT_CONSUMER_VIEW','new view invalid')
        return {'status':'REFINED_VIEW','parent_view_sha256':expected['view_sha256'],'case':w,'view':view,'external_effects':'NONE'}
    except (ValueError,TypeError,KeyError,AttributeError,OverflowError) as e:return _hold('HOLD_INVALID_REFINEMENT',detail=str(e))


def rebind_bounds(previous,current,admitted_old_supports):
    """Propose selective reuse of old bound receipts, not implicit admission.
    The independently supplied map must say which old supports remain sound
    under the new source revision and same scalar/semantic input. New/changed
    rows and withdrawn supports stay unknown; never erase current evidence.
    """
    try:
        # Empty target selections are not an execution; validate row structure
        # using an explicit domain-wide predicate, independently of old goals.
        def checked(c):
            probe=copy.deepcopy(c);probe['targets']={'_scope':{'scalar':c['scalar'],'unit':c['unit'],'ranges':[[0,c['maximum']]]}}
            _validate(probe,['_scope'],None)
        checked(previous);checked(current)
        if any(previous[k]!=current[k] for k in ('scalar','unit','maximum')) or previous['source']['family']!=current['source']['family']:
            return _hold('HOLD_CONSUMER_CONTRACT')
        need(isinstance(admitted_old_supports,dict) and set(admitted_old_supports)<=set(current['rows']) and all(pin(v) for v in admitted_old_supports.values()),'current reviewed support map')
        w=copy.deepcopy(current);retained=[];conflicts=[];unavailable=[]
        for k,r in sorted(current['rows'].items()):
            o=previous['rows'].get(k)
            if not o or o['bounds'] is None or o['semantic_pin']!=r['semantic_pin'] or admitted_old_supports.get(k)!=o['support_pin']:
                if r['bounds'] is None:unavailable.append(k)
                continue
            if r['bounds'] is None:
                w['rows'][k]=copy.deepcopy(o);retained.append(k)
            elif max(r['bounds'][0],o['bounds'][0])>min(r['bounds'][1],o['bounds'][1]):conflicts.append(k)
        if conflicts:return _hold('HOLD_SUPPORT_CONFLICT',rows=conflicts)
        return {'status':'REVIEWED_REUSE_PROPOSAL','case':w,'retained':retained,'unknown_without_retained_support':unavailable,
                'previous_case_sha256':digest(previous),'current_case_sha256':digest(current),'proposal_sha256':digest(w),'external_effects':'NONE'}
    except (ValueError,TypeError,KeyError,AttributeError,OverflowError) as e:return _hold('HOLD_INVALID_INPUT',detail=str(e))
