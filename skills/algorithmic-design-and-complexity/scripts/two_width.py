"""All-future feasibility preserving allocation for two exact rational widths."""
from fractions import Fraction
from math import lcm
import json,sys

def floor_sum(n,m,a,b):
    """Sum floor((a*i+b)/m) for 0<=i<n, integers n,a,b>=0, m>0."""
    if any(type(x) is not int for x in (n,m,a,b)) or min(n,a,b)<0 or m<=0:raise ValueError('floor_sum domain')
    ans=0
    while True:
        ans+=(n*(n-1)//2)*(a//m)+n*(b//m);a%=m;b%=m
        y=a*n+b
        if y<m:return ans
        n,b=divmod(y,m);m,a=a,m

def exact(x):
    if isinstance(x,bool) or not isinstance(x,(int,str,Fraction)):raise ValueError('use exact integer or rational string')
    return Fraction(x)

def scale(R,w,v):
    R=[exact(x) for x in R];w,v=exact(w),exact(v)
    if min([0]+R)<0 or min(w,v)<=0:raise ValueError('nonnegative capacities and positive widths required')
    L=lcm(*(x.denominator for x in R+[w,v]))
    return [int(x*L) for x in R],int(w*L),int(v*L),L

def _pair(x,y,w,v):
    if min(x,y)<w:raise ValueError('pair comparison requires two eligible bins')
    if x//w>y//w:
        q=_pair(y,x,w,v);q['winner']=1-q['winner'];q['shorter']=1-q['shorter'];return q
    n=x//w;rx,ry=x%v,y%v
    c=0 if rx<=ry else floor_sum(n,v,w,w+v-1-ry)-floor_sum(n,v,w,w+v-1-rx)
    return {'winner':0 if c>0 else 1,'shorter':0,'shorter_capacity_in_arrivals':n,'shorter_remainder':rx,'longer_remainder':ry,'strict_prefix_count':c}

def compare_pair(x,y,w,v):
    R,w,v,L=scale([x,y],w,v);return _pair(*R,w,v)

def choose(capacities,arrival_width,other_width):
    """Return an index whose placement preserves every feasible residual demand."""
    R,w,v,L=scale(capacities,arrival_width,other_width)
    ids=[i for i,x in enumerate(R) if x>=w]
    if not ids:return {'index':None,'comparisons':[],'scale':L,'status':'INFEASIBLE_ARRIVAL'}
    best=ids[0];checks=[]
    for i in ids[1:]:
        q=_pair(R[best],R[i],w,v);q['pair']=[best,i];q['selected_index']=q['pair'][q['winner']];checks.append(q);best=q['selected_index']
    return {'index':best,'comparisons':checks,'scale':L,'status':'PRESERVING_IN_DECLARED_MODEL'}

if __name__=='__main__':
    with open(sys.argv[1]) as f:d=json.load(f)
    if set(d)!={'capacities','arrival_width','other_width'}:raise ValueError('unsupported fields')
    print(json.dumps(choose(d['capacities'],d['arrival_width'],d['other_width']),indent=2))
