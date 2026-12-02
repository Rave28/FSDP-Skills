"""Exact bounded interval polynomial certificate construction and replay."""
from fractions import Fraction as F
from math import comb
from exact_io import cli, keys, arr, integer, q

def bernstein(p,a,b):
    n=len(p)-1
    # coefficients of p(a+(b-a)t) in monomial basis
    c=[sum(p[j]*comb(j,k)*a**(j-k)*(b-a)**k for j in range(k,n+1)) for k in range(n+1)]
    return [sum(c[k]*F(comb(i,k),comb(n,k)) for k in range(i+1)) for i in range(n+1)]

def value(p,x):
    y=F(0)
    for c in reversed(p):y=y*x+c
    return y

def solve(d):
    keys(d,['mode','coefficients','interval','lower_bound'],['max_depth','leaves']);p=[q(x) for x in arr(d['coefficients'])]
    if not 1<=len(p)<=17:raise ValueError('degree at most 16')
    a,b=map(q,arr(d['interval'],2));lower=q(d['lower_bound']);p[0]-=lower
    if a>=b or any(max(abs(x.numerator).bit_length(),x.denominator.bit_length())>120 for x in (a,b)):raise ValueError('increasing endpoints, numerator/denominator at most 120 bits required')
    if d['mode']=='verify':
        if set(d)-{'mode','coefficients','interval','lower_bound','leaves'}:raise ValueError('verify accepts leaves only')
        leaves=arr(d['leaves']);
        if not 1<=len(leaves)<=4096:raise ValueError('leaf count limit')
        cur=a
        for raw in leaves:
            x,y=map(q,arr(raw,2))
            if x!=cur or not x<y<=b:return {'status':'CERTIFICATE_REJECTED','reason':'gap, overlap or invalid interval'}
            if min(bernstein(p,x,y))<0:return {'status':'CERTIFICATE_REJECTED','reason':'negative Bernstein coefficient','leaf':[x,y]}
            cur=y
        if cur!=b:return {'status':'CERTIFICATE_REJECTED','reason':'incomplete cover'}
        return {'status':'CERTIFICATE_VALID','leaf_count':len(leaves),'scope':'exact rational coefficients and complete interval cover'}
    if d['mode']!='construct' or 'leaves' in d:raise ValueError('construct or verify required')
    depth=integer(d.get('max_depth',10),0,12);stack=[(a,b,0)];leaves=[];unresolved=[]
    while stack:
        x,y,k=stack.pop();c=bernstein(p,x,y)
        if min(c)>=0:leaves.append([x,y]);continue
        mid=(x+y)/2
        for t in (x,mid,y):
            v=value(p,t)
            if v<0:return {'status':'NEGATIVE_WITNESS','x':t,'p_minus_bound':v}
        if k==depth:unresolved.append([x,y]);continue
        stack.extend(((mid,y,k+1),(x,mid,k+1)))
    if unresolved:return {'status':'UNRESOLVED_AT_DEPTH_LIMIT','proved_intervals':leaves,'unresolved_intervals':unresolved}
    return {'status':'CERTIFICATE_CONSTRUCTED','leaves':leaves,'leaf_count':len(leaves),'scope':'exact Bernstein nonnegative coefficients on complete cover'}
if __name__=='__main__':cli(solve)
