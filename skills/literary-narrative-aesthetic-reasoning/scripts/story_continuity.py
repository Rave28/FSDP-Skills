#!/usr/bin/env python3
"""Check a declared finite monotone true-fact ledger, not prose or aesthetic quality."""
import json,sys


def obj(pairs):
    d={}
    for k,v in pairs:
        if k in d:raise ValueError('duplicate JSON key: '+k)
        d[k]=v
    return d


def keys(d,required):
    if not isinstance(d,dict) or set(d)!=set(required):raise ValueError('expected keys '+str(required))


def ident(s):
    if not isinstance(s,str) or not s.strip() or len(s)>100 or s!=s.strip():raise ValueError('invalid ID')
    return s


def ids(x,allowed=None,cap=128):
    if not isinstance(x,list) or len(x)>cap:raise ValueError('invalid ID list length/type')
    y=[ident(a) for a in x]
    if len(set(y))!=len(y):raise ValueError('duplicate ID in list')
    if allowed is not None and not set(y)<=allowed:raise ValueError('unknown ID: '+str(sorted(set(y)-allowed)))
    return y


def mapping(x,people,facts):
    if not isinstance(x,dict) or not set(x)<=people:raise ValueError('invalid character map')
    return {p:ids(v,facts) for p,v in x.items()}


def records(x,required,cap):
    if not isinstance(x,list) or len(x)>cap:raise ValueError('invalid record list')
    for r in x:keys(r,required)
    ids([r['id'] for r in x],cap=cap)
    return x


def run(d):
    keys(d,['characters','facts','initial_knowledge','initial_reader','events','discourse'])
    chars=ids(d['characters'],cap=32);people=set(chars)
    facts=records(d['facts'],['id','available'],128);fs={x['id'] for x in facts}
    events=records(d['events'],['id','require','learn'],128);order={e['id']:i for i,e in enumerate(events)}
    if 'initial' in order:raise ValueError('initial is reserved')
    avail={}
    for f in facts:
        a=ident(f['available']);
        if a!='initial' and a not in order:raise ValueError('unknown availability event: '+a)
        avail[f['id']]=-1 if a=='initial' else order[a]
    initial=mapping(d['initial_knowledge'],people,fs);initial_reader=ids(d['initial_reader'],fs)
    parsed=[(mapping(e['require'],people,fs),mapping(e['learn'],people,fs)) for e in events]
    segments=records(d['discourse'],['id','event','phase','viewpoint','viewpoint_requires','reader_requires','reveal'],256)
    for s in segments:
        if ident(s['event']) not in order or s['phase'] not in ('before','after'):raise ValueError('unknown event or phase')
        v=s['viewpoint'];
        if v is not None and ident(v) not in people:raise ValueError('unknown viewpoint')
        for k in ('viewpoint_requires','reader_requires','reveal'):ids(s[k],fs)
        if v is None and s['viewpoint_requires']:raise ValueError('null viewpoint cannot have character commitments')
    issues=[];knowledge={p:set() for p in chars};snapshots={}
    def issue(kind,location,missing,actor=None):
        if missing:
            item={'kind':kind,'location':location,'facts':sorted(missing)}
            if actor is not None:item['character']=actor
            issues.append(item)
    def snap():return {p:sorted(knowledge[p]) for p in chars}
    for p,ff in initial.items():
        bad={f for f in ff if avail[f]>=0};issue('PREMATURE_INITIAL_KNOWLEDGE','initial',bad,p);knowledge[p].update(set(ff)-bad)
    for i,(e,(require,learn)) in enumerate(zip(events,parsed)):
        before=snap();eid=e['id']
        for p,ff in require.items():issue('STORY_KNOWLEDGE_PREREQUISITE',eid,set(ff)-knowledge[p],p)
        for p,ff in learn.items():
            bad={f for f in ff if avail[f]>i};issue('PREMATURE_ACQUISITION',eid,bad,p);knowledge[p].update(set(ff)-bad)
        snapshots[eid]={'before':before,'after':snap()}
    reader=set(initial_reader);first={f:'initial' for f in initial_reader};ledger=[]
    for s in segments:
        sid=s['id'];v=s['viewpoint'];before=sorted(reader)
        if v is not None:issue('VIEWPOINT_KNOWLEDGE_PREREQUISITE',sid,set(s['viewpoint_requires'])-set(snapshots[s['event']][s['phase']][v]),v)
        issue('READER_DISCLOSURE_PREREQUISITE',sid,set(s['reader_requires'])-reader)
        for f in s['reveal']:
            if f not in first:first[f]=sid
            reader.add(f)
        ledger.append({'segment':sid,'story_event':s['event'],'reader_before':before,'reader_after':sorted(reader)})
    return {'status':'DECLARED_CONTINUITY_VIOLATIONS' if issues else 'CONSISTENT_DECLARED_LEDGER','issues':issues,'story_knowledge':snapshots,'reader_ledger':ledger,'first_reader_disclosure':first,'scope':'Declared finite monotone true-fact commitments only; not prose extraction, psychological realism, belief inference, interpretation or aesthetic quality.'}

if __name__=='__main__':
    try:
        if len(sys.argv)>2:raise ValueError('supply one JSON file or stdin')
        inp=open(sys.argv[1],encoding='utf8') if len(sys.argv)==2 else sys.stdin
        print(json.dumps(run(json.load(inp,object_pairs_hook=obj)),indent=2,sort_keys=True))
    except (ValueError,TypeError,KeyError,AttributeError) as exc:
        print(json.dumps({'status':'INVALID_INPUT','reason':str(exc)}),file=sys.stderr);sys.exit(2)
