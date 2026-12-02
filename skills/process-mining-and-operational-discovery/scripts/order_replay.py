"""Exact finite-world reconstruction and common-priority FCFS counterfactual."""
import argparse, itertools, json, math
from pathlib import Path


def require(ok,msg):
    if not ok:raise ValueError(msg)

def fields(d,required,optional=()):require(type(d) is dict and set(required)<=set(d)<=set(required)|set(optional),'invalid fields')
def integer(v,lo=0,hi=100000):require(type(v) is int and lo<=v<=hi,'invalid integer');return v
def ident(v):require(type(v) is str and 0<len(v)<=128 and bool(v.strip()),'invalid identity');return v
def unique(pairs):
    d={}
    for k,v in pairs:
        require(k not in d,'duplicate JSON key');d[k]=v
    return d

def replay(jobs,arrivals,priority):
    rank={j:i for i,j in enumerate(priority)};t=0;out={}
    for j in sorted(jobs,key=lambda j:(arrivals[j],rank[j])):
        s=max(t,arrivals[j]);t=s+jobs[j]['duration'];out[j]={'arrival':arrivals[j],'start':s,'finish':t,'wait':s-arrivals[j],'objects':jobs[j]['objects']}
    return out

def solve(d):
    fields(d,['jobs','tie_priorities','advance','target','horizon','observations'],['max_worlds'])
    require(type(d['jobs']) is list and 1<=len(d['jobs'])<=8,'1..8 jobs');jobs={}
    for j in d['jobs']:
        fields(j,['id','arrivals','duration','objects']);k=ident(j['id']);require(k not in jobs,'duplicate physical job');require(type(j['arrivals']) is list and 1<=len(j['arrivals'])<=30,'arrival candidates required');a=[integer(x) for x in j['arrivals']];require(len(a)==len(set(a)),'duplicate arrival candidate');require(type(j['objects']) is list and 1<=len(j['objects'])<=100,'object links required');objs=[ident(x) for x in j['objects']];require(len(objs)==len(set(objs)),'duplicate object link');jobs[k]={'arrivals':a,'duration':integer(j['duration'],1),'objects':objs}
    ids=list(jobs);require(type(d['tie_priorities']) is list and 1<=len(d['tie_priorities'])<=1000,'finite tie menu');prior=[]
    for p in d['tie_priorities']:
        require(type(p) is list and len(p)==len(ids) and all(type(x) is str for x in p) and set(p)==set(ids),'complete tie permutation required');prior.append(tuple(p))
    require(len(prior)==len(set(prior)),'duplicate tie priority');target=ident(d['target']);require(target in jobs,'unknown target');H=integer(d['horizon']);limit=integer(d.get('max_worlds',100000),1,100000)
    require(type(d['advance']) is dict and set(d['advance'])<=set(ids),'unknown advancement target');advance={k:integer(v,0,min(jobs[k]['arrivals'])) for k,v in d['advance'].items()}
    obs=d['observations'];require(type(obs) is dict and set(obs)<=set(ids),'unknown observation job')
    for j,record in obs.items():
        require(type(record) is dict and bool(record) and set(record)<={'arrival','start','finish'},'invalid observation fields')
        for v in record.values():require(type(v) is list and len(v)==2 and integer(v[0])<=integer(v[1]),'closed observation window required')
    total=len(prior)*math.prod(len(j['arrivals']) for j in jobs.values())
    if total>limit:return {'status':'SEARCH_LIMIT','declared_worlds':total,'max_worlds':limit}
    count=0;lo=hi=None;min_w=max_w=None;throughput_min=throughput_max=None;wait_min=wait_max=None
    for values in itertools.product(*(jobs[k]['arrivals'] for k in ids)):
        arrivals=dict(zip(ids,values))
        for p in prior:
            b=replay(jobs,arrivals,p)
            if any(not v[0]<=b[j][key]<=v[1] for j,record in obs.items() for key,v in record.items()):continue
            count+=1;after={k:t-advance.get(k,0) for k,t in arrivals.items()};c=replay(jobs,after,p)
            gain=b[target]['finish']-c[target]['finish'];bc=sum(v['finish']<=H for v in b.values());cc=sum(v['finish']<=H for v in c.values());wg=sum(v['wait'] for v in b.values())-sum(v['wait'] for v in c.values());tg=cc-bc
            w={'arrivals':arrivals,'tie_priority':list(p),'baseline':b,'counterfactual':c,'target_gain':gain,'baseline_completions':bc,'counterfactual_completions':cc,'total_wait_gain':wg}
            if lo is None or gain<lo:lo=gain;min_w=w
            if hi is None or gain>hi:hi=gain;max_w=w
            throughput_min=tg if throughput_min is None else min(throughput_min,tg);throughput_max=tg if throughput_max is None else max(throughput_max,tg)
            wait_min=wg if wait_min is None else min(wait_min,wg);wait_max=wg if wait_max is None else max(wait_max,wg)
    if not count:return {'status':'INCONSISTENT_DECLARED_WORLDS','declared_worlds':total,'compatible_worlds':0}
    classification='GUARANTEED_POSITIVE_GAIN' if lo>0 else 'GUARANTEED_HARM' if hi<0 else 'HARM_OR_NO_GAIN_POSSIBLE' if lo<0 else 'ZERO_OR_POSITIVE_GAIN'
    return {'status':'EXACT_FINITE_WORLD_RANGE','declared_worlds':total,'compatible_worlds':count,'target_gain_extrema':[lo,hi],'classification':classification,
            'minimum_witness':min_w,'maximum_witness':max_w,'completion_count_gain_extrema':[throughput_min,throughput_max],'total_wait_gain_extrema':[wait_min,wait_max],
            'scope':'One initially available nonpreemptive FCFS resource; fixed durations, finite declared arrival candidates and tie priorities retained across counterfactual. Object links do not duplicate physical jobs. No causal or log-completeness claim.'}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('input',type=Path);a=p.parse_args()
    try:
        require(a.input.stat().st_size<=2000000,'input size limit');print(json.dumps(solve(json.loads(a.input.read_text(),object_pairs_hook=unique)),indent=2,sort_keys=True,allow_nan=False));return 0
    except (ValueError,TypeError,KeyError,OSError) as e:print(json.dumps({'status':'INVALID_INPUT','reason':str(e)}));return 2
if __name__=='__main__':raise SystemExit(main())
