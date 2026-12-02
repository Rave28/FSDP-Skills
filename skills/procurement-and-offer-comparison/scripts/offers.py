"""Compare fixed, source-described quote bundles. No vendor lookup or purchase."""
import itertools,json,re,sys
from pathlib import Path

def require(ok,msg):
    if not ok: raise ValueError(msg)
def integer(x): return type(x) is int and x>=0
def string(x): return isinstance(x,str) and bool(x.strip())
def interval(x,label):
    require(isinstance(x,list) and len(x)==2 and integer(x[0]) and (x[1] is None or integer(x[1]) and x[1]>=x[0]),'invalid '+label+' interval')
    return x

def complete_at(offers,req,quantity,index):
    arrivals=sorted((o['delivery'][index],o['units'].get(req,0)) for o in offers if o['delivery'][index] is not None and o['units'].get(req,0)>0)
    count=0
    for time,n in arrivals:
        count+=n
        if count>=quantity:return time
    return None

def evaluate(cfg):
    currency=cfg['currency']; now=cfg['as_of'];budget=cfg['budget_minor'];reqs=cfg['requirements'];fees=cfg['fees'];offers=cfg['offers']
    require(isinstance(currency,str) and re.fullmatch('[A-Z]{3}',currency) is not None and integer(now) and integer(budget),'currency, time or budget invalid')
    require(isinstance(reqs,dict) and 0<len(reqs)<=50,'requirements needed')
    for k,r in reqs.items():
        require(string(k) and integer(r['quantity']) and r['quantity']>0 and integer(r['deadline']) ,'invalid requirement')
    require(isinstance(fees,dict),'fee map required')
    for k,v in fees.items():require(string(k),'invalid fee group');interval(v,'fee')
    require(isinstance(offers,list) and 0<len(offers)<=14,'one to 14 fixed quote bundles required')
    ids=set()
    for o in offers:
        require(string(o['id']) and o['id'] not in ids and string(o['group']) and string(o['source']),'invalid or duplicate offer identity')
        ids.add(o['id']);require(o['currency']==currency,'different currencies require a declared upstream conversion')
        require(o['eligibility'] in ('confirmed','unverified','violated'),'invalid eligibility')
        require(o['expires'] is None or integer(o['expires']),'invalid expiry')
        interval(o['cost'],'cost');interval(o['delivery'],'delivery')
        require(o['fee_group'] is None or o['fee_group'] in fees,'undefined fee group')
        require(isinstance(o['units'],dict) and bool(o['units']) and all(k in reqs and integer(q) and q>0 for k,q in o['units'].items()),'invalid requirement quantity')
    conflicts=[]
    for pair in cfg.get('incompatible',[]):
        require(isinstance(pair,list) and len(pair)==2 and pair[0]!=pair[1] and set(pair)<=ids,'invalid incompatibility');conflicts.append(set(pair))
    offers=sorted(offers,key=lambda x:x['id']);baskets=[];counts={s:0 for s in ('SUPPORTED_IN_MODEL','UNRESOLVED','EXCLUDED')}
    for n in range(len(offers)+1):
        for subset in itertools.combinations(offers,n):
            chosen={o['id'] for o in subset};hard=[];open_=[]
            if len({o['group'] for o in subset})<n:hard.append('MUTUALLY_EXCLUSIVE_GROUP')
            if any(p<=chosen for p in conflicts):hard.append('INCOMPATIBLE_BUNDLES')
            for o in subset:
                name=o['id'];expires=o['expires']
                if expires is not None and now>=expires:hard.append(name+':EXPIRED')
                if expires is None:open_.append(name+':UNKNOWN_EXPIRY')
                if o['eligibility']=='violated':hard.append(name+':HARD_REQUIREMENT_VIOLATED')
                if o['eligibility']=='unverified':open_.append(name+':UNVERIFIED_ELIGIBILITY')
                if o['delivery'][1] is not None and o['delivery'][1]<now:hard.append(name+':STALE_DELIVERY_WINDOW')
            charges=[o['cost'] for o in subset]+[fees[k] for k in sorted({o['fee_group'] for o in subset if o['fee_group'] is not None})]
            lo=sum(c[0] for c in charges);hi=None if any(c[1] is None for c in charges) else sum(c[1] for c in charges)
            if lo>budget:hard.append('MIN_COST_OVER_BUDGET')
            elif hi is None or hi>budget:open_.append('MAX_COST_NOT_ESTABLISHED_WITHIN_BUDGET')
            ready=[];coverage={}
            for k,r in sorted(reqs.items()):
                deadline=r['deadline'];quantity=r['quantity']
                possible=sum(o['units'].get(k,0) for o in subset if max(now,o['delivery'][0])<=deadline)
                guaranteed=sum(o['units'].get(k,0) for o in subset if o['delivery'][1] is not None and max(now,o['delivery'][1])<=deadline)
                coverage[k]={'quantity_required':quantity,'by_deadline_lower':guaranteed,'by_deadline_upper':possible}
                if possible<quantity:hard.append(k+':INSUFFICIENT_BY_DEADLINE')
                elif guaranteed<quantity:open_.append(k+':DELIVERY_NOT_ESTABLISHED')
                else:ready.append(max(now,complete_at(subset,k,quantity,1)))
            status='EXCLUDED' if hard else 'UNRESOLVED' if open_ else 'SUPPORTED_IN_MODEL'
            counts[status]+=1
            baskets.append({'offers':sorted(chosen),'source_ids':[o['source'] for o in subset],'cost':[lo,hi],'latest_completion':max(ready) if len(ready)==len(reqs) else None,'coverage':coverage,'status':status,'reasons':hard+open_})
    admitted=[b for b in baskets if b['status']=='SUPPORTED_IN_MODEL']
    # In two bound objectives, group by upper cost; retain equal ties at a new best completion.
    frontier=[];best=None
    for cost,group in itertools.groupby(sorted(admitted,key=lambda b:(b['cost'][1],b['latest_completion'],b['offers'])),key=lambda b:b['cost'][1]):
        rows=list(group);earliest=rows[0]['latest_completion']
        if best is None or earliest<best:
            frontier.extend(b for b in rows if b['latest_completion']==earliest);best=earliest
    return {'currency':currency,'as_of':now,'budget_minor':budget,'counts':counts,'baskets':baskets,'frontier':frontier,'execution':'NO_PURCHASE','limits':'Supplied fixed bundle evidence only; conservative independent bounds, not a joint attainability claim for unresolved baskets. Frontier compares upper cost and latest completion bounds, not all possible preferences or realized outcomes.'}

if __name__=='__main__':
    if len(sys.argv)!=2: raise SystemExit('usage: offers.py MODEL.json')
    print(json.dumps(evaluate(json.loads(Path(sys.argv[1]).read_text())),indent=2))
