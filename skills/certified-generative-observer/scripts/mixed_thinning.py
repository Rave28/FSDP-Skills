#!/usr/bin/env python3
"""Exact small two-class independent threshold process and stopped factorial moments."""
import json, sys
from collections import defaultdict
from fractions import Fraction as F
from math import comb,prod
from theory_explore import check, fields, rat, unique_json


def example(m,a,b):
    n=m+a+b
    # Rational heterogeneous survival with S_A(j) S_B(j)=1-j/N for j<N.
    return {'seeds':m,'n_A':a,'n_B':b,
            'survival_A':[str(F(2*n-j,2*n)) for j in range(n)]+['0'],
            'survival_B':[str(F(2*(n-j),2*n-j)) for j in range(n)]+['0']}


def falling(n,r):return prod(n-i for i in range(r))


def transition(n,p):
    return [(k,F(comb(n,k))*p**k*(1-p)**(n-k)) for k in range(n+1)]


def analyze(d):
    fields(d,'seeds n_A n_B survival_A survival_B')
    m,a,b=d['seeds'],d['n_A'],d['n_B']
    check(all(type(x) is int for x in [m,a,b]) and m>=1 and a>=0 and b>=0,'invalid class counts')
    n=m+a+b;check(2<=n<=16,'N outside supported bound 2..16')
    def survival(x):
        check(type(x) is list and len(x)==n+1,'wrong survival length');s=[rat(v) for v in x]
        check(s[0]==1 and s[-1]==0 and s[-2]>0 and all(x>=y for x,y in zip(s,s[1:])),'invalid survival law')
        return s
    sa,sb=survival(d['survival_A']),survival(d['survival_B'])
    live={(a,b):F(1)}; stopped=defaultdict(F)
    for j in range(1,n):
        pa,pb=sa[j]/sa[j-1],sb[j]/sb[j-1]
        ta=[transition(i,pa) for i in range(a+1)];tb=[transition(i,pb) for i in range(b+1)]
        nxt=defaultdict(F)
        for (u,v),weight in live.items():
            for x,px in ta[u]:
                for y,py in tb[v]:
                    if not px or not py:continue
                    mass=weight*px*py;active=n-x-y
                    if j>=m and active<=j:
                        check(active==j,'internal invalid first stopping state');stopped[(j,j,x,y)]+=mass
                    elif j==n-1:
                        check(x+y==0,'invalid final full state');stopped[(n,j,x,y)]+=mass
                    else:nxt[(x,y)]+=mass
        live=nxt
    check(not live and sum(stopped.values())==1,'internal probability mass failure')
    pk=defaultdict(F)
    for (k,j,x,y),p in stopped.items():pk[k]+=p
    mean=sum(k*p for k,p in pk.items());checks=[]
    for r in range(min(a,3)+1):
        for s in range(min(b,3)+1):
            if not r+s:continue
            ini=falling(a,r)*falling(b,s)
            end=sum(p*falling(x,r)*falling(y,s)/(sa[j]**r*sb[j]**s) for (k,j,x,y),p in stopped.items())
            check(end==ini,'stopped moment identity failed')
            checks.append({'orders':[r,s],'initial':str(ini),'terminal':str(end)})
    cross=None
    if all(sa[j]*sb[j]==1-F(j,n) for j in range(n)):
        end=sum(p*x*y/(sa[j]*sb[j]) for (k,j,x,y),p in stopped.items())
        correction=sum(p*F((x-y)**2,n-k) for (k,j,x,y),p in stopped.items() if k<n)
        upper=F(n)-F(4*a*b,n)
        check(end==a*b and mean==upper-correction,'cross identity failed')
        cross={'initial':str(a*b),'terminal':str(end),'upper_mean':str(upper),'imbalance_correction':str(correction)}
    return {'scope':'independent two-class fixed threshold laws, N<=16, sequential first stopping, exact rational arithmetic',
            'mass':'1','mean_K':str(mean),'full_probability':str(pk.get(n,F(0))),
            'K_distribution':{str(k):str(p) for k,p in sorted(pk.items())},
            'stopped_law':[{'K':k,'tau':j,'U_A':x,'U_B':y,'probability':str(p)} for (k,j,x,y),p in sorted(stopped.items())],
            'factorial_checks':checks,'cross_identity':cross}


def main():
    try:
        with open(sys.argv[1],'rb') as f:raw=f.read(1048577)
        check(len(raw)<=1048576,'input too large');print(json.dumps(analyze(json.loads(raw,object_pairs_hook=unique_json)),indent=2))
    except (ValueError,TypeError,KeyError,OSError,IndexError,OverflowError,RecursionError) as e:
        print('INPUT_ERROR: '+str(e),file=sys.stderr);return 2
    return 0
if __name__=='__main__':sys.exit(main())
