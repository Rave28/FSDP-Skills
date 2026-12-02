#!/usr/bin/env python3
"""Review declared order acceptance records; no payment, legal validity or authority claim."""
import json,hashlib,argparse
from pathlib import Path
from acceptance_contract import validate_receipt

def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()).hexdigest()
def terms_digest(currency,o):return digest({'currency':currency,'terms':o})
def need(x,msg):
 if not x:raise ValueError(msg)
def label(x):return isinstance(x,str) and 0<len(x)<=256 and bool(x.strip())
def integer(x,lo=0,hi=10**9):return type(x) is int and lo<=x<=hi
def unique(pairs):
 r={}
 for k,v in pairs:
  need(k not in r,'Duplicate JSON key');r[k]=v
 return r
def admit(d):
 need(isinstance(d,dict) and set(d)=={'mode','currency','as_of','orders','events'},'Exact input fields required')
 mode=d['mode'];cur=d['currency'];cut=d['as_of'];orders=d['orders'];events=d['events']
 need(mode in ('synthetic','declared_record_review') and label(cur) and integer(cut),'Mode, currency, cutoff')
 need(isinstance(orders,list) and 1<=len(orders)<=100 and isinstance(events,list) and len(events)<=5000,'Order/event bounds')
 ids=set();opps=set();by={}
 for o in orders:
  need(isinstance(o,dict) and set(o)=={'id','opportunity_id','offer_id','revision','price','advance','earliest','due'},'Exact order fields')
  need(all(label(o[k]) for k in ('id','opportunity_id','offer_id','revision')),'Order identity')
  need(o['id'] not in ids and o['opportunity_id'] not in opps,'Duplicate order or opportunity in this single-order-per-opportunity model')
  need(integer(o['price']) and integer(o['advance'],0,o['price']) and integer(o['earliest'],1) and integer(o['due'],o['earliest']),'Price/advance/window')
  ids.add(o['id']);opps.add(o['opportunity_id']);by[o['id']]=[]
 seen=set()
 for e in events:
  need(isinstance(e,dict) and set(e)=={'id','order_id','terms_sha256','kind','observed','available','source','evidence_kind'},'Exact event fields')
  need(label(e['id']) and e['id'] not in seen and label(e['source']) and e['order_id'] in ids,'Event identity/source/order')
  h=e['terms_sha256'];need(isinstance(h,str) and len(h)==64 and all(c in '0123456789abcdef' for c in h),'Terms digest')
  need(e['kind'] in ('accepted','withdrawn','intent','rejected') and e['evidence_kind'] in ('synthetic_fixture','observed_record','reported'),'Event classification')
  need(integer(e['observed']) and integer(e['available'],e['observed']),'Event clock')
  seen.add(e['id']);by[e['order_id']].append(e)
 out=[]
 for o in orders:
  h=terms_digest(cur,o);known=[e for e in by[o['id']] if e['available']<=cut];latest=[]
  status='HELD_NO_AVAILABLE_RECORD'
  if known:
   t=max(e['observed'] for e in known);latest=[e for e in known if e['observed']==t]
   if len({(e['kind'],e['terms_sha256'],e['evidence_kind']) for e in latest})!=1:status='HELD_CONFLICT'
   elif latest[0]['terms_sha256']!=h:status='HELD_TERMS_MISMATCH'
   elif latest[0]['evidence_kind']!=('synthetic_fixture' if mode=='synthetic' else 'observed_record'):status='HELD_EVIDENCE_KIND'
   elif latest[0]['kind']!='accepted':status='HELD_'+latest[0]['kind'].upper()
   else:status='ADMITTED_DECLARED_ACCEPTANCE'
  out.append({'terms':o,'terms_sha256':h,'status':status,'event_ids':sorted(e['id'] for e in latest)})
 receipt={'status':'DECLARED_ACCEPTANCE_READY' if all(r['status']=='ADMITTED_DECLARED_ACCEPTANCE' for r in out) else 'HELD_INPUT','scope':mode,'authority':'NOT_GRANTED','currency':cur,'as_of':cut,'input_sha256':digest(d),'orders':out}
 validate_receipt(receipt)
 return receipt
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('input',type=Path);a=p.parse_args()
 try:
  need(a.input.stat().st_size<=4_000_000,'Input too large');print(json.dumps(admit(json.loads(a.input.read_text(),object_pairs_hook=unique)),ensure_ascii=False,sort_keys=True,indent=2));return 0
 except (ValueError,TypeError,KeyError,OSError) as e:print(json.dumps({'status':'INVALID_INPUT','reason':str(e)}));return 2
if __name__=='__main__':raise SystemExit(main())
