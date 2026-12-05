"""Exact three-moment principal representations on a declared support in [0,1].
No fitting, noise inference, arbitrary target extremization, or field guarantee.
"""
import json,sys
from fractions import Fraction as F

def exact(v):
    if type(v) not in (int,str):raise ValueError('use exact integer or rational/decimal string')
    try:return F(v)
    except (ValueError,ZeroDivisionError) as e:raise ValueError('invalid rational') from e

def moment(nodes,k):return sum((w*q**k for q,w in nodes),F(0))

def endpoints(d0,d1,d2,l=F(0),u=F(1)):
    if d0<=0 or not 0<=l<u<=1:raise ValueError('support and mass')
    mu=d1/d0;v=d2/d0-mu*mu
    if not l<=mu<=u or not 0<=v<=(mu-l)*(u-mu):raise ValueError('inconsistent moments')
    if not v:return [(mu,d0)],[(mu,d0)]
    t=mu+v/(mu-l);r=mu-v/(u-mu)
    a=[(l,d0*(t-mu)/(t-l)),(t,d0*(mu-l)/(t-l))]
    b=[(r,d0*(u-mu)/(u-r)),(u,d0*(mu-r)/(u-r))]
    return a,b

def serial(nodes):return [[str(q),str(w)] for q,w in nodes]

def solve(data):
    if type(data)!=dict or not {'moments','support','powers'}<=set(data) or set(data)-{'moments','support','powers','boundary'}:raise ValueError('input fields')
    if not isinstance(data['moments'],list) or len(data['moments'])!=3 or not isinstance(data['support'],list) or len(data['support'])!=2:raise ValueError('three moments and two support endpoints required')
    d0,d1,d2=map(exact,data['moments']);l,u=map(exact,data['support'])
    if not 0<=l<u<=1 or d0<=0:raise ValueError('positive mass, 0<=l<u<=1')
    powers=data['powers'];boundary=data.get('boundary','closed')
    if type(powers)!=list or not powers or any(type(k)!=int or not 3<=k<=1000 for k in powers):raise ValueError('integer powers in 3..1000')
    if boundary not in ('open','closed'):raise ValueError('boundary')
    mu=d1/d0;v=d2/d0-mu*mu;vmax=(mu-l)*(u-mu)
    if not l<=mu<=u or not 0<=v<=vmax or (boundary=='open' and (not l<mu<u or v==vmax)):
        return {'status':'INCONSISTENT','scope':'declared exact positive moment class'}
    a,b=endpoints(d0,d1,d2,l,u);attain=boundary=='closed' or not v
    bounds=[]
    for k in powers:bounds.append({'power':k,'lower':str(moment(a,k)),'upper':str(moment(b,k)),'lower_attained':attain,'upper_attained':attain})
    r={'status':'COMPATIBLE_'+boundary.upper(),'scope':'positive exact moments; bounded support; power targets only','lower_profile':serial(a),'upper_profile':serial(b),'profiles_admissible':attain,'bounds':bounds,'interior_approximants':[]}
    if boundary=='open' and v:
        delta=(u-l)/4
        while not l+delta<mu<u-delta or v>(mu-l-delta)*(u-delta-mu):delta/=2
        for j in range(3):
            aa,bb=endpoints(d0,d1,d2,l+delta,u-delta)
            r['interior_approximants'].append({'support':[str(l+delta),str(u-delta)],'lower_profile':serial(aa),'upper_profile':serial(bb)})
            delta/=2
    return r

if __name__=='__main__':
    if len(sys.argv)!=2:raise SystemExit('Usage: positive_moment_envelope.py INPUT.json')
    try:
        with open(sys.argv[1],encoding='utf-8') as f:r=solve(json.load(f))
        print(json.dumps(r,indent=2,sort_keys=True))
    except (ValueError,TypeError,KeyError) as e:raise SystemExit(f'INVALID_INPUT: {e}')
