#!/usr/bin/env python3
"""Finite course delivery planner. Planned coverage is not mastery."""
import json,sys,itertools,math
from pathlib import Path

def req(ok,msg):
    if not ok: raise ValueError(msg)
def fields(d,keys):
    req(isinstance(d,dict) and set(d)==set(keys.split()),'invalid fields: '+keys)
def text(x):
    return isinstance(x,str) and bool(x.strip()) and len(x)<=512
def integer(x,lo=0):
    return type(x) is int and lo<=x<=10**9
def labels(x,nonempty=False):
    req(isinstance(x,list) and len(x)<=256 and all(text(v) for v in x) and len(x)==len(set(x)) and (not nonempty or x),'invalid/duplicate labels');return set(x)
def rows(x,limit=64):
    req(isinstance(x,list) and 1<=len(x)<=limit,'invalid row list');return x
def ids(x):
    req(all(isinstance(r,dict) and text(r.get('id')) for r in x),'invalid id');req(len({r['id'] for r in x})==len(x),'duplicate id')
def check_concepts(d,cs):
    req(labels(d)<=cs,'unknown concept')
def validate(d):
    fields(d,'revision concepts targets min_delay stages bank routes'); req(text(d['revision']) and integer(d['min_delay'],1),'revision/delay')
    c=d['concepts'];req(isinstance(c,dict) and 1<=len(c)<=64 and all(text(k) for k in c),'invalid concepts');cs=set(c)
    for p in c.values():check_concepts(p,cs)
    visiting=set();done=set()
    def dfs(k):
        req(k not in visiting,'concept cycle')
        if k in done:return
        visiting.add(k)
        for p in c[k]:dfs(p)
        visiting.remove(k);done.add(k)
    for k in c:dfs(k)
    req(labels(d['targets'],True)<=cs,'unknown target')
    stages=rows(d['stages'],12);ids(stages);opts=[]
    for s in stages:
        fields(s,'id skip_entry options');check_concepts(s['skip_entry'],cs);oo=rows(s['options'],12);ids(oo);opts+=oo
        for o in oo:
            fields(o,'id minutes needs covers resources locales exposes materials');req(integer(o['minutes'],1),'duration');check_concepts(o['needs'],cs);req(labels(o['covers'],True)<=cs,'covers')
            for k in ('resources','locales','exposes','materials'):labels(o[k],k in ('locales','materials'))
    ids(opts)
    bank=rows(d['bank'],24);ids(bank)
    for a in bank:
        fields(a,'id family minutes targets resources locales materials');req(text(a['family']) and integer(a['minutes'],1),'bank family/duration');check_concepts(a['targets'],cs)
        for k in ('resources','locales','materials'):labels(a[k],k in ('locales','materials'))
    by_family={}
    for a in bank:
        targets=frozenset(a['targets']);req(a['family'] not in by_family or by_family[a['family']]==targets,'assessment family variants must retain target set');by_family[a['family']]=targets
    req(not ({x['id'] for x in opts}&{a['id'] for a in bank}),'activity/assessment id collision')
    routes=rows(d['routes'],24);ids(routes)
    for r in routes:
        fields(r,'id locale resources entry exposed history_complete sessions');req(text(r['locale']) and type(r['history_complete']) is bool,'route locale/history');labels(r['resources']);labels(r['exposed'])
        e=r['entry'];req(isinstance(e,dict) and set(e)<=cs and all(text(v) for v in e.values()),'entry evidence references');req(all(set(c[k])<=set(e) for k in e),'entry must be prerequisite closed')
        prev=-1
        for win in rows(r['sessions'],24):
            req(isinstance(win,list) and len(win)==2 and integer(win[0]) and integer(win[1],1) and win[0]>=prev,'overlapping or invalid sessions');prev=sum(win)
    bound=math.prod(len(s['options']) for s in stages)*len(bank)**2*len(routes)
    req(bound<=150000,'declared menu exceeds exhaustive search bound; narrow or use domain solver')

def slot(sessions,earliest,duration):
    for i,(start,length) in enumerate(sessions):
        a=max(start,earliest)
        if a+duration<=start+length:return (i,a,a+duration)
    return None

def witness(d,r,first,second):
    concepts=d['concepts'];target=set(d['targets']);res=set(r['resources']);entry=set(r['entry']);initial=set(r['exposed']);reserved={first['family'],second['family']}
    if reserved&initial or len(reserved)!=2:return None
    def usable(o):return r['locale'] in o['locales'] and set(o['resources'])<=res
    if not all(usable(a) and target<=set(a['targets']) for a in (first,second)):return None
    menus=[([None] if s['skip_entry'] and set(s['skip_entry'])<=entry else s['options']) for s in d['stages']]
    best=None;bestkey=None
    for selected in itertools.product(*menus):
        coverage=set(entry);time=0;acts=[];ok=True
        for o in selected:
            if o is None:continue
            if not usable(o) or not set(o['needs'])<=coverage or reserved&set(o['exposes']):ok=False;break
            for k in o['covers']:
                if not set(concepts[k])<=coverage:ok=False;break
                coverage.add(k)
            if not ok:break
            p=slot(r['sessions'],time,o['minutes'])
            if p is None:ok=False;break
            i,start,time=p;acts.append({'id':o['id'],'kind':'instruction','session':i,'start':start,'end':time,'materials':o['materials'],'planned_covers':o['covers'],'exposes':o['exposes']})
        if not ok or not target<=coverage:continue
        for kind,a,gap in [('immediate',first,0),('delayed',second,d['min_delay'])]:
            p=slot(r['sessions'],time+gap,a['minutes'])
            if p is None:ok=False;break
            i,start,time=p;acts.append({'id':a['id'],'kind':kind,'family':a['family'],'session':i,'start':start,'end':time,'materials':a['materials']})
        if not ok:continue
        key=(time,sum(a['end']-a['start'] for a in acts),tuple(a['id'] for a in acts))
        if bestkey is None or key<bestkey:
            bestkey=key;best={'activities':acts,'planned_coverage':sorted(coverage),'entry_evidence':r['entry'],'history_complete_declared':r['history_complete'],'instruction_and_assessment_minutes':key[1]}
    return best

def plan(d):
    validate(d);pairs=[];first_witness=None;bank=sorted(d['bank'],key=lambda x:x['id']);families={}
    for item in bank:families.setdefault(item['family'],[]).append(item)
    for fa,fb in itertools.permutations(sorted(families),2):
        ws={}
        for r in d['routes']:
            candidates=[]
            for a,b in itertools.product(families[fa],families[fb]):
                v=witness(d,r,a,b)
                if v is not None:candidates.append(v)
            if not candidates:break
            ws[r['id']]=min(candidates,key=lambda v:(v['activities'][-1]['end'],v['instruction_and_assessment_minutes'],tuple(a['id'] for a in v['activities'])))
        if len(ws)==len(d['routes']):
            pair={'immediate_family':fa,'delayed_family':fb}
            pairs.append(pair)
            if first_witness is None:first_witness=dict(pair,routes=ws)
    limits='Exact menu feasibility for ordered, indivisible activities in declared windows; planned coverage is not demonstrated learning. Entry, accessibility, family equivalence and exposure completeness are supplied assumptions, not verified facts.'
    if first_witness is None:return {'revision':d['revision'],'status':'NO_COMMON_PAIR_IN_MENU','common_pairs':[],'limits':limits}
    status='PLANNED_COMMON_PAIR' if all(r['history_complete'] for r in d['routes']) else 'CONDITIONAL_EXPOSURE_HISTORY'
    return dict(first_witness,revision=d['revision'],status=status,common_pairs=pairs,limits=limits)

def main():
    try:
        req(len(sys.argv)==2,'usage: curriculum_delivery.py INPUT.json');p=Path(sys.argv[1]);req(p.stat().st_size<=2_000_000,'input too large');print(json.dumps(plan(json.loads(p.read_text())),indent=2,ensure_ascii=False));return 0
    except (ValueError,OSError,RecursionError) as e:print(json.dumps({'status':'INVALID_INPUT','reason':str(e)}));return 2
if __name__=='__main__':sys.exit(main())
