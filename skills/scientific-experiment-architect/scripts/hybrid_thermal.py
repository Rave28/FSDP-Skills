"""Exact rational finite-port diagnostic, conditional on the declared model."""
from fractions import Fraction as Q
from math import isqrt

class Inconsistent(ValueError):
    pass

def require(ok, msg):
    if not ok:
        raise Inconsistent(msg)

def local_admittance(s, baseline, loaded, lam):
    """t=1/(C_i Z_ii)-s from normalized positive transform values."""
    s,b,l,lam=map(Q,(s,baseline,loaded,lam))
    require(s>0 and lam>1 and b>l>0, 'positive shift and strict load response required')
    return (lam-1)*s*l/(b-l)-s

def recover_two_node(points):
    """Recover a,b,cd for t(s)=b-cd/(s+a); None means constant t."""
    p=sorted((Q(s),Q(t)) for s,t in points)
    require(len(p)>=3 and len({s for s,t in p})==len(p) and all(s>0 and t>0 for s,t in p),'at least three distinct positive frequencies and admittances required')
    if all(t==p[0][1] for s,t in p): return None
    (s1,t1),(s2,t2),(s3,t3)=p[:3]
    L12=(t2-t1)/(s2-s1); L23=(t3-t2)/(s3-s2)
    require(L12>L23>0,'one visible passive mode requires decreasing positive slopes')
    k=L12/L23
    a=(s3-k*s1)/(k-1)
    require(a>0,'nonpositive hidden rate')
    w=L12*(a+s1)*(a+s2); b=t1+w/(a+s1)
    require(b>0 and a*b>w>0,'nonpassive two-node fit')
    require(all(t==b-w/(s+a) for s,t in p),'additional point contradicts single visible mode')
    return a,b,w

def rank_det(matrix):
    a=[list(map(Q,r)) for r in matrix]; n=len(a)
    require(all(len(r)==n for r in a),'square matrix required')
    d=Q(1)
    for j in range(n):
        pivot=next((i for i in range(j,n) if a[i][j]),None)
        if pivot is None: return Q(0)
        if pivot!=j: a[pivot],a[j]=a[j],a[pivot];d=-d
        z=a[j][j];d*=z
        for i in range(j+1,n):
            f=a[i][j]/z
            for k in range(j+1,n): a[i][k]-=f*a[j][k]
            a[i][j]=0
    return d

def visible_modes(points):
    """Cross-Loewner certificate: (count, lower_bound_only) under passive class.
    Uses even number 2k of distinct positive frequencies. Not a model-admission test.
    """
    p=sorted((Q(s),Q(t)) for s,t in points)
    require(len(p)>=2 and len(p)%2==0 and len({s for s,t in p})==len(p) and all(s>0 for s,t in p),'need 2k distinct positive frequencies')
    k=len(p)//2
    mat=[[(ty-tx)/(y-x) for y,ty in p[k:]] for x,tx in p[:k]]
    count=0; zero=False
    for j in range(1,k+1):
        d=rank_det([row[:j] for row in mat[:j]])
        require(d>=0 and not(zero and d>0),'inconsistent with passive divided differences')
        if d==0: zero=True
        else: count=j
    return count,count==k

def line(points):
    (x,y),(z,w)=points[:2];require(x!=z,'distinct frequency required')
    slope=(w-y)/(z-x);intercept=y-slope*x
    require(all(v==intercept+slope*u for u,v in points),'ratio is not affine')
    return intercept,slope

def recover_hybrid(samples,lam):
    """Exact P-family recovery from (s,F0,Fload,Fref) at >=3 frequencies.
    Reference = DC-area mixture of ordinary and fully local post-heater inputs.
    Returns (a,b,cd,heater_time,sensor_time,local_area_fraction).
    Does not certify physical family completeness or admit a lumped model.
    """
    lam=Q(lam);p=sorted(tuple(map(Q,row)) for row in samples)
    require(len(p)>=3 and all(len(row)==4 for row in p) and all(0<v<=1 for row in p for v in row[1:]),'positive normalized samples required')
    thermal=recover_two_node([(s,local_admittance(s,base,loaded,lam)) for s,base,loaded,ref in p])
    require(thermal is not None,'lumped: separate port information needed')
    a,b,w=thermal;q=a*b-w
    D=lambda s: 1+(a+b)/q*s+s*s/q
    Dload=lambda s: 1+(lam*a+b)/q*s+lam*s*s/q
    U,V=line([(s,(1/(base*D(s))-1)/s) for s,base,loaded,ref in p])
    B1,B2=line([(s,(ref/base-1)/s) for s,base,loaded,ref in p])
    u=1/a
    require(B1>0 and B2>=0,'positive local fraction required')
    r=B2/B1;require(r<u,'invalid local reference ratio')
    h=u*r/(u-r);v=U-h;f=B1/(u+h)
    require(h>=0 and v>=0 and 0<f<=1 and h*v==V,'incompatible instrument factors or reference fraction')
    for s,base,loaded,ref in p:
        F=(1+h*s)*(1+v*s)
        require(base==1/(D(s)*F) and loaded==1/(Dload(s)*F) and ref==base*(1+f*((1+u*s)*(1+h*s)-1)),'full sample mismatch')
    return a,b,w,h,v,f

def lumped_candidates(U,V,B,known_fraction=None):
    """All rational assignments when t is constant and B=f*h, 0<f<=1.
    Reject irrational-root case as unsupported by exact rational helper.
    For B=h=0, the fraction is unrestricted unless independently known (None marker).
    """
    U,V,B=map(Q,(U,V,B));disc=U*U-4*V
    require(U>=0 and V>=0 and B>=0 and disc>=0,'invalid instrument product')
    n,d=isqrt(disc.numerator),isqrt(disc.denominator)
    require(n*n==disc.numerator and d*d==disc.denominator,'irrational roots: use symbolic analysis')
    if known_fraction is not None:
        known_fraction=Q(known_fraction);require(0<known_fraction<=1,'fraction out of range')
    roots=sorted({(U-Q(n,d))/2,(U+Q(n,d))/2})
    ans=[]
    for h in roots:
        v=U-h
        if h==0:
            if B==0: ans.append((h,v,known_fraction))
        elif B>0:
            f=B/h
            if f<=1 and (known_fraction is None or f==known_fraction): ans.append((h,v,f))
    return ans

def coupling_interval(s,B,L,lam):
    """Conservative t(s) interval; None if positive denominator not certified."""
    s,lam=map(Q,(s,lam));blo,bhi=map(Q,B);llo,lhi=map(Q,L)
    require(s>0 and lam>1 and 0<blo<=bhi and 0<llo<=lhi,'invalid intervals')
    low,high=blo/lhi,bhi/llo
    if low<=1: return None
    return ((lam-1)*s/(high-1)-s,(lam-1)*s/(low-1)-s)

def solve(A,b):
    m=[list(map(Q,r))+[Q(v)] for r,v in zip(A,b)]
    n=len(m);require(len(b)==n and all(len(r)==n+1 for r in m),'square system required')
    for j in range(n):
        k=next((k for k in range(j,n) if m[k][j]),None);require(k is not None,'singular matrix')
        m[j],m[k]=m[k],m[j];z=m[j][j];m[j]=[v/z for v in m[j]]
        for i in range(n):
            if i==j:continue
            z=m[i][j];m[i]=[a-z*b for a,b in zip(m[i],m[j])]
    return [r[-1] for r in m]

def network_response(G,C,source,readout,s):
    """Unnormalized heat-to-temperature transfer; G,C are admitted inputs."""
    n=len(C);s=Q(s)
    A=[[Q(G[i][j])+(s*Q(C[i]) if i==j else 0) for j in range(n)] for i in range(n)]
    return solve(A,[int(i==source) for i in range(n)])[readout]

def load_response(base,G,C,readout,s,lam):
    z=network_response(G,C,readout,readout,s)
    return Q(base)/(1+(Q(lam)-1)*Q(C[readout])*Q(s)*z)


def dual_load_admittance(s,R1,R2,m1,m2):
    """Recover absolute Y(s)=1/Z_ii(s), kappa from two known capacities.
    R_j=F0/F_att_j; one common finite positive contact, lossless attached mass.
    Physical consistency of that port law is an external premise.
    """
    s,R1,R2,m1,m2=map(Q,(s,R1,R2,m1,m2))
    require(s>0 and R1>1 and R2>1 and m1>0 and m2>0 and m1!=m2,'invalid dual load')
    W1,W2=1/(R1-1),1/(R2-1)
    Y=s*(W1-W2)/(1/m1-1/m2)
    intercept=W1-Y/(s*m1)
    require(Y>0 and intercept>0,'no finite positive shared contact for this record')
    return Y,Y/intercept


def dual_admittance_interval(s,B,L1,L2,m1,m2):
    """Sharp Y interval over a separated independent box of three shared-base samples.
    Assumes ordered loads with m1<m2, swaps when necessary. This is a box bound,
    not full-record compatibility or a certificate of the common contact law.
    """
    s,m1,m2=map(Q,(s,m1,m2));B,L1,L2=[tuple(map(Q,x)) for x in (B,L1,L2)]
    require(s>0 and m1>0 and m2>0 and m1!=m2 and all(0<lo<=hi for lo,hi in (B,L1,L2)),'invalid dual intervals')
    if m1>m2:m1,m2,L1,L2=m2,m1,L2,L1
    blo,bhi=B;xlo,xhi=L1;ylo,yhi=L2
    if blo<=xhi or xlo<=yhi:return None
    scale=s/(1/m1-1/m2)
    def y(b,x,z):return scale*(x/(b-x)-z/(b-z))
    return y(bhi,xlo,yhi),y(blo,xhi,ylo)


def visible_modes_unscaled(points):
    """Y=C_i*s+G_ii-sum w_j/(s+rho_j), C_i>0.
    The divided difference rank includes one constant column. Return visible
    hidden-rate count or lower bound, conditional on the passive model.
    """
    r,lower=visible_modes(points)
    require(r>=1,'incompatible with positive sample capacity')
    return r-1,lower
