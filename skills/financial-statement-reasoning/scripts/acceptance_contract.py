"""W034 exact declared receipt projection contract, shared by producer/consumer.
Does not authenticate the source input or infer event truth from its identifiers.
"""
import hashlib,json,re

ORDER_FIELDS={'id','opportunity_id','offer_id','revision','price','advance','earliest','due'}
ROW_FIELDS={'terms','terms_sha256','status','event_ids'}
RECEIPT_FIELDS={'status','scope','authority','currency','as_of','input_sha256','orders'}
ADMITTED='ADMITTED_DECLARED_ACCEPTANCE'
HELD={'HELD_NO_AVAILABLE_RECORD','HELD_CONFLICT','HELD_TERMS_MISMATCH','HELD_EVIDENCE_KIND','HELD_WITHDRAWN','HELD_INTENT','HELD_REJECTED'}

def require(ok,msg):
    if not ok:raise ValueError(msg)
def label(v):return isinstance(v,str) and 0<len(v)<=256 and bool(v.strip())
def integer(v,lo=0,hi=10**9):return type(v) is int and lo<=v<=hi
def sha(v):return isinstance(v,str) and re.fullmatch('[0-9a-f]{64}',v) is not None
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()).hexdigest()

def validate_receipt(r):
    require(isinstance(r,dict) and set(r)==RECEIPT_FIELDS,'Exact acceptance receipt fields required')
    require(r['scope'] in ('synthetic','declared_record_review') and r['authority']=='NOT_GRANTED','Receipt scope/authority')
    require(label(r['currency']) and integer(r['as_of']) and sha(r['input_sha256']),'Receipt currency, cutoff or input digest')
    require(isinstance(r['orders'],list) and 1<=len(r['orders'])<=100,'Receipt order count')
    ids=set();opps=set();events=set();all_admitted=True
    for row in r['orders']:
        require(isinstance(row,dict) and set(row)==ROW_FIELDS,'Exact receipt row fields required')
        o=row['terms']
        require(isinstance(o,dict) and set(o)==ORDER_FIELDS,'Exact order fields required')
        require(all(label(o[k]) for k in ('id','opportunity_id','offer_id','revision')),'Order identity')
        require(o['id'] not in ids and o['opportunity_id'] not in opps,'Duplicate order/opportunity')
        ids.add(o['id']);opps.add(o['opportunity_id'])
        require(integer(o['price']) and integer(o['advance'],0,o['price']) and integer(o['earliest'],1) and integer(o['due'],o['earliest']),'Price/advance/window')
        require(row['terms_sha256']==digest({'currency':r['currency'],'terms':o}),'Terms digest mismatch')
        status=row['status'];require(isinstance(status,str) and (status==ADMITTED or status in HELD),'Unknown receipt row status')
        ee=row['event_ids'];require(isinstance(ee,list) and len(ee)<=5000 and all(label(e) for e in ee),'Invalid event IDs')
        require(ee==sorted(ee) and len(ee)==len(set(ee)) and not events.intersection(ee),'Noncanonical or reused event identity')
        events.update(ee);require(len(events)<=5000,'Event count exceeds producer contract')
        require((not ee)==(status=='HELD_NO_AVAILABLE_RECORD'),'Status/event availability mismatch')
        if status=='HELD_CONFLICT':require(len(ee)>=2,'Conflicting records need at least two event IDs')
        all_admitted &= status==ADMITTED
    require(r['status']==('DECLARED_ACCEPTANCE_READY' if all_admitted else 'HELD_INPUT'),'Receipt summary inconsistent with rows')
