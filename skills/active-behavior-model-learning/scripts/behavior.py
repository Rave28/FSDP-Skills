#!/usr/bin/env python3
"""Resettable deterministic Mealy learning and bounded conformance.
Offline plan asks for actual evidence; demo uses only a synthetic reference oracle.
No device, network, or live-system actions. Read references/model-contract.md.
"""
import argparse
from collections import deque
from dataclasses import dataclass
from itertools import combinations, product
import json
import sys
from pathlib import Path

MAX_STATES=20
MAX_WORD=128
MAX_PREFIXES=100000
MAX_SUITE=20000
MAX_BYTES=8*1024*1024

class Limit(Exception): pass
class Need(Exception):
    def __init__(self,w): self.word=w;self.context={}
class Conflict(Exception):
    def __init__(self,w,old,new):self.word=w;self.old=old;self.new=new

def req(ok,message):
    if not ok:raise ValueError(message)

def fields(d,required,optional=()):
    req(type(d) is dict and set(required)<=d.keys()<=set(required)|set(optional),'missing or unknown fields: '+', '.join(required))

def integer(x,lo,hi):
    req(type(x) is int and lo<=x<=hi,f'expected integer in [{lo},{hi}]');return x

def symbol(s):
    req(type(s) is str and bool(s.strip()) and len(s)<=100,'invalid symbol');return s

def alphabet(xs):
    req(type(xs) is list and 1<=len(xs)<=6,'alphabet must contain 1..6 symbols')
    a=tuple(map(symbol,xs));req(len(set(a))==len(a),'duplicate alphabet symbol');return a

def word(xs,a=None):
    req(type(xs) is list and len(xs)<=MAX_WORD,'expected bounded sequence list')
    w=tuple(map(symbol,xs));req(a is None or set(w)<=set(a),'unknown input symbol');return w

@dataclass(frozen=True)
class Machine:
    alphabet:tuple
    initial:int
    transitions:tuple
    def as_json(self):
        return {'alphabet':list(self.alphabet),'initial':self.initial,'transitions':[[list(t) for t in row] for row in self.transitions]}
    @property
    def n(self):return len(self.transitions)

def machine(d):
    fields(d,('alphabet','initial','transitions'));a=alphabet(d['alphabet']);t=d['transitions']
    req(type(t) is list and 1<=len(t)<=MAX_STATES,'expected 1..20 states')
    n=len(t);q=integer(d['initial'],0,n-1);rows=[]
    for row in t:
        req(type(row) is list and len(row)==len(a),'one transition per alphabet symbol required')
        parsed=[]
        for edge in row:
            req(type(edge) is list and len(edge)==2,'transition must be [destination,output]')
            parsed.append((integer(edge[0],0,n-1),symbol(edge[1])))
        rows.append(tuple(parsed))
    return Machine(a,q,tuple(rows))

def execute(m,w,q=None):
    q=m.initial if q is None else q;o=[]
    for x in w:q,y=m.transitions[q][m.alphabet.index(x)];o.append(y)
    return q,tuple(o)

def output(m,w,q=None):return execute(m,w,q)[1]

def distinguish(a,p,b,q):
    req(a.alphabet==b.alphabet,'alphabet and its ordering must agree')
    queue=deque([(p,q,())]);seen={(p,q)}
    while queue:
        i,j,w=queue.popleft()
        for k,x in enumerate(a.alphabet):
            u,y=a.transitions[i][k];v,z=b.transitions[j][k];w2=w+(x,)
            if y!=z:return w2
            if (u,v) not in seen:seen.add((u,v));queue.append((u,v,w2))
    return None

def access(m):
    out={m.initial:()};queue=deque([m.initial])
    while queue:
        p=queue.popleft()
        for x,(q,_) in zip(m.alphabet,m.transitions[p]):
            if q not in out:out[q]=out[p]+(x,);queue.append(q)
    return out

def characterization(m):
    req(len(access(m))==m.n,'suite requires reachable hypothesis')
    W={()}
    for i,j in combinations(range(m.n),2):
        w=distinguish(m,i,m,j)
        req(w is not None,'suite requires behaviorally minimal hypothesis');W.add(w)
    return sorted(W,key=lambda w:(len(w),w))

def suite(m,N):
    req(type(N) is int and m.n<=N<=MAX_STATES,'state bound must be at least hypothesis size and <=20')
    W=characterization(m);P=list(access(m).values());d=N-m.n+1
    raw=len(P)*len(W)*sum(len(m.alphabet)**i for i in range(d+1))
    if raw>MAX_SUITE:raise Limit('conservative conformance suite generation cap')
    words={p+t+w for p in P for i in range(d+1) for t in product(m.alphabet,repeat=i) for w in W}
    if any(len(w)>MAX_WORD for w in words):raise Limit('word length cap')
    return sorted(words,key=lambda w:(len(w),w))

class Ledger:
    def __init__(self,a):self.a=a;self.data={():()}
    def add(self,w,o):
        req(len(w)==len(o) and set(w)<=set(self.a),'invalid input/output trace')
        if len(w)>MAX_WORD:raise Limit('word length cap')
        for i in range(len(w)+1):
            if w[:i] in self.data and self.data[w[:i]]!=o[:i]:raise Conflict(w[:i],self.data[w[:i]],o[:i])
        if len(self.data)+sum(w[:i] not in self.data for i in range(len(w)+1))>MAX_PREFIXES:raise Limit('prefix ledger cap')
        for i in range(len(w)+1):self.data[w[:i]]=o[:i]
    def read(self,w):
        if len(w)>MAX_WORD:raise Limit('word length cap')
        if w not in self.data:raise Need(w)
        return self.data[w]

def learn(a,observe,challenge,N=None,max_rounds=100):
    # S prefix-closed; E nonempty, all one-symbol words, suffix-closed except epsilon.
    S=[()];E=[(x,) for x in a];rounds=[];steps=0
    def row(s):return tuple(observe(s+e)[len(s):] for e in E)
    while True:
        steps+=1
        if steps>2000 or len(S)>2000 or len(E)>400:raise Limit('table refinement cap')
        rs={};reps={}
        for s in S:
            rs[s]=row(s);reps.setdefault(rs[s],s)
            # Stop as soon as completed distinct rows disprove a supplied bound.
            # No need to finish the other rows or acquire another observation.
            if len(reps)>MAX_STATES or (N is not None and len(reps)>N):
                return {'status':'STATE_BOUND_CONFLICT' if N is not None and len(reps)>N else 'SEARCH_LIMIT','state_lower_bound':len(reps),'witness_histories':[list(s) for s in reps.values()],'witness_suffixes':[list(e) for e in E], 'witness_rows':[[list(v) for v in r] for r in reps],'rounds':rounds}
        SA=list(dict.fromkeys(s+(x,) for s in S for x in a));rall={**rs}
        for t in SA:
            if t not in rall:rall[t]=row(t)
        unclosed=next((t for t in SA if rall[t] not in reps),None)
        if unclosed is not None:
            S.append(unclosed);continue
        extension=None
        for s,t in combinations(S,2):
            if rs[s]!=rs[t]:continue
            for x in a:
                r1=rall[s+(x,)];r2=rall[t+(x,)]
                if r1!=r2:
                    e=next(e for e,v1,v2 in zip(E,r1,r2) if v1!=v2)
                    extension=(x,)+e;break
            if extension is not None:break
        if extension is not None:
            if extension in E:raise RuntimeError('inconsistent table invariant')
            E.append(extension);continue
        # One state per distinct row, with observed transition output.
        rows=list(reps);idx={r:i for i,r in enumerate(rows)};T=[]
        for r,s in reps.items():
            T.append(tuple((idx[rall[s+(x,)]],observe(s+(x,))[-1]) for x in a))
        h=Machine(a,idx[rs[()]],tuple(T))
        evidence={'hypothesis':h.as_json(),'state_lower_bound':h.n,'witness_histories':[list(s) for s in reps.values()],'witness_suffixes':[list(e) for e in E], 'witness_rows':[[list(v) for v in r] for r in reps], 'rounds':rounds}
        if len(rounds)>=max_rounds:return {**evidence,'status':'SEARCH_LIMIT','reason':'hypothesis round cap'}
        try:cex,status,details=challenge(h)
        except Need as n:
            n.context={**evidence,'phase':'conformance'};raise
        except Limit as e:return {**evidence,'status':'SEARCH_LIMIT','reason':str(e)}
        if cex is None:
            rounds.append({'states':h.n,'counterexample':None});return {**evidence,**details,'status':status}
        actual=observe(cex);pred=output(h,cex)
        if actual==pred:raise RuntimeError('invalid counterexample')
        rounds.append({'states':h.n,'counterexample':list(cex),'predicted':list(pred),'observed':list(actual)})
        for i in range(len(cex)+1):
            if cex[:i] not in S:S.append(cex[:i])

def plan(d):
    fields(d,('mode','alphabet','traces'),('state_bound','extra_depth','max_rounds'))
    a=alphabet(d['alphabet']);N=integer(d['state_bound'],1,MAX_STATES) if 'state_bound' in d else None
    dep=integer(d['extra_depth'],0,MAX_STATES-1) if 'extra_depth' in d else None
    req(N is None or dep is None,'choose state bound or exploratory depth, not both')
    rounds=integer(d.get('max_rounds',100),1,200);L=Ledger(a)
    req(type(d['traces']) is list and len(d['traces'])<=MAX_SUITE,'too many trace records')
    try:
        for t in d['traces']:
            fields(t,('word','outputs'));L.add(word(t['word'],a),word(t['outputs']))
        def challenge(h):
            for w,o in sorted(L.data.items(),key=lambda v:(len(v[0]),v[0])):
                if output(h,w)!=o:return w,None,{}
            if N is None and dep is None:return None,'CANDIDATE_ONLY',{'scope':'fits supplied traces; no conformance claim'}
            cap=N if N is not None else h.n+dep
            if cap>MAX_STATES:raise Limit('exploratory depth exceeds state-size cap')
            W=suite(h,cap)
            for w in W:
                o=L.read(w)
                if output(h,w)!=o:return w,None,{}
            return None,'CONDITIONAL_BOUNDED_EQUIVALENCE' if N is not None else 'FINITE_SUITE_AGREEMENT',{'suite_size':len(W),'state_bound':N,'exploratory_extra_depth':dep,'scope':'complete generated suite; equivalence requires actual stable deterministic complete resettable system within declared state bound'}
        r=learn(a,L.read,challenge,N,rounds)
    except Need as e:r={'status':'NEED_QUERY','phase':'observation_table',**e.context,'word':list(e.word),'instruction':'Obtain actual full output trace from a fresh valid reset; append it to the same trace ledger. Do not invent results.'}
    except Conflict as e:r={'status':'TRACE_CONFLICT','word':list(e.word),'previous_outputs':list(e.old),'new_outputs':list(e.new)}
    except Limit as e:r={'status':'SEARCH_LIMIT','reason':str(e)}
    return {**r,'known_prefixes':len(L.data),'assumption':'one stable deterministic complete Mealy system; same reset state and alphabet; observed full traces; state bound, when supplied, is a premise not inferred'}

def demo(d):
    fields(d,('mode','target'),('max_queries','max_rounds'))
    t=machine(d['target']);L=Ledger(t.alphabet);cap=integer(d.get('max_queries',10000),1,10000);rr=integer(d.get('max_rounds',100),1,200);queries=[]
    def observe(w):
        try:return L.read(w)
        except Need:
            if len(queries)>=cap:raise Limit('membership query cap')
            o=output(t,w);L.add(w,o);queries.append({'word':list(w),'outputs':list(o)});return o
    def challenge(h):return distinguish(h,h.initial,t,t.initial),'EXACT_REFERENCE_EQUIVALENCE',{'scope':'exact comparison against supplied synthetic reference model, not a real black box'}
    try:r=learn(t.alphabet,observe,challenge,max_rounds=rr)
    except Limit as e:r={'status':'SEARCH_LIMIT','reason':str(e)}
    return {**r,'membership_queries':len(queries),'input_steps':sum(len(q['word']) for q in queries),'query_log':queries,'known_prefixes':len(L.data),'source':'synthetic teacher; learner receives only trace responses and counterexample words'}

def compare(d):
    fields(d,('mode','left','right'),('left_history','right_history'))
    a,b=machine(d['left']),machine(d['right']);req(a.alphabet==b.alphabet,'alphabet and its ordering must agree')
    p,_=execute(a,word(d.get('left_history',[]),a.alphabet));q,_=execute(b,word(d.get('right_history',[]),b.alphabet));w=distinguish(a,p,b,q)
    if w is None:return {'status':'EXACT_MODEL_EQUIVALENCE','scope':'future output traces equal from specified reached states of the two supplied models'}
    return {'status':'DISTINGUISHING_SUFFIX','word':list(w),'left_outputs':list(output(a,w,p)),'right_outputs':list(output(b,w,q)),'scope':'shortest distinguishing suffix for supplied models; not actual execution'}

def run(d):
    req(type(d) is dict and type(d.get('mode')) is str,'declare mode');m=d['mode'];req(m in ('plan','demo','compare'),'unknown mode')
    return {'plan':plan,'demo':demo,'compare':compare}[m](d)

def unique(pairs):
    d={}
    for k,v in pairs:req(k not in d,'duplicate JSON key');d[k]=v
    return d

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('input',nargs='?');args=p.parse_args()
    try:
        if args.input:
            with Path(args.input).open('rb') as f:raw=f.read(MAX_BYTES+1)
        else:raw=sys.stdin.buffer.read(MAX_BYTES+1)
        req(len(raw)<=MAX_BYTES,'input too large');d=json.loads(raw,object_pairs_hook=unique)
        print(json.dumps(run(d),indent=2,ensure_ascii=False));return 0
    except (ValueError,TypeError,OSError,RecursionError) as e:print('INPUT_ERROR: '+str(e),file=sys.stderr);return 2
if __name__=='__main__':sys.exit(main())
