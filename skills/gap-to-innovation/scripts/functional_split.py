#!/usr/bin/env python3
"""Exact temporal separation in a scalar leaky-state model. No device I/O."""
import argparse
from fractions import Fraction as F
from itertools import product
import json
from pathlib import Path
import re
import sys

MAX_HORIZON = 64
MAX_MASK_HORIZON = 12


def rational(value):
    if type(value) is int:
        if abs(value) >= 10**20:
            raise ValueError('integer out of bounds')
    elif type(value) is str:
        if not re.fullmatch(r'-?[0-9]{1,20}(?:/[0-9]{1,20})?',value):
            raise ValueError('expected exact integer or rational string')
    else:
        raise ValueError('expected exact integer or rational string')
    try:
        return F(value)
    except ZeroDivisionError as e:
        raise ValueError('zero denominator') from e


def parse(model):
    required={'initial','retention','capacity','floors','ceilings'}
    optional={'start_cost','on_cost'}
    if type(model) is not dict or not required <= model.keys() or model.keys()-required-optional:
        raise ValueError('incorrect model fields')
    if type(model['retention']) is not list or not 1<=len(model['retention'])<=MAX_HORIZON:
        raise ValueError('horizon out of bounds')
    n=len(model['retention'])
    m={'initial':rational(model['initial'])}
    for key in ('retention','capacity','floors','ceilings'):
        size=n+1 if key in ('floors','ceilings') else n
        if type(model[key]) is not list or len(model[key])!=size:
            raise ValueError('incorrect vector length: '+key)
        m[key]=[rational(v) for v in model[key]]
    for key in optional:
        m[key]=rational(model.get(key,0))
    if any(not 0<r<=1 for r in m['retention']):
        raise ValueError('retention must be in (0,1]')
    if min(m['initial'],m['on_cost'],m['start_cost'],*m['capacity'],*m['floors'],*m['ceilings'])<0:
        raise ValueError('nonnegative quantities required')
    if any(l>h for l,h in zip(m['floors'],m['ceilings'])):
        raise ValueError('floor exceeds ceiling')
    return m


def envelope(m, capacity=None):
    """Pointwise least feasible states for parsed m and optional reduced caps."""
    r=m['retention']; b=m['capacity'] if capacity is None else capacity
    lower=m['floors']; upper=m['ceilings']; n=len(r)
    need=lower.copy()
    for i in range(n-1,-1,-1):
        need[i]=max(need[i],(need[i+1]-b[i])/r[i])
    x=[m['initial']]
    if x[0]<need[0]:
        return {'status':'INFEASIBLE','reason':'initial_below_required','index':0,'required':need[0],'available':x[0],'backward_need':need}
    if x[0]>upper[0]:
        return {'status':'INFEASIBLE','reason':'ceiling','index':0,'least_state':x[0],'ceiling':upper[0],'backward_need':need}
    inputs=[]
    for i in range(n):
        nxt=max(need[i+1],r[i]*x[-1]); u=nxt-r[i]*x[-1]
        if nxt>upper[i+1]:
            return {'status':'INFEASIBLE','reason':'ceiling','index':i+1,'least_state':nxt,'ceiling':upper[i+1],'backward_need':need}
        assert 0<=u<=b[i]
        inputs.append(u);x.append(nxt)
    return {'status':'OPTIMAL','states':x,'inputs':inputs,'total_input':sum(inputs,F(0)),'backward_need':need}


def fixed(m):
    """Best constant input; analytically intersect all exact linear constraints."""
    lo=F(0);hi=min(m['capacity']);base=m['initial'];response=F(0)
    if not m['floors'][0]<=base<=m['ceilings'][0]:
        return {'status':'INFEASIBLE','reason':'initial'}
    for i,r in enumerate(m['retention'],1):
        base*=r;response=r*response+1
        lo=max(lo,(m['floors'][i]-base)/response)
        hi=min(hi,(m['ceilings'][i]-base)/response)
    if lo>hi:
        return {'status':'INFEASIBLE','reason':'empty_input_interval','lower':lo,'upper':hi}
    x=[m['initial']]
    for r in m['retention']:x.append(r*x[-1]+lo)
    n=len(m['retention']);slots=n if lo>0 else 0;starts=int(lo>0)
    return {'status':'OPTIMAL','input':lo,'input_interval':[lo,hi],'states':x,'total_input':n*lo,'starts':starts,'slots':slots,'cost':n*lo+starts*m['start_cost']+slots*m['on_cost']}


def mode_design(m, variable):
    n=len(m['retention'])
    if variable['status']!='OPTIMAL':return {'status':'INFEASIBLE','reason':'unrestricted_infeasible'}
    if n>MAX_MASK_HORIZON:return {'status':'SEARCH_LIMIT','reason':'mask_horizon','maximum':MAX_MASK_HORIZON,'lower_bound':variable['total_input']}
    by_pair={}; feasible=0
    for mask in product((False,True),repeat=n):
        ans=envelope(m,[b if z else F(0) for b,z in zip(m['capacity'],mask)])
        if ans['status']!='OPTIMAL':continue
        feasible+=1
        starts=sum(z and (i==0 or not mask[i-1]) for i,z in enumerate(mask));slots=sum(mask)
        candidate={**ans,'enabled':list(mask),'starts':starts,'slots':slots,'cost':ans['total_input']+starts*m['start_cost']+slots*m['on_cost']}
        key=(starts,slots)
        if key not in by_pair or candidate['total_input']<by_pair[key]['total_input']:
            by_pair[key]=candidate
    candidates=list(by_pair.values())
    def triple(a):return (a['total_input'],a['starts'],a['slots'])
    def dominates(a,b):
        aa,bb=triple(a),triple(b)
        return aa!=bb and all(x<=y for x,y in zip(aa,bb))
    frontier=sorted((a for a in candidates if not any(dominates(b,a) for b in candidates)),key=triple)
    best=min(frontier,key=lambda a:(a['cost'],a['starts'],a['slots'],a['total_input']))
    return {'status':'OPTIMAL','masks_examined':2**n,'feasible_masks':feasible,'best':best,'frontier':frontier}


def solve(model):
    m=parse(model);v=envelope(m)
    return {'variable':v,'fixed':fixed(m),'modes':mode_design(m,v)}


def no_duplicates(pairs):
    d={}
    for k,v in pairs:
        if k in d:raise ValueError('duplicate key: '+k)
        d[k]=v
    return d


def encode(value):
    if isinstance(value,F):return str(value)
    raise TypeError('unsupported result type')


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('model',type=Path);a=p.parse_args()
    try:
        with a.model.open('rb') as f:raw=f.read(131073)
        if len(raw)>131072:raise ValueError('input too large')
        data=json.loads(raw,object_pairs_hook=no_duplicates)
        print(json.dumps(solve(data),default=encode,indent=2))
    except (ValueError,OSError,RecursionError) as e:
        print(json.dumps({'status':'INVALID_INPUT','reason':str(e)}));return 2
    return 0

if __name__=='__main__':sys.exit(main())
