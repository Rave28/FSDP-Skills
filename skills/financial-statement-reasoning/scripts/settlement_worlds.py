#!/usr/bin/env python3
"""Bounded exact reconciliation of indivisible receipts against opening receivables.
Consumes a separately admitted full-record projection, not a banking connection.
"""
import argparse
import json
import re
from pathlib import Path
from acceptance_contract import digest, validate_receipt, require, label, integer, sha

FIELDS = {'entity','currency','time_basis','stream_id','opening_at','closing_at',
          'as_of','acceptance','acceptance_sha256','claims','payment_snapshot','coverage'}
PAYMENT_FIELDS = {'amount','currency','eligibility','unapplied'}
CLAIM_FIELDS = {'order_id','terms_sha256','opening_amount','due_at','evidence_id'}
RECORD_FIELDS = {'state','revision','event_at','values','observation_ids','issues','evidence_sha256'}
LIMIT = 20000


def unique(pairs):
    d = {}
    for k, v in pairs:
        require(k not in d, 'Duplicate JSON key')
        d[k] = v
    return d


def reject_constant(_):
    raise ValueError('Nonfinite JSON constant')


def loads(s):
    return json.loads(s, object_pairs_hook=unique, parse_constant=reject_constant)


def allocation_frontier(opening, payments, limit=LIMIT):
    """Exact residual-vector projection; one witness per vector.

    Every payment = (positive amount, eligible claim index tuple, explicit
    unapplied permission). Inputs are validated by reconcile. No splitting,
    refund, overpayment, netting, or history-dependent eligibility.
    Return None on search limit, {} on contradiction.
    """
    states = {tuple(opening): ()}
    for amount, eligible, unapplied in payments:
        nxt = {}
        for v, witness in sorted(states.items()):
            if unapplied:
                nxt.setdefault(v, witness + (-1,))
            for i in eligible:
                if v[i] >= amount:
                    w = list(v)
                    w[i] -= amount
                    nxt.setdefault(tuple(w), witness + (i,))
            if len(nxt) > limit:
                return None
        states = nxt
        if not states:
            break
    return states


def reconcile(d, expected_input_sha256):
    require(isinstance(d,dict) and set(d)==FIELDS,'Exact settlement model fields required')
    identity = digest(d)
    require(sha(expected_input_sha256) and identity==expected_input_sha256,'Current consumer input digest mismatch')
    require(all(label(d[k]) for k in ('entity','currency','time_basis','stream_id')),'Entity/currency/time/stream required')
    start, end, cutoff = (d[k] for k in ('opening_at','closing_at','as_of'))
    require(integer(start) and integer(end,start+1,10**9-1) and integer(cutoff,end),'Invalid period/information cutoff')
    require(d['coverage'] in ('COMPLETE_DECLARED','INCOMPLETE'),'Explicit coverage required')
    receipt = d['acceptance']; validate_receipt(receipt)
    require(d['acceptance_sha256']==digest(receipt),'Acceptance receipt binding mismatch')
    require(receipt['currency']==d['currency'] and receipt['as_of']<=start,'Acceptance currency/opening time mismatch')
    out = {'model_sha256':identity,'authority':'NOT_GRANTED','evidence_regime':receipt['scope'],'scope':'DECLARED_OPENING_RECEIVABLES_AND_INDIVISIBLE_RECEIPTS'}
    if receipt['status']!='DECLARED_ACCEPTANCE_READY':
        return dict(out,status='HELD_ACCEPTANCE')
    orders = {r['terms']['id']:r for r in receipt['orders']}
    claims = d['claims']
    require(isinstance(claims,list) and 1<=len(claims)<=8,'1..8 separately admitted opening claims required')
    seen, evidence = set(), set()
    for c in claims:
        require(isinstance(c,dict) and set(c)==CLAIM_FIELDS,'Exact opening claim fields required')
        k = c['order_id']
        require(label(k) and k in orders and k not in seen,'Invalid or duplicate opening claim order')
        require(c['terms_sha256']==orders[k]['terms_sha256'],'Opening claim terms mismatch')
        require(integer(c['opening_amount'],1,orders[k]['terms']['price']),'Opening amount invalid for declared terms')
        require(integer(c['due_at']) and label(c['evidence_id']) and c['evidence_id'] not in evidence,'Separate claim evidence and due time required')
        seen.add(k); evidence.add(c['evidence_id'])
    claims = sorted(claims,key=lambda c:c['order_id'])
    ids = [c['order_id'] for c in claims]; index={k:i for i,k in enumerate(ids)}
    opening = tuple(c['opening_amount'] for c in claims)
    s = d['payment_snapshot']
    require(isinstance(s,dict) and set(s)=={'query','admitted_sha256','admitted_count','records','active_rows','status','limits'},'Exact declared revision snapshot required')
    q=s['query']
    require(isinstance(q,dict) and set(q)=={'stream_id','time_basis','fields','expected_ids','window','as_of'},'Snapshot query fields')
    require(q['stream_id']==d['stream_id'] and q['time_basis']==d['time_basis'] and q['window']==[start+1,end+1] and type(q['as_of']) is int and q['as_of']==cutoff,'Snapshot period, cutoff or source mismatch')
    require(isinstance(q['fields'],list) and len(q['fields'])==len(PAYMENT_FIELDS) and set(q['fields'])==PAYMENT_FIELDS,'Payment field contract')
    roster=q['expected_ids']; rows=s['records']
    require(isinstance(roster,list) and all(label(k) for k in roster) and len(roster)==len(set(roster)) and len(roster)<=20,'Bounded expected receipt roster')
    require(isinstance(rows,dict) and len(rows)<=20 and all(label(k) for k in rows),'Bounded receipt records')
    require(sha(s['admitted_sha256']) and integer(s['admitted_count']) and isinstance(s['limits'],str),'Snapshot evidence metadata')
    issues=[];active=[];payout=[];cash=[];seen_observations=set()
    if d['coverage']!='COMPLETE_DECLARED': issues.append('COVERAGE_NOT_ADMITTED')
    if set(roster)!=set(rows): issues.append('ROSTER_MISMATCH')
    for k,r in sorted(rows.items()):
        require(isinstance(r,dict) and set(r)==RECORD_FIELDS,'Snapshot record fields')
        st=r['state']; require(st in ('ACTIVE','RETRACTED','OUTSIDE_WINDOW','UNRESOLVED','NOT_OBSERVED'),'Unknown record state')
        require(sha(r['evidence_sha256']) and isinstance(r['observation_ids'],list) and all(label(i) for i in r['observation_ids']) and len(set(r['observation_ids']))==len(r['observation_ids']) and isinstance(r['issues'],list),'Record evidence metadata')
        require(not seen_observations.intersection(r['observation_ids']),'Observation reused across logical receipts')
        seen_observations.update(r['observation_ids'])
        if st in ('UNRESOLVED','NOT_OBSERVED'):
            issues.append(f'{st}:{k}');continue
        require(integer(r['revision'],1) and r['observation_ids'] and not r['issues'],'Admitted record revision/evidence required')
        if st=='RETRACTED':
            require(r['event_at'] is None and r['values'] is None,'Invalid retraction');continue
        require(integer(r['event_at'],0,cutoff),'Invalid admitted event clock')
        if st=='OUTSIDE_WINDOW':
            require(not start<r['event_at']<=end,'In-window row marked outside');continue
        require(start<r['event_at']<=end,'Active event outside fixed period')
        v=r['values'];require(isinstance(v,dict) and set(v)==PAYMENT_FIELDS and all(isinstance(x,str) for x in v.values()),'Exact string payment fields')
        require(v['currency']==d['currency'],'Payment currency mismatch')
        require(re.fullmatch('[1-9][0-9]{0,9}',v['amount']) is not None,'Positive canonical integer amount required')
        amt=int(v['amount']);require(integer(amt,1),'Payment amount bound')
        eligibility=loads(v['eligibility']);require(isinstance(eligibility,dict),'Exact candidate claim mapping required')
        require(all(k2 in index and h==claims[index[k2]]['terms_sha256'] for k2,h in eligibility.items()),'Payment candidate terms mismatch')
        require(v['unapplied'] in ('true','false'),'Explicit unapplied flag')
        free=v['unapplied']=='true'
        require(bool(eligibility) or free,'No admitted allocation destination')
        active.append(dict(record_id=k,event_at=r['event_at'],values=v))
        payout.append((amt,tuple(index[j] for j in sorted(eligibility)),free))
        cash.append(dict(id=k,at=r['event_at'],amount=amt))
    require(s['admitted_count']==len(seen_observations),'Admitted occurrence count mismatch')
    require(s['active_rows']==active,'Active projection disagrees with record states')
    require(s['status']==('UNRESOLVED_RECORDS' if any(r['state']=='UNRESOLVED' for r in rows.values()) else 'AS_OF_PROJECTION'),'Snapshot status inconsistent')
    total=sum(p['amount'] for p in cash)
    # The semantic content intentionally excludes as-of and provenance. A new
    # as-of receipt still has a different model digest; do not reuse it.
    out.update(observed_receipts=total,payment_snapshot_sha256=digest(s),
               cash_content_sha256=digest({'entity':d['entity'],'currency':d['currency'],'time_basis':d['time_basis'],'stream_id':d['stream_id'],'window':[start+1,end+1],'coverage_issues':issues,'cash':cash}))
    if issues:
        return dict(out,status='HELD_COVERAGE',issues=issues)
    f=allocation_frontier(opening,payout)
    if f is None: return dict(out,status='SEARCH_LIMIT',limit=LIMIT)
    if not f: return dict(out,status='INCONSISTENT')
    rem=sorted(f);initial=sum(opening);totals=[sum(v) for v in rem]
    unapplied=[total-initial+t for t in totals]
    cases={}
    for i,c in enumerate(claims):
        lo,hi=min(v[i] for v in rem),max(v[i] for v in rem)
        status='SETTLED_IN_ALL' if hi==0 else ('OPEN_IN_ALL' if lo>0 else 'ALLOCATION_UNRESOLVED')
        cases[ids[i]]={'state':status,'remaining_range':[lo,hi],'due_by_close':c['due_at']<=end,
                      'guaranteed_due_amount':lo if c['due_at']<=end else 0,
                      'review_allocation':lo!=hi}
    witnesses=[{'remaining':list(v),'allocation':{p['id']:(None if i==-1 else ids[i]) for p,i in zip(cash,f[v])}} for v in rem]
    return dict(out,status='EXACT_DECLARED_RECONCILIATION',order_ids=ids,opening_receivables=initial,
                remaining_vectors=[list(v) for v in rem],total_remaining_range=[min(totals),max(totals)],
                unapplied_range=[min(unapplied),max(unapplied)],case_decisions=cases,witnesses=witnesses,
                limits='Exact only for separately admitted opening claims, complete declared receipt roster, indivisible positive receipts and per-receipt eligible sets. Not full histories, probabilities, accounting compliance, source authentication, bank balance, or action permission.')


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('model',type=Path);p.add_argument('--input-sha256',required=True);a=p.parse_args()
    try:
        require(a.model.stat().st_size<=4_000_000,'Input too large')
        print(json.dumps(reconcile(loads(a.model.read_text()),a.input_sha256),sort_keys=True,indent=2));return 0
    except (ValueError,TypeError,KeyError,AttributeError,OSError,RecursionError) as e:
        print(json.dumps({'status':'INVALID_INPUT','reason':str(e)}));return 2

if __name__=='__main__':raise SystemExit(main())
