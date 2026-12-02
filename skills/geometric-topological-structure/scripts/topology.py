"""Finite abstract simplicial homology over F2 and exact affine simplex geometry."""
from itertools import combinations
from math import factorial
import sympy as S
from common import F,fields,matrix,vector,cli

def complex_from(facets):
    if not isinstance(facets,list) or len(facets)>128: raise ValueError('facet list exceeds contract')
    faces=set()
    for f in facets:
        if not isinstance(f,list) or not 1<=len(f)<=4 or any(not isinstance(v,str) or not 1<=len(v)<=64 for v in f) or len(set(f))!=len(f): raise ValueError('invalid simplex')
        f=sorted(f)
        for k in range(1,len(f)+1): faces.update(combinations(f,k))
        if len(faces)>512: raise ValueError('face cap exceeded')
    return [sorted(f for f in faces if len(f)==k+1) for k in range(4)]

def reduce(v,basis):
    # Pivot reductions until the leading pivot is new, for rank insertion.
    while v and v.bit_length()-1 in basis: v^=basis[v.bit_length()-1]
    return v

def insert(v,basis):
    v=reduce(v,basis)
    if not v: return False
    basis[v.bit_length()-1]=v; return True

def span(cols):
    b={}
    for v in cols: insert(v,b)
    return b

def deps(cols):
    """Basis of kernel of column matrix, encoded in domain bitmasks."""
    b={}; out=[]
    for j,v in enumerate(cols):
        t=1<<j
        while v and v.bit_length()-1 in b:
            x,y=b[v.bit_length()-1]; v^=x; t^=y
        if v: b[v.bit_length()-1]=(v,t)
        else: out.append(t)
    return out

def dual(rows,rhs):
    b={}
    for v,r in zip(rows,rhs):
        while v and v.bit_length()-1 in b:
            x,y=b[v.bit_length()-1]; v^=x; r^=y
        if v: b[v.bit_length()-1]=(v,r)
        elif r: raise ArithmeticError('inconsistent cochain equations')
    ans=0
    for k,(v,r) in sorted(b.items()):
        if (v&ans).bit_count()%2!=r: ans|=1<<k
    return ans

def apply(cols,v):
    out=0
    while v:
        bit=v&-v; out^=cols[bit.bit_length()-1]; v^=bit
    return out

def chains(v,faces): return [list(s) for i,s in enumerate(faces) if v>>i&1]

def analyze(K):
    D=[[0]*len(K[0])]
    for k in range(1,4):
        ix={s:i for i,s in enumerate(K[k-1])}
        D.append([sum(1<<ix[s[:j]+s[j+1:]] for j in range(k+1)) for s in K[k]])
        if any(apply(D[k-1],v) for v in D[k]): raise ArithmeticError('boundary of boundary nonzero')
    D.append([]); H=[]; info=[]
    for k in range(4):
        Z=deps(D[k]); B=D[k+1]; b=span(B); rankb=len(b); reps=[]
        for z in Z:
            if insert(z,b): reps.append(z)
        H.append(reps); cs=[]
        for i,z in enumerate(reps):
            co=dual(B+reps,[0]*len(B)+[int(i==j) for j in range(len(reps))])
            if apply(D[k],z) or any((co&x).bit_count()%2 for x in B) or (co&z).bit_count()%2!=1: raise ArithmeticError('invalid homology witness')
            cs.append({'cycle':chains(z,K[k]),'dual_cocycle':chains(co,K[k])})
        info.append({'dimension':k,'faces':len(K[k]),'boundary_rank':len(span(D[k])),'cycle_dimension':len(Z),'boundary_dimension':rankb,'betti':len(reps),'generators':cs})
    return D,H,info

def inclusion(K,L):
    if any(not set(K[k])<=set(L[k]) for k in range(4)): raise ValueError('source not a subcomplex of target')
    DK,HK,ik=analyze(K); DL,HL,il=analyze(L); out=[]
    for k in range(4):
        ix={s:i for i,s in enumerate(L[k])}
        mapped=[sum(1<<ix[s] for j,s in enumerate(K[k]) if z>>j&1) for z in HK[k]]
        B=DL[k+1]; b=span(B); rb=len(b); chosen=[]
        for j,z in enumerate(mapped):
            if insert(z,b): chosen.append(j)
        r=len(b)-rb; kernel=[]; kb={}; n=len(B)
        for rel in deps(B+mapped):
            h=rel>>n; fill=rel&((1<<n)-1)
            if h and insert(h,kb):
                if apply(mapped,h)!=apply(B,fill): raise ArithmeticError('bad filling')
                kernel.append({'source_generator_indices':[j for j in range(len(mapped)) if h>>j&1],'filling_chain_in_target':chains(fill,L[k+1]) if k<3 else []})
        if r+len(kernel)!=len(mapped): raise ArithmeticError('rank-nullity failure')
        out.append({'dimension':k,'image_rank':r,'surviving_generator_indices':chosen,'kernel_dimension':len(kernel),'kernel_generators':kernel})
    return {'status':'EXACT_F2_INCLUSION','source':ik,'target':il,'induced_map':out}

def affine(d):
    fields(d,['mode','vertices','linear_map'],['translation'])
    vv=matrix(d['vertices'],cap=7); n=len(vv[0]);
    if not 1<=n<=6 or len(vv)!=n+1: raise ValueError('require n+1 vertices in n dimensions, n<=6')
    a=matrix(d['linear_map'],n,n,6); b=vector(d['translation'],n,6) if 'translation' in d else [F(0)]*n
    w=[[sum((a[i][j]*v[j] for j in range(n)),b[i]) for i in range(n)] for v in vv]
    def det(x):
        z=S.Matrix([[x[j+1][i]-x[0][i] for j in range(n)] for i in range(n)]).det(); return F(int(z.p),int(z.q))
    def ds(x): return [sum((u-v)**2 for u,v in zip(x[i],x[j])) for i,j in combinations(range(n+1),2)]
    m=S.Matrix(a).det(); m=F(int(m.p),int(m.q)); before,after=det(vv),det(w)
    if after!=m*before: raise ArithmeticError('affine determinant mismatch')
    return {'status':'EXACT_AFFINE_SIMPLEX','original_signed_volume':before/factorial(n),'mapped_signed_volume':after/factorial(n),'map_determinant':m,'mapped_vertices':w,'squared_edge_lengths_before':ds(vv),'squared_edge_lengths_after':ds(w),'orientation':'DEGENERATE' if before*after==0 else ('PRESERVED' if before*after>0 else 'REVERSED')}

def solve(d):
    if not isinstance(d,dict): raise ValueError('expected object')
    m=d.get('mode')
    if m=='homology':
        fields(d,['mode','facets']); K=complex_from(d['facets']); _,_,info=analyze(K)
        return {'status':'EXACT_F2_HOMOLOGY','dimensions':info,'euler_characteristic':sum((-1)**k*len(K[k]) for k in range(4))}
    if m=='inclusion':
        fields(d,['mode','source_facets','target_facets']); return inclusion(complex_from(d['source_facets']),complex_from(d['target_facets']))
    if m=='affine': return affine(d)
    raise ValueError('unknown mode')

if __name__=='__main__': cli(solve)
