#!/usr/bin/env python3
"""Exact reusable scalar-output certificate for an anchored integer graph Laplacian.
Not a physical-model validator, general linear solver, or security boundary.
"""
from dataclasses import dataclass
from fractions import Fraction as F
from hashlib import sha256
import json, sys
from pathlib import Path

def integer(x):
    if type(x) is not int: raise ValueError('expected integer (not bool or float)')
    return x

def vector(x,n):
    if not isinstance(x,(list,tuple)) or len(x)!=n: raise ValueError('wrong vector length')
    return tuple(integer(v) for v in x)

def ceildiv(a,b): return -(-a//b)

def encode(x): return json.dumps(x,separators=(',',':'),sort_keys=True).encode()

@dataclass(frozen=True,init=False)
class Model:
    d: tuple
    edges: tuple
    neighbors: tuple
    diag: tuple
    def __init__(self,d,edges):
        if not isinstance(d,(list,tuple)) or not d: raise ValueError('nonempty anchoring')
        d=tuple(integer(x) for x in d)
        if min(d)<=0: raise ValueError('strictly positive anchoring required')
        n=len(d); seen=set(); es=[]; nb=[[] for _ in d]; diag=list(d)
        for e in edges:
            if not isinstance(e,(list,tuple)) or len(e)!=3: raise ValueError('edge must be [i,j,w]')
            i,j,w=map(integer,e)
            if not 0<=i<n or not 0<=j<n or i==j or w<0: raise ValueError('invalid edge')
            i,j=min(i,j),max(i,j)
            if (i,j) in seen: raise ValueError('duplicate edge')
            seen.add((i,j))
            if w:
                es.append((i,j,w));nb[i].append((j,w));nb[j].append((i,w));diag[i]+=w;diag[j]+=w
        object.__setattr__(self,'d',d);object.__setattr__(self,'edges',tuple(sorted(es)))
        object.__setattr__(self,'neighbors',tuple(tuple(sorted(x)) for x in nb));object.__setattr__(self,'diag',tuple(diag))
    def matvec(self,x):
        return tuple(a*v-sum(w*x[j] for j,w in nb) for a,v,nb in zip(self.diag,x,self.neighbors))
    def fingerprint(self,c):
        return sha256(encode({'schema':'anchored-integer-laplacian/v1','d':self.d,'edges':self.edges,'c':vector(c,len(self.d))})).hexdigest()

@dataclass(frozen=True)
class Certificate:
    fingerprint: str
    scale: int
    z: tuple
    h: tuple

@dataclass(frozen=True)
class Verified:
    """In-process value returned by verify; not a trusted token for foreign data."""
    certificate: Certificate

def prepare(m,c,z,scale,sweeps=0):
    n=len(m.d); c=vector(c,n); z=vector(z,n); scale=integer(scale); sweeps=integer(sweeps)
    if scale<=0 or not 0<=sweeps<=10000: raise ValueError('invalid scale/sweep count')
    r=tuple(abs(scale*v-w) for v,w in zip(c,m.matvec(z)))
    h=(max(ceildiv(v,d) for v,d in zip(r,m.d)),)*n
    for _ in range(sweeps):
        new=tuple(ceildiv(v+sum(w*h[j] for j,w in nb),a) for v,nb,a in zip(r,m.neighbors,m.diag))
        if new==h: break
        h=new
    cert=Certificate(m.fingerprint(c),scale,z,h)
    verify(m,c,cert)
    return cert

def prepare_fast(m,c,z,scale,sweeps=0):
    """Optional exact int64 accelerator; conservatively fall back to Python ints.

    Every product, partial sum, subtraction, abs, and ceiling operation is
    bounded before execution. The result is mathematical, not a security token.
    """
    n=len(m.d);c=vector(c,n);z=vector(z,n);scale=integer(scale);sweeps=integer(sweeps)
    if scale<=0 or not 0<=sweeps<=10000:raise ValueError('invalid scale/sweep count')
    def fallback():
        cert=prepare(m,c,z,scale,sweeps)
        return verify(m,c,cert),'PYTHON_INTEGER_FALLBACK'
    M=2**63-1
    rowabs=max(2*a-d for a,d in zip(m.diag,m.d))
    sumweights=max(a-d for a,d in zip(m.diag,m.d))
    cmax=max(map(abs,c));zmax=max(map(abs,z))
    if max(scale,rowabs,cmax,zmax)>M or scale*cmax+rowabs*zmax>M:
        return fallback()
    try:
        import numpy as np
        from scipy.sparse import csr_matrix
    except ImportError:
        return fallback()
    rows=[];cols=[];weights=[]
    for i,j,w in m.edges:
        rows.extend((i,j));cols.extend((j,i));weights.extend((w,w))
    W=csr_matrix((np.array(weights,dtype=np.int64),(rows,cols)),shape=(n,n),dtype=np.int64)
    d=np.array(m.d,dtype=np.int64);a=np.array(m.diag,dtype=np.int64)
    zi=np.array(z,dtype=np.int64);ci=np.array(c,dtype=np.int64)
    r=np.abs(scale*ci-(a*zi-W@zi))
    def ceil_array(v,den):return v//den+(v%den!=0)
    H=int(np.max(ceil_array(r,d)))
    h=np.full(n,H,dtype=np.int64);rmax=int(np.max(r))
    for _ in range(sweeps):
        # Guard the complete intermediate expression, not only the result.
        if rmax+sumweights*int(np.max(h))>M:return fallback()
        new=ceil_array(r+W@h,a)
        if np.array_equal(new,h):break
        h=new
    if rowabs*int(np.max(h))>M:return fallback()
    if not np.all(a*h-W@h>=r):raise ArithmeticError('accelerated barrier check failed')
    cert=Certificate(m.fingerprint(c),scale,z,tuple(map(int,h)))
    return Verified(cert),'VECTORIZED_INT64'

def verify(m,c,cert):
    n=len(m.d);c=vector(c,n)
    if not isinstance(cert,Certificate) or cert.fingerprint!=m.fingerprint(c): raise ValueError('model/goal mismatch')
    scale=integer(cert.scale);z=vector(cert.z,n);h=vector(cert.h,n)
    if scale<=0 or min(h)<0: raise ValueError('invalid scale/barrier')
    r=tuple(abs(scale*v-w) for v,w in zip(c,m.matvec(z)))
    if any(a<v for a,v in zip(m.matvec(h),r)): raise ValueError('barrier fails exact residual test')
    # Canonical immutable copy; do not trust caller-owned mutable arrays.
    return Verified(Certificate(cert.fingerprint,scale,z,h))

def sparse(b,n=None):
    if not isinstance(b,dict): raise ValueError('expected sparse integer dictionary')
    out={}
    for k,v in b.items():
        k=integer(k);v=integer(v)
        if k<0 or (n is not None and k>=n): raise ValueError('index out of bounds')
        if v:out[k]=v
    return out

def difference(b1,b2):
    a=sparse(b1);b=sparse(b2)
    return {k:v for k in a.keys()|b.keys() if (v:=b.get(k,0)-a.get(k,0))}

def query(verified,b):
    if not isinstance(verified,Verified):raise ValueError('verify certificate against model first')
    c=verified.certificate;b=sparse(b,len(c.z))
    mid=sum(v*c.z[i] for i,v in b.items());rad=sum(abs(v)*c.h[i] for i,v in b.items())
    return F(mid-rad,c.scale),F(mid+rad,c.scale)

def exact_solve(m,b):
    n=len(m.d); b=vector(b,n)
    if n>64:raise ValueError('exact dense fallback limited to 64 variables')
    a=[[F(0) for _ in range(n+1)] for _ in range(n)]
    for i in range(n):a[i][i]=F(m.diag[i]);a[i][-1]=F(b[i])
    for i,j,w in m.edges:a[i][j]=a[j][i]=F(-w)
    # SPD: every leading principal minor positive. Exact Gaussian elimination.
    for j in range(n):
        for i in range(j+1,n):
            if a[i][j]:
                f=a[i][j]/a[j][j]
                for k in range(j,n+1):a[i][k]-=f*a[j][k]
    x=[F(0)]*n
    for i in reversed(range(n)):x[i]=(a[i][-1]-sum(a[i][j]*x[j] for j in range(i+1,n)))/a[i][i]
    return tuple(x)

def solve_target(m,c,cert,b,tolerance,exact_limit=24):
    if not isinstance(tolerance,(F,int)) or type(tolerance) is bool or tolerance<0:raise ValueError('nonnegative exact tolerance required')
    if not 0<=integer(exact_limit)<=64:raise ValueError('exact limit outside 0..64')
    v=verify(m,c,cert); b=sparse(b,len(m.d)); lo,hi=query(v,b)
    if hi-lo<=2*tolerance:return {'method':'CERTIFIED_ADJOINT','interval':(lo,hi)}
    if len(m.d)<=exact_limit:
        x=exact_solve(m,tuple(b.get(i,0) for i in range(len(m.d))))
        y=sum(F(t)*v for t,v in zip(c,x))
        return {'method':'EXACT_FALLBACK','interval':(y,y)}
    return {'method':'UNRESOLVED','interval':(lo,hi),'reason':'certificate radius exceeds tolerance; exact fallback outside declared dimension limit'}

def no_duplicates(pairs):
    out={}
    for k,v in pairs:
        if k in out: raise ValueError('duplicate JSON key')
        out[k]=v
    return out

def parse_sparse(b):
    if not isinstance(b,list):raise ValueError('sparse entries must be list')
    out={}
    for p in b:
        if not isinstance(p,list) or len(p)!=2:raise ValueError('entry must be [index,value]')
        i,v=map(integer,p)
        if i in out:raise ValueError('duplicate input index')
        out[i]=v
    return out

def main():
    data=json.loads(Path(sys.argv[1]).read_text() if len(sys.argv)>1 else sys.stdin.read(),object_pairs_hook=no_duplicates)
    m=Model(data['d'],data['edges']); c=data['c']; cert=prepare(m,c,data['z_numerator'],data['scale'],data.get('sweeps',0))
    tol=data['tolerance']
    if not isinstance(tol,str) and type(tol) is not int:raise ValueError('tolerance must be exact rational string or integer')
    b=sparse(parse_sparse(data['b']),len(m.d))
    if 'subtract' in data:b=difference(sparse(parse_sparse(data['subtract']),len(m.d)),b)
    res=solve_target(m,c,cert,b,F(tol),data.get('exact_limit',24))
    print(json.dumps({'model_goal_sha256':cert.fingerprint,'certificate':{'scale':cert.scale,'z':cert.z,'h':cert.h},'method':res['method'],'interval':[str(x) for x in res['interval']],**({'reason':res['reason']} if 'reason' in res else {})},indent=2))
if __name__=='__main__':
    try:main()
    except (ValueError,TypeError,KeyError,ZeroDivisionError,OSError) as e:print('INVALID:',e,file=sys.stderr);sys.exit(2)
