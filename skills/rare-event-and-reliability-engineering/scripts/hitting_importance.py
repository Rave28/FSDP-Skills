#!/usr/bin/env python3
"""Exact finite hitting-event importance-sampling law and stopped-path second moment."""
from fractions import Fraction as F
import json,re,sys
from pathlib import Path

def need(ok,msg):
    if not ok:raise ValueError(msg)
def integer(x,lo,hi):
    need(type(x) is int and lo<=x<=hi,'integer outside contract');return x
def rat(x):
    need(type(x) is int and abs(x).bit_length()<=340 or type(x) is str and len(x)<=100 and re.fullmatch(r'-?[0-9]+(?:/[1-9][0-9]*|\.[0-9]+)?',x) is not None,'exact bounded rational required')
    v=F(x);need(max(v.numerator.bit_length(),v.denominator.bit_length())<=340,'rational too large');return v
def kernel(a,n):
    need(type(a) is list and len(a)==n and all(type(r) is list and len(r)==n for r in a),'square kernel required')
    b=[[rat(x) for x in r] for r in a];need(all(sum(r)==1 and all(x>=0 for x in r) for r in b),'invalid stochastic kernel');return b

def solve(d):
    need(type(d) is dict and {'P','initial_state','target','horizon'}<=d.keys() and not set(d)-{'P','initial_state','target','horizon','proposal'},'invalid input fields')
    need(type(d['P']) is list and 1<=len(d['P'])<=12,'state count');n=len(d['P']);P=kernel(d['P'],n);H=integer(d['horizon'],0,24);start=integer(d['initial_state'],0,n-1)
    need(type(d['target']) is list and 1<=len(d['target'])<=n,'target list');T=set(integer(x,0,n-1) for x in d['target']);need(len(T)==len(d['target']),'duplicate target')
    proposal=None
    if 'proposal' in d:
        need(type(d['proposal']) is list and len(d['proposal'])==H,'proposal horizon mismatch');proposal=[kernel(x,n) for x in d['proposal']]
    h=[[F(i in T) for i in range(n)] for _ in range(H+1)]
    for t in range(H-1,-1,-1):
        for i in range(n):
            if i not in T:h[t][i]=sum(P[i][j]*h[t+1][j] for j in range(n))
    p=h[0][start]
    def suffix(t,i):
        a=[i]
        while i not in T:
            j=next(j for j in range(n) if P[i][j] and h[t+1][j]);a.append(j);t+=1;i=j
        return a
    def assess(Q):
        # Reachable P-prefixes that have not hit yet; event support only.
        reach={start:[start]} if start not in T and p else {}
        for t in range(H):
            nxt={}
            for i,pre in reach.items():
                for j in range(n):
                    if not P[i][j] or not h[t+1][j]:continue
                    if not Q[t][i][j]:return {'status':'EVENT_SUPPORT_MISSING','witness':{'path':pre+suffix(t+1,j),'zero_proposal_step':t,'edge':[i,j]},'second_moment':None,'variance':None}
                    if j not in T:nxt.setdefault(j,pre+[j])
            reach=nxt
        # Reverse recursion for sum of P(path)^2/Q(path) over positive event paths.
        # Only values on reachable event prefixes are needed; missing support elsewhere is irrelevant.
        value=[F(i in T) for i in range(n)]
        for t in range(H-1,-1,-1):
            nxt=[]
            for i in range(n):
                if i in T:nxt.append(F(1));continue
                nxt.append(sum(P[i][j]**2*value[j]/Q[t][i][j] for j in range(n) if Q[t][i][j] and P[i][j] and h[t+1][j]))
            value=nxt
        second=value[start];v=second-p*p;need(v>=0,'second moment inconsistent with admitted event support')
        return {'status':'EVENT_SUPPORT_COMPLETE','mean':p,'second_moment':second,'variance':v,'variance_per_independent_sample':v}
    qstar=None
    if p:
        qstar=[[[P[i][j]*h[t+1][j]/h[t][i] for j in range(n)] if i not in T and h[t][i] else P[i][:] for i in range(n)] for t in range(H)]
        for K in qstar:need(all(sum(r)==1 for r in K),'conditional transform normalization')
    out={'status':'EXACT_HITTING_EVENT_MODEL','event_probability':p,'backward_hit_probabilities':h,'conditional_proposal':qstar,'nominal':assess([P]*H),'optimal':assess(qstar) if qstar is not None else {'status':'ZERO_EVENT_NO_CONDITIONAL_LAW','mean':F(0),'second_moment':F(0),'variance':F(0)},'scope':'finite known Markov law, fixed initial state, first hit by horizon, stopped event estimator; exact conditional law requires already knowing event probability; no field or sampling-efficiency guarantee'}
    need(out['optimal']['variance']==0,'conditional transform variance certificate')
    if proposal is not None:out['supplied']=assess(proposal)
    return out

def distinct(items):
    d={}
    for k,v in items:need(k not in d,'duplicate key');d[k]=v
    return d
if __name__=='__main__':
    try:
        need(len(sys.argv)==2,'usage: hitting_importance.py input.json');p=Path(sys.argv[1]);need(p.stat().st_size<=1_000_000,'input too large');print(json.dumps(solve(json.loads(p.read_text(),object_pairs_hook=distinct)),default=str,indent=2,sort_keys=True))
    except (ValueError,TypeError,ArithmeticError,KeyError,OSError,IndexError) as e:print(json.dumps({'status':'INVALID_INPUT','reason':str(e)}),file=sys.stderr);sys.exit(2)
