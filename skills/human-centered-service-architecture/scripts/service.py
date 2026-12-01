"""Synthetic reservation service reference state machine; not a deployable backend."""
import json,sys
from pathlib import Path
from copy import deepcopy

class Service:
    def __init__(self,stock,slots):
        if type(stock) is not int or not 0<=stock<=100 or not isinstance(slots,list) or not 1<=len(slots)<=30 or any(type(n) is not int or not 0<=n<=100 for n in slots):raise ValueError('invalid inventory/slot capacities')
        self.stock=stock;self.slots=slots[:];self.now=0;self.records={}
    def held(self):return sum(r['status'] in ('HELD','COLLECTED') for r in self.records.values())
    def used(self,slot):return sum(r['slot']==slot and r['status'] in ('HELD','COLLECTED') for r in self.records.values())
    def promote(self):
        for r in self.records.values():
            if r['status']=='WAITING' and r['slot']>=self.now and self.held()<self.stock and self.used(r['slot'])<self.slots[r['slot']]:r['status']='HELD'
    def check(self):
        if self.held()>self.stock or any(self.used(s)>n for s,n in enumerate(self.slots)):raise AssertionError('double commitment')
        if any(r['slot']<self.now and r['status'] in ('WAITING','HELD') for r in self.records.values()):raise AssertionError('stale booking')
    def advance(self,to):
        if type(to) is not int or not self.now<=to<=len(self.slots):raise ValueError('invalid or backward time')
        self.now=to
        for r in self.records.values():
            if r['slot']<self.now and r['status'] in ('WAITING','HELD'):r['status']='EXPIRED'
        self.promote();self.check();return {'now':self.now,'status':'CLOCK_ADVANCED'}
    def apply(self,e):
        op=e['op']
        if op=='advance':return self.advance(e['to'])
        if op not in ('request','status','cancel','collect'):raise ValueError('unknown operation')
        k=e['id']
        if not isinstance(k,str) or not 1<=len(k)<=80:raise ValueError('invalid request identity')
        if op=='request':
            slot=e['slot']
            if type(slot) is not int or not 0<=slot<len(self.slots):raise ValueError('invalid slot')
            if k in self.records:
                if self.records[k]['slot']!=slot:return {'id':k,'status':'REQUEST_ID_CONFLICT'}
            else:
                self.records[k]={'id':k,'slot':slot,'status':'WAITING' if slot>=self.now else 'EXPIRED'}
                self.promote()
        elif k not in self.records:return {'id':k,'status':'UNKNOWN_NO_COMMITMENT'}
        elif op=='cancel':
            r=self.records[k]
            if r['status'] in ('WAITING','HELD'):r['status']='CANCELLED';self.promote()
        elif op=='collect':
            r=self.records[k]
            if r['status']=='HELD' and r['slot']==self.now:r['status']='COLLECTED'
            elif r['status'] in ('WAITING','HELD'):
                return {'id':k,'status':r['status'],'collection':'NOT_AUTHORIZED_BY_CURRENT_STATE'}
        self.check();return deepcopy(self.records[k])
    def snapshot(self):
        return {'now':self.now,'uncommitted_stock':self.stock-self.held(),'used_slots':[self.used(s) for s in range(len(self.slots))],'records':deepcopy(list(self.records.values()))}

def run(d):
    s=Service(d['stock'],d['slots']);events=d['events']
    if not isinstance(events,list) or len(events)>500:raise ValueError('bounded event list')
    trace=[]
    for e in events:trace.append({'event':e,'reply':s.apply(e),'after':s.snapshot()})
    return {'trace':trace,'final':s.snapshot(),'scope':'Serialized synthetic day model; caller already authorized, no actual offline transaction, persistence, concurrency or authentication implementation.'}
if __name__=='__main__':print(json.dumps(run(json.loads(Path(sys.argv[1]).read_text())),indent=2))
