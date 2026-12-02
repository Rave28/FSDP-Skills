#!/usr/bin/env python3
"""Exact small shared order/delivery/cash witness with nonanticipative policies.
All observations, transactions and authority are declared/modelled, not live.
"""
import argparse,json,hashlib
from pathlib import Path
from dataclasses import dataclass
from statements import run as ledger
from acceptance_contract import validate_receipt

def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()).hexdigest()
def require(b,m):
 if not b:raise ValueError(m)
def integer(v,lo=0,hi=10**9):return type(v) is int and lo<=v<=hi
def label(v):return isinstance(v,str) and 0<len(v)<=256 and bool(v.strip())
def unique(pairs):
 r={}
 for k,v in pairs:require(k not in r,'Duplicate JSON key');r[k]=v
 return r
@dataclass(frozen=True)
class State:
 cash:int
 done:tuple
 paid:tuple
 locked:tuple
 pending:tuple # (order index, future start-boundary due, amount); due hidden

def analyze(d):
 require(isinstance(d,dict) and set(d)=={'acceptance','acceptance_sha256','horizon','opening_free_cash','costs','worlds'},'Exact model fields')
 r=d['acceptance'];require(digest(r)==d['acceptance_sha256'],'Pinned acceptance digest mismatch')
 validate_receipt(r)
 require(isinstance(r,dict) and r.get('scope') in ('synthetic','declared_record_review') and r.get('authority')=='NOT_GRANTED','Receipt scope/authority')
 header={'scope':'CONDITIONAL_FINITE_SINGLE_CREW_MODEL','acceptance_scope':r['scope'],'authority':'NOT_GRANTED','input_sha256':digest(d),'acceptance_sha256':d['acceptance_sha256']}
 if r.get('status')=='HELD_INPUT':return {**header,'status':'HELD_ACCEPTANCE'}
 require(r.get('status')=='DECLARED_ACCEPTANCE_READY' and label(r.get('currency')) and integer(r.get('as_of')),'Acceptance receipt status')
 H=d['horizon'];B=d['opening_free_cash'];require(integer(H,1,6) and integer(B,0,6*10**9),'Horizon or opening cash')
 rows=r['orders'];require(isinstance(rows,list) and 1<=len(rows)<=6,'1..6 required orders')
 orders=[];ids=[];opps=set()
 for x in rows:
  o=x['terms'];require(x['status']=='ADMITTED_DECLARED_ACCEPTANCE' and x['terms_sha256']==digest({'currency':r['currency'],'terms':o}) and isinstance(x['event_ids'],list) and len(x['event_ids'])>0 and all(label(z) for z in x['event_ids']),'Unbound order')
  require(set(o)=={'id','opportunity_id','offer_id','revision','price','advance','earliest','due'} and all(label(o[k]) for k in ('id','opportunity_id','offer_id','revision')),'Order fields')
  require(o['id'] not in ids and o['opportunity_id'] not in opps,'Duplicate order/opportunity')
  require(integer(o['price']) and integer(o['advance'],0,o['price']) and integer(o['earliest'],1,H) and integer(o['due'],o['earliest'],H),'Price/advance/window')
  ids.append(o['id']);opps.add(o['opportunity_id']);orders.append(o)
 n=len(ids);ix={k:i for i,k in enumerate(ids)};costs=d['costs'];require(isinstance(costs,dict) and set(costs)==set(ids) and all(integer(v) for v in costs.values()),'Exact nonnegative cost coverage')
 c=tuple(costs[k] for k in ids);worlds=d['worlds'];require(isinstance(worlds,list) and 1<=len(worlds)<=8,'1..8 declared worlds')
 names=set()
 for w in worlds:
  require(set(w)=={'id','available','advances','lags'} and label(w['id']) and w['id'] not in names,'World fields or duplicate identity');names.add(w['id'])
  require(isinstance(w['available'],list) and len(w['available'])==H,'Availability horizon')
  for a in w['available']:require(isinstance(a,list) and len(a)==len(set(a)) and set(a)<=set(ids),'Unknown/duplicate available order')
  require(set(w['advances'])==set(ids) and set(w['lags'])==set(ids),'World order coverage')
  for k in ids:
   a=w['advances'][k];require(set(a)=={'at','locked'} and (a['at'] is None or integer(a['at'],0,H-1)) and type(a['locked']) is bool and integer(w['lags'][k],0,H),'Receipt schedule')
   require(a['at'] is None or orders[ix[k]]['advance']>0,'Zero advance event must be absent')
   require(a['at'] is not None or not a['locked'],'Absent advance cannot be locked')
 all_done=(True,)*n
 def initial(b):return State(b,(False,)*n,(0,)*n,(0,)*n,())
 def before(t,s,w,emit=None):
  cash=s.cash;paid=list(s.paid);locked=list(s.locked);pending=[]
  for j,due,amt in s.pending:
   if due<=t:
    cash+=amt
    if emit:emit(t,ids[j]+'-settle',{'cash_free':amt,'receivable':-amt})
   else:pending.append((j,due,amt))
  for j,o in enumerate(orders):
   a=w['advances'][ids[j]]
   if a['at']==t and not s.done[j]:
    amt=o['advance'];paid[j]=amt
    if a['locked']:locked[j]=amt
    else:cash+=amt
    if emit:emit(t,ids[j]+'-advance',{'cash_locked' if a['locked'] else 'cash_free':amt,'contract_liability':-amt})
  return State(cash,s.done,tuple(paid),tuple(locked),tuple(pending))
 def obs(t,s,w):
  outstanding=[0]*n
  for j,due,amt in s.pending:outstanding[j]+=amt
  # No future schedule, lag, hidden world ID, or promised (unreceived) advance.
  return (tuple(sorted(w['available'][t])),s.cash,s.done,s.paid,s.locked,tuple(outstanding))
 def observe(t,s,w):
  a,b,dn,p,l,r=obs(t,s,w);return dict(available=list(a),free_cash=b,completed=[k for k,v in zip(ids,dn) if v],advances_received=dict(zip(ids,p)),restricted_by_order=dict(zip(ids,l)),receivable_by_order=dict(zip(ids,r)))
 def step(t,s,w,action,emit=None):
  cash=s.cash;done=list(s.done);locked=list(s.locked);pending=list(s.pending)
  if action is not None:
   j=ix[action];o=orders[j]
   if done[j] or action not in w['available'][t] or not o['earliest']<=t+1<=o['due'] or cash<c[j]:return None
   cash-=c[j]
   if emit:emit(t,action+'-start',{'wip':c[j],'cash_free':-c[j]})
   if emit:emit(t,action+'-cost',{'expense':c[j],'wip':-c[j]})
   residual=o['price']-s.paid[j]
   if emit:emit(t,action+'-delivery',{'contract_liability':s.paid[j],'receivable':residual,'revenue':-o['price']})
   if locked[j]:
    cash+=locked[j]
    if emit:emit(t,action+'-release',{'cash_free':locked[j],'cash_locked':-locked[j]})
    locked[j]=0
   if residual:
    lag=w['lags'][action]
    if lag==0:
     cash+=residual
     if emit:emit(t,action+'-settle',{'cash_free':residual,'receivable':-residual})
    else:pending.append((j,t+lag,residual))
   done[j]=True
  if any(not done[j] and orders[j]['due']<=t+1 for j in range(n)):return None
  if sum(not b for b in done)>H-t-1:return None
  return State(cash,tuple(done),s.paid,tuple(locked),tuple(sorted(pending)))
 # Exact nonanticipative feasibility: each observation cell must have a common
 # action, whose successors are all viable. Full past histories remain separated.
 def solve(ws,b,adaptive):
  count=0
  def rec(t,items):
   nonlocal count;count+=1
   if count>250000:raise ValueError('Declared search bound exceeded; no feasibility verdict')
   if t==H:return [] if all(s.done==all_done for _,s in items) else None
   groups={}
   for w,s in items:
    s=before(t,s,w);key=obs(t,s,w) if adaptive else None;groups.setdefault(key,[]).append((w,s))
   branches=[]
   for key,g in sorted(groups.items(),key=lambda kv:repr(kv[0])):
    success=False
    for action in [*sorted(ids),None]:
     nxt=[]
     for w,s in g:
      z=step(t,s,w,action)
      if z is None:break
      nxt.append((w,z))
     if len(nxt)!=len(g):continue
     continuation=rec(t+1,nxt)
     if continuation is not None:
      branches.append({'observation':observe(t,g[0][1],g[0][0]) if adaptive else None,'action':action,'next':continuation});success=True;break
    if not success:return None
   return branches
  return rec(0,[(w,initial(b)) for w in ws])
 upper=max(B,sum(c))
 def minimum(ws,adaptive):
  if solve(ws,upper,adaptive) is None:return None
  lo=-1;hi=upper
  while hi-lo>1:
   mid=(lo+hi)//2
   if solve(ws,mid,adaptive) is None:lo=mid
   else:hi=mid
  return hi
 adaptive_min=minimum(worlds,True);fixed_min=minimum(worlds,False)
 current=solve(worlds,B,True);fixed=solve(worlds,B,False)
 # Rebuild the actual same-witness journal from the selected policy, rather than
 # derive profit and cash from a separate favorable schedule.
 def replay(w,policy,opening):
  tx=[];events=[];balances={'cash_free':opening,'cash_locked':0,'contract_liability':0,'receivable':0,'wip':0,'revenue':0,'expense':0};schedule=[]
  def emit(t,name,p):
   p={k:v for k,v in p.items() if v}
   if not p:return
   require(sum(p.values())==0,'Journal imbalance')
   for k,v in p.items():balances[k]+=v
   tx.append({'id':name,'day':t,'postings':p,'cash_class':'operating' if p.get('cash_free',0)+p.get('cash_locked',0) else 'none'})
   events.append({'slot':t+1,'event':name,'free_cash':balances['cash_free'],'restricted_cash':balances['cash_locked'],'receivable':balances['receivable'],'contract_liability':-balances['contract_liability']})
  s=initial(opening)
  for t in range(H):
   s=before(t,s,w,emit);matches=[b for b in policy if b['observation']==observe(t,s,w)];require(len(matches)==1,'Policy observation collision/missing branch');branch=matches[0];a=branch['action'];schedule.append(a);s=step(t,s,w,a,emit);require(s is not None and s.cash==balances['cash_free'] and sum(s.locked)==balances['cash_locked'],'Replay mismatch');policy=branch['next']
  accounts={k:{'kind':kind,**({'cash':True} if k in ('cash_free','cash_locked') else {})} for k,kind in {'cash_free':'asset','cash_locked':'asset','receivable':'asset','wip':'asset','contract_liability':'liability','revenue':'revenue','expense':'expense','equity':'equity'}.items()}
  journal={'accounts':accounts,'opening':{'cash_free':opening,'equity':-opening},'transactions':tx};result=ledger(journal)
  require(s.done==all_done and all(e['free_cash']>=0 for e in events) and result['profit']==sum(o['price']-c[j] for j,o in enumerate(orders)),'Delivery/liquidity/profit contradiction')
  for k,v in balances.items():require(result['closing_debit_positive_balances'][k]==v,'Ledger state mismatch')
  return {'world':w['id'],'schedule':schedule,'events':events,'profit':int(result['profit']),'closing_free_cash':balances['cash_free'],'closing_restricted_cash':balances['cash_locked'],'closing_receivable':balances['receivable'],'closing_contract_liability':-balances['contract_liability'],'journal':journal,'journal_sha256':digest(journal),'ledger_reconciled':True}
 repair=None
 if current is None and adaptive_min is not None:
  candidate=solve(worlds,adaptive_min,True)
  repair={'status':'CONDITIONAL_OPENING_TOPUP_ONLY','opening_free_cash':adaptive_min,'additional_free_cash':adaptive_min-B,'policy':candidate,'replays':[replay(w,candidate,adaptive_min) for w in worlds],'authority':'NOT_GRANTED'}
 status='CONDITIONAL_POLICY_FOUND' if current is not None else 'NO_POLICY_AT_ANY_OPENING_CASH_IN_MODEL' if adaptive_min is None else 'NO_POLICY_AT_OPENING_CASH'
 return {**header,'status':status,'currency':r['currency'],'required_order_ids':ids,'minimum_opening':{'adaptive':adaptive_min,'fixed':fixed_min},'additional_opening_cash':None if adaptive_min is None else max(0,adaptive_min-B),'worldwise_feasible_at_opening':{w['id']:solve([w],B,True) is not None for w in worlds},'policy':current,'fixed_policy':fixed,'replays':[replay(w,current,B) for w in worlds] if current is not None else [],'funding_repair':repair,'limits':'All jobs mandatory; one slot each; known fixed costs/price; supplied finite worlds only. No borrowing, tax, refund, default, partial performance or live effects. Unreceived advance is not cash. End after final slot, future receivables retained.'}
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('input',type=Path);a=p.parse_args()
 try:
  require(a.input.stat().st_size<=4_000_000,'Input too large');print(json.dumps(analyze(json.loads(a.input.read_text(),object_pairs_hook=unique)),ensure_ascii=False,sort_keys=True,indent=2));return 0
 except (ValueError,TypeError,KeyError,IndexError,OSError,AttributeError) as e:print(json.dumps({'status':'INVALID_INPUT_OR_LIMIT','reason':str(e)}));return 2
if __name__=='__main__':raise SystemExit(main())
