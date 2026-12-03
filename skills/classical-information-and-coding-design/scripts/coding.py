#!/usr/bin/env python3
"""Exact small classical codes and certified finite-channel information bounds."""
import itertools,json,sys,re,math
from fractions import Fraction as F
from pathlib import Path


def q(v):
    if isinstance(v,bool) or not isinstance(v,(int,str)) or not re.fullmatch(r'-?[0-9]{1,18}(?:/[0-9]{1,18}|\.[0-9]{1,18})?',str(v)):raise ValueError('use bounded integer or rational string')
    return F(v)


def probability_vector(raw,n):
    if not isinstance(raw,list) or len(raw)!=n:raise ValueError('probability vector shape mismatch')
    x=[q(v) for v in raw]
    if any(v<0 for v in x) or sum(x)!=1:raise ValueError('probabilities must be nonnegative and sum exactly to 1')
    return x


def channel(raw):
    if not isinstance(raw,list) or not 1<=len(raw)<=16 or not isinstance(raw[0],list) or not 1<=len(raw[0])<=16:raise ValueError('channel dimensions 1..16')
    return [probability_vector(r,len(raw[0])) for r in raw]


def log1to2(x,k):
    # ln x=2 sum_{j>=0} t^(2j+1)/(2j+1), 0<=t<=1/3.
    t=(x-1)/(x+1);a=2*sum((t**(2*j+1)/F(2*j+1) for j in range(k)),F(0));b=a+2*t**(2*k+1)/((2*k+1)*(1-t*t));return a,b


def log2_bounds(x,terms):
    if x<=0:raise ValueError('logarithm domain')
    shift=0
    while x>=2:x/=2;shift+=1
    while x<1:x*=2;shift-=1
    a,b=log1to2(x,terms);c,d=log1to2(F(2),terms)
    return shift+a/d,shift+b/c


def capacity(d):
    W=channel(d['channel']);m=len(W);n=len(W[0]);p=probability_vector(d['input_distribution'],m);terms=d.get('log_terms',12)
    if type(terms)!=int or not 4<=terms<=20:raise ValueError('log_terms 4..20')
    Q=[sum(p[i]*W[i][j] for i in range(m)) for j in range(n)]
    if any(Q[j]==0 and any(r[j]>0 for r in W) for j in range(n)):return {'status':'OUTPUT_SUPPORT_NOT_COVERED','reason':'choose an input distribution whose output covers every allowed channel output'}
    Ds=[]
    for row in W:
        bounds=[(v,log2_bounds(v/Q[j],terms)) for j,v in enumerate(row) if v]
        Ds.append((sum((v*a for v,(a,b) in bounds),F(0)),sum((v*b for v,(a,b) in bounds),F(0))))
    I=(max(F(0),sum(p[i]*Ds[i][0] for i in range(m))),sum(p[i]*Ds[i][1] for i in range(m)))
    upper=max(b for a,b in Ds)
    assert I[0]<=upper
    # Compact outward decimal interval, exact rounded with integer arithmetic.
    scale=10**12
    lo=F((I[0]*scale)//1,scale);hi=F(-((-upper*scale)//1),scale)
    mi_hi=F(-((-I[1]*scale)//1),scale)
    return {'status':'CERTIFIED_CAPACITY_BRACKET','capacity_lower_bits':lo,'capacity_upper_bits':hi,'gap_bits':hi-lo,'achieved_mutual_information_interval_bits':[lo,mi_hi],'input_distribution':p,'output_distribution':Q,'scope':'memoryless finite channel with exact transition probabilities; achievable input-information lower bound and information-radius upper bound; not a finite-block coding-rate claim'}


def zero_error(d):
    W=channel(d['channel']);supports=[{j for j,p in enumerate(row) if p>0} for row in W];m=len(W);best=None;count=0
    for k in range(m,0,-1):
        for I in itertools.combinations(range(m),k):
            count+=1
            if all(not supports[i]&supports[j] for i,j in itertools.combinations(I,2)):
                best=I;break
        if best is not None:break
    return {'status':'EXACT_ONE_SHOT_ZERO_ERROR_CODE','maximum_messages':len(best),'codebook_inputs':best,'decoder':{str(j):i for i in best for j in sorted(supports[i])},'subsets_checked':count,'scope':'one channel use, full receiver output; not the multi-use Shannon zero-error capacity'}


def mask(row,n):
    if not isinstance(row,list) or len(row)!=n or any(type(x)!=int or x not in (0,1) for x in row):raise ValueError('binary vector shape/values')
    return sum(x<<j for j,x in enumerate(row))


def bits(x,n):return [(x>>j)&1 for j in range(n)]


def words(gs):
    rows=[(0,0)]
    for i,g in enumerate(gs):rows+= [(x^(1<<i),y^g) for x,y in rows]
    return rows


def code(d):
    raw=d['generator'];
    if not isinstance(raw,list) or not 1<=len(raw)<=8 or not isinstance(raw[0],list) or not len(raw)<=len(raw[0])<=16:raise ValueError('1<=k<=8, k<=n<=16')
    k=len(raw);n=len(raw[0]);gs=[mask(r,n) for r in raw];ws=words(gs)
    if len({y for x,y in ws})!=len(ws):raise ValueError('generator is not full row rank')
    dist=min(y.bit_count() for x,y in ws if x);out={'status':'LINEAR_CODE_CERTIFIED','length':n,'dimension':k,'minimum_distance':dist,'guaranteed_errors':(dist-1)//2,'guaranteed_erasures':dist-1}
    if 'received' in d:
        received=d['received'];e=d.get('max_errors',0)
        if not isinstance(received,list) or len(received)!=n or any(v is not None and (type(v)!=int or v not in (0,1)) for v in received) or type(e)!=int or not 0<=e<=n:raise ValueError('received uses 0,1,null; max_errors nonnegative integer')
        candidates=[]
        for x,y in ws:
            z=bits(y,n);distance=sum(v!=w for v,w in zip(received,z) if v is not None)
            if distance<=e:candidates.append({'message':bits(x,k),'codeword':z,'observed_errors':distance})
        out.update({'decode_status':'UNIQUE_COMPATIBLE_MESSAGE' if len(candidates)==1 else 'AMBIGUOUS' if candidates else 'NO_COMPATIBLE_MESSAGE','candidates':candidates,'uniform_unique_decoding_guarantee':2*e+received.count(None)<dist})
    return out


def synthesize(d):
    n,k=d['length'],d['dimension']
    if type(n)!=int or type(k)!=int or not 1<=k<=min(n,8) or n>16 or k*(n-k)>16 or 2**(k*(n-k)+k)>1000000:raise ValueError('small systematic enumeration cap exceeded')
    r=n-k;best=None;bestdist=-1;count=0
    for ps in itertools.product(range(2**r),repeat=k):
        gs=[(1<<i)|(v<<k) for i,v in enumerate(ps)];dist=min(y.bit_count() for x,y in words(gs) if x);count+=1
        if dist>bestdist:bestdist=dist;best=gs
    G=[bits(v,n) for v in best];check=code({'generator':G});assert check['minimum_distance']==bestdist
    return {'status':'OPTIMAL_BINARY_LINEAR_CODE_DISTANCE','generator':G,'length':n,'dimension':k,'minimum_distance':bestdist,'systematic_generators_checked':count,'scope':'exact optimum among all binary linear [n,k] codes under coordinate permutation; not a nonlinear-code optimum'}


def solve(d):return {'capacity':capacity,'zero_error':zero_error,'code':code,'synthesize':synthesize}[d['mode']](d)

def unique(pairs):
    out={}
    for k,v in pairs:
        if k in out:raise ValueError('duplicate JSON key')
        out[k]=v
    return out

if __name__=='__main__':
    try:
        if len(sys.argv)>2:raise ValueError('one JSON path or stdin expected')
        if len(sys.argv)==2:
            with Path(sys.argv[1]).open('rb') as f:raw=f.read(1000001)
        else:raw=sys.stdin.buffer.read(1000001)
        if len(raw)>1000000:raise ValueError('input too large')
        print(json.dumps(solve(json.loads(raw,object_pairs_hook=unique)),default=str,indent=2))
    except (ValueError,TypeError,KeyError,IndexError,ZeroDivisionError,OSError,OverflowError,RecursionError) as e:
        print(json.dumps({'status':'INVALID_INPUT','reason':str(e)}));sys.exit(2)
